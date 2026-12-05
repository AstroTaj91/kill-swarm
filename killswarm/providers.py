"""Model providers: a real one (Anthropic), and a replay one for tests and dry runs."""
import json, math, os, time

# USD per million tokens: (input, output)
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.0, 10.0),
          "claude-opus-5-5": (4.0, 20.0), "claude-fable-5-2": (8.0, 40.0)}

def cost(model, in_tok, out_tok):
    """USD for one call. Unknown model uses the Fable price (conservative)."""
    pin, pout = PRICES.get(model, PRICES["claude-fable-5-2"])
    return (in_tok * pin + out_tok * pout) / 1e6

def estimate_tokens(text):
    """Prompt tokens, conservatively: one token per 3 characters, rounded up."""
    return -(-len(text) // 3)

def worst_case_cost(model, system, user, max_tokens):
    """Upper bound for one call: estimated prompt tokens plus the full max_tokens of output."""
    return cost(model, estimate_tokens(system) + estimate_tokens(user), max_tokens)

class ProviderError(Exception):
    """A call failed after retries. failed_attempts says how many attempts were made and may be billed.
    status: the HTTP status of the last failure, when known."""
    def __init__(self, message, failed_attempts, status=None):
        super().__init__(message)
        self.failed_attempts, self.status = failed_attempts, status

class FatalProviderError(ProviderError):
    """Authentication, permission or not-found (HTTP 401, 403, 404): a wrong key or a wrong model id.
    Every later call would fail the same way, so callers must stop the whole job, not just one run."""

# 400 is not retried unless the message says the API is overloaded; 413 and 422 are bad requests too.
FATAL_STATUS = (401, 403, 404)
NON_RETRYABLE_STATUS = FATAL_STATUS + (400, 413, 422)
RETRY_AFTER_STATUS = (429, 529)
MAX_RETRY_AFTER_S = 60.0

def _status(e):
    """HTTP status of an SDK exception, or None (timeouts and connection errors have none)."""
    for obj in (e, getattr(e, "response", None)):
        s = getattr(obj, "status_code", None)
        if isinstance(s, int) and not isinstance(s, bool):
            return s
    return None

def _retry_after(e):
    """Seconds from a Retry-After header (a number of seconds), capped at 60; None if absent or unreadable."""
    headers = getattr(getattr(e, "response", None), "headers", None) or {}
    try:
        v = float(headers.get("retry-after") or headers.get("Retry-After"))
    except (TypeError, ValueError, AttributeError):
        return None  # absent, or an HTTP date: fall back to the backoff
    if math.isnan(v):
        return None
    return min(max(v, 0.0), MAX_RETRY_AFTER_S)

def retryable(e):
    s = _status(e)
    if s is None:
        return True  # timeout, connection reset: worth another attempt
    if s in NON_RETRYABLE_STATUS:
        return s == 400 and "overloaded" in str(e).lower()
    return True  # 408, 409, 429, 5xx, 529

class Provider:
    """Protocol: complete(model, system, user, max_tokens) -> {"text", "input_tokens", "output_tokens"},
    optionally "failed_attempts", "stop_reason" and "truncated" (True when the reply hit max_tokens).
    max_attempts: the most attempts (each possibly billed) one complete() call can make."""
    max_attempts = 1

    def complete(self, model, system, user, max_tokens):
        raise NotImplementedError

class AnthropicProvider(Provider):
    """Real calls. Our own loop below is the only retry loop (the SDK client is built with
    max_retries=0), and `max_attempts` is the single source of truth for how many attempts one
    call may make: the budget reserves worst case x max_attempts before every call.

    Retries: none for 400/401/403/404/413/422 (raised at once; 401/403/404 as FatalProviderError).
    429 and 529 wait for Retry-After when the header is given (at most 60 s); everything else waits
    backoff x 2**attempt (2, 4, 8 s by default). Every failed attempt is reported in failed_attempts."""
    def __init__(self, retries=3, backoff=2.0):
        try:
            import anthropic  # lazy: the package imports without it
        except ImportError:
            raise RuntimeError("the anthropic package is not installed; run: pip install -e \".[llm]\"") from None
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set")
        self.client = anthropic.Anthropic(api_key=key, max_retries=0)
        self.retries, self.backoff = retries, backoff  # retries = total attempts per call

    @property
    def max_attempts(self):
        return self.retries

    def wait(self, e, attempt):
        """Seconds to wait before the next attempt after failure e on attempt (0-based)."""
        if _status(e) in RETRY_AFTER_STATUS:
            ra = _retry_after(e)
            if ra is not None:
                return ra
        return self.backoff * 2 ** attempt

    def complete(self, model, system, user, max_tokens):
        failed = 0
        for attempt in range(self.max_attempts):
            try:
                r = self.client.messages.create(model=model, max_tokens=max_tokens, system=system,
                                                messages=[{"role": "user", "content": user}])
            except Exception as e:
                failed += 1  # a timed-out request may still have been billed
                status, msg = _status(e), f"{type(e).__name__}: {e}"
                if status in FATAL_STATUS:
                    raise FatalProviderError(msg, failed, status) from e
                if not retryable(e) or attempt == self.max_attempts - 1:
                    raise ProviderError(msg, failed, status) from e
                time.sleep(self.wait(e, attempt))
                continue
            text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
            stop = getattr(r, "stop_reason", None)
            return {"text": text, "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens,
                    "failed_attempts": failed, "stop_reason": stop, "truncated": stop == "max_tokens"}

class ReplayProvider(Provider):
    """Canned responses: a list (returned in order) or a function(model, system, user) -> text.
    Token counts are rough (4 characters per token) so cost and budget logic can be tested."""
    def __init__(self, responses):
        self.responses, self.i, self.calls = responses, 0, []

    def complete(self, model, system, user, max_tokens):
        if callable(self.responses):
            text = self.responses(model, system, user)
        else:
            if self.i >= len(self.responses):
                raise RuntimeError("ReplayProvider ran out of responses")
            text = self.responses[self.i]
        self.i += 1
        self.calls.append({"model": model, "system": system, "user": user})
        return {"text": text, "input_tokens": (len(system) + len(user)) // 4 + 1,
                "output_tokens": len(text) // 4 + 1}

def dry_run_provider():
    """Built-in canned valid responses so the whole flow runs with no key. Not real critique."""
    critic = {"p_kill": 0.8,
              "cause_probs": {"statistics": 0.6, "identifiability": 0.1, "error_calibration": 0.05,
                              "prior_art": 0.05, "routine_unpublished": 0.0, "our_error": 0.1,
                              "determinism": 0.0, "other": 0.1},
              "objections": [
                  {"text": "[dry-run canned] The evidence is weak for the strength of the claim.",
                   "cause": "statistics", "severity": 4,
                   "test": "Run an exact two-sided test against the null and report the p-value with the stated sample size.",
                   "citations": []},
                  {"text": "[dry-run canned] Rival explanations are not ruled out.",
                   "cause": "identifiability", "severity": 2, "test": "", "citations": []}]}
    judge = {"p_kill": 0.8, "cause_probs": critic["cause_probs"],
             "objections": [dict(critic["objections"][0], raised_by=3)]}
    grade = {"hit": False, "matched_index": None, "reason": "[dry-run canned] not a real grade."}
    def respond(model, system, user):
        if "ROLE: GRADER" in system:
            return json.dumps(grade)
        return json.dumps(judge if "ROLE: JUDGE" in system else critic)
    return ReplayProvider(respond)
