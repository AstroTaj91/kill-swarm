"""Model providers: a real one (Anthropic), and a replay one for tests and dry runs."""
import json, os, time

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
    """A call failed after retries. failed_attempts says how many attempts were made and may be billed."""
    def __init__(self, message, failed_attempts):
        super().__init__(message)
        self.failed_attempts = failed_attempts

class Provider:
    """Protocol: complete(model, system, user, max_tokens) -> {"text", "input_tokens", "output_tokens"}.
    max_attempts: the most attempts (each possibly billed) one complete() call can make."""
    max_attempts = 1

    def complete(self, model, system, user, max_tokens):
        raise NotImplementedError

class AnthropicProvider(Provider):
    """Real calls. Our own loop below is the only retry loop (the SDK client is built with
    max_retries=0), and `max_attempts` is the single source of truth for how many attempts one
    call may make: the budget reserves worst case x max_attempts before every call."""
    def __init__(self, retries=3, backoff=1.0):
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

    def complete(self, model, system, user, max_tokens):
        failed = 0
        for attempt in range(self.max_attempts):
            try:
                r = self.client.messages.create(model=model, max_tokens=max_tokens, system=system,
                                                messages=[{"role": "user", "content": user}])
                text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
                return {"text": text, "input_tokens": r.usage.input_tokens,
                        "output_tokens": r.usage.output_tokens, "failed_attempts": failed}
            except Exception as e:
                failed += 1  # a timed-out request may still have been billed
                if attempt == self.max_attempts - 1:
                    raise ProviderError(f"{type(e).__name__}: {e}", failed) from e
                time.sleep(self.backoff * 2 ** attempt)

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
