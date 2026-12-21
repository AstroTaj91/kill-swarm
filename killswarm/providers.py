"""Model providers: a real one (Anthropic), and a replay one for tests and dry runs."""
import json, math, os, time

# USD per million tokens: (input, output)
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.0, 10.0),
          "claude-opus-5-5": (4.0, 20.0), "claude-fable-5-2": (8.0, 40.0),
          "claude-opus-5-6": (4.0, 20.0), "claude-sonnet-5-6": (2.0, 10.0)}

# Prompt caching (cache_control "ephemeral"), as multipliers of the model's input price: writing a prefix
# to the cache costs 1.25x, reading it back costs 0.1x. The API reports these tokens apart from input_tokens.
PRICES["cache_write_multiplier"] = CACHE_WRITE_MULTIPLIER = 1.25
PRICES["cache_read_multiplier"] = CACHE_READ_MULTIPLIER = 0.1
FALLBACK_MODEL = "claude-fable-5-2"

def _price(model):
    v = PRICES.get(model)
    return v if isinstance(v, tuple) else PRICES[FALLBACK_MODEL]

def cost(model, in_tok, out_tok, cache_write_tokens=0, cache_read_tokens=0):
    """USD for one call. Unknown model uses the Fable price (conservative). in_tok are uncached input
    tokens; cache writes and reads are priced at their multipliers of the input price."""
    pin, pout = _price(model)
    return (in_tok * pin + cache_write_tokens * pin * CACHE_WRITE_MULTIPLIER
            + cache_read_tokens * pin * CACHE_READ_MULTIPLIER + out_tok * pout) / 1e6

def as_text(user):
    """A user prompt given as one string or as a list of segments (a cached prefix, then the rest)."""
    return user if isinstance(user, str) else "".join(user)

# Characters per token assumed when reserving budget. English prose runs near 4 characters per token, but
# digits, symbols and non-Latin scripts can run far denser; 2 keeps the reservation conservative (v0.1.1,
# was 3). Only the reservation uses this: the cost actually charged always comes from the API's usage.
CHARS_PER_TOKEN_RESERVE = 2

def estimate_tokens(text):
    """Prompt tokens for the budget reservation, conservatively: one token per 2 characters, rounded up."""
    return -(-len(as_text(text)) // CHARS_PER_TOKEN_RESERVE)

def worst_case_cost(model, system, user, max_tokens, cache=False):
    """Upper bound for one call: estimated prompt tokens plus the full max_tokens of output.
    Never discounted for cache reads (a read is not guaranteed). With cache=True the whole prompt is
    priced as a cache write (1.25x input), the most a cached call can cost, so the cap stays hard."""
    tok = estimate_tokens(system) + estimate_tokens(user)
    return cost(model, 0, max_tokens, cache_write_tokens=tok) if cache else cost(model, tok, max_tokens)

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
    """Protocol: complete(model, system, user, max_tokens[, cache=True]) -> {"text", "input_tokens",
    "output_tokens"}, optionally "failed_attempts", "stop_reason", "truncated" (True when the reply hit
    max_tokens), "cache_write_tokens" and "cache_read_tokens",
    "model" (the model that served the reply) and, when stop_reason is "refusal", "refusal_category" (may be None).
    effort is passed only when a caller sets one (sent as output_config.effort); official arms never set it.
    user is a string, or (only when cache=True) a list of segments whose first segment is the shared
    prefix to cache. cache is passed only when True, so providers that never cache need not accept it.
    max_attempts: the most attempts (each possibly billed) one complete() call can make."""
    max_attempts = 1

    def complete(self, model, system, user, max_tokens, cache=False, effort=None):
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

    @staticmethod
    def request(system, user, cache):
        """(system, content) for messages.create. With cache, cache_control "ephemeral" marks the end of the
        system prompt and the end of the first user segment (two breakpoints of the four allowed): calls that
        repeat the same system and card (sampled critics, repairs) read that prefix back at 0.1x. A prefix
        shorter than the model's minimum cacheable length is simply not cached by the API (no error)."""
        if not cache:
            return system, as_text(user)
        segs = [user] if isinstance(user, str) else [s for s in user if s]
        mark = {"type": "ephemeral"}
        content = [{"type": "text", "text": segs[0], "cache_control": mark}] + [{"type": "text", "text": s} for s in segs[1:]]
        return [{"type": "text", "text": system, "cache_control": mark}], content

    def complete(self, model, system, user, max_tokens, cache=False, effort=None):
        failed = 0
        sys_arg, content = self.request(system, user, cache)
        # extra_body: the pinned SDK range does not promise an output_config keyword
        extra = {"extra_body": {"output_config": {"effort": effort}}} if effort else {}
        for attempt in range(self.max_attempts):
            try:
                r = self.client.messages.create(model=model, max_tokens=max_tokens, system=sys_arg,
                                                messages=[{"role": "user", "content": content}], **extra)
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
            u = r.usage
            out = {}
            if getattr(r, "model", None):
                out["model"] = r.model
            if stop == "refusal":
                d = getattr(r, "stop_details", None)
                out["refusal_category"] = d.get("category") if isinstance(d, dict) else getattr(d, "category", None)
            return {**out, "text": text, "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                    "cache_write_tokens": getattr(u, "cache_creation_input_tokens", 0) or 0,
                    "cache_read_tokens": getattr(u, "cache_read_input_tokens", 0) or 0,
                    "failed_attempts": failed, "stop_reason": stop, "truncated": stop == "max_tokens"}

class ReplayProvider(Provider):
    """Canned responses: a list (returned in order) or a function(model, system, user) -> text.
    Token counts are rough (4 characters per token) so cost and budget logic can be tested."""
    def __init__(self, responses):
        self.responses, self.i, self.calls = responses, 0, []

    def complete(self, model, system, user, max_tokens, cache=False, effort=None):
        user = as_text(user)
        if callable(self.responses):
            text = self.responses(model, system, user)
        else:
            if self.i >= len(self.responses):
                raise RuntimeError("ReplayProvider ran out of responses")
            text = self.responses[self.i]
        self.i += 1
        self.calls.append({"model": model, "system": system, "user": user, "max_tokens": max_tokens, "cache": cache,
                           **({"effort": effort} if effort else {})})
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
