import pytest
pytestmark = pytest.mark.xfail(strict=True, reason="Round-3 audit (Fable): proven open defects, fixed next")
"""Round-3 audit: each test proves one remaining defect and FAILS on v0.0.5 as audited.
No network, no API key: ReplayProvider and injected fakes only."""
import csv, json, os, sys, tempfile, types, pytest
from killswarm import calibrate, ledger, panel, providers
from killswarm.personas import PERSONAS
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card

EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
GOOD_TEST = "Run an exact binomial test on the 20 flips."

def tmp():
    return tempfile.mkdtemp()

def crit(p=0.7, text="Weak evidence"):
    return json.dumps({"p_kill": p, "cause_probs": EVEN, "objections": [
        {"text": text, "cause": "statistics", "severity": 4, "test": GOOD_TEST, "citations": []}]})

def write_csv(rows):
    path = os.path.join(tmp(), "kl.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "claim", "claim_type", "killed", "cause", "resolved"]); w.writerows(rows)
    return path

def write_card(d, cid, ctype, **extra):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, cid + ".json"), "w") as f:
        json.dump(dict({"claim_id": cid, "claim_text": f"claim text {cid}", "claim_type": ctype}, **extra), f)
    return os.path.join(d, cid + ".json")

ONE = [("case-a", "claim a", "t1", "yes", "our_error", "2026-12-01")]

def header(out):
    with open(os.path.join(out, "summary.csv"), newline="") as f:
        return next(csv.reader(f))

# 1. HIGH (crash before any run): the real calibration cards (C01..C11) carry a "method" field,
#    which load_card rejects, so `killswarm calibrate --cards cards/calib` dies on the first card.
def test_card_with_method_field_loads_and_reaches_the_prompt():
    p = write_card(tmp(), "C01", "novelty_claim", method="Reproduction in our pipeline; search for prior reports.")
    card = load_card(p)  # v0.0.5: ValueError "claim card has unknown fields: ['method']"
    assert "Reproduction in our pipeline" in panel.user_prompt(card)

# 2. HIGH (integrity): a run whose judge failed is scored as a normal samples/panel run (median of the
#    critics, unmerged objections) and neither summary.csv nor summary.json says so.
def test_judge_fallback_is_reported_in_calibration_summary():
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "out"); write_card(cards, "case-a", "t1")
    respond = lambda model, system, user: "not json" if "ROLE: JUDGE" in system else crit()
    s = calibrate.calibrate(cards, ["samples"], 1, 1.0, 50.0, out, dry_run=True, base_rates_csv=write_csv(ONE),
                            provider_factory=lambda: ReplayProvider(respond))
    rep = json.load(open(os.path.join(out, "case-a", "samples-r1", "report.json")))
    assert rep["judge_fallback"] and s["arms"]["samples"]["runs_scored"] == 1  # scored as a samples run
    assert any("fallback" in h for h in header(out)) or any("fallback" in k for k in s["arms"]["samples"])

# 3. HIGH (integrity): a "panel" run in which 7 of 8 critics were dropped and no judge ran is scored
#    as a full panel run; the number of valid critics is not in the summary.
def test_degraded_panel_is_reported_in_calibration_summary():
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "out"); write_card(cards, "case-a", "t1")
    first = PERSONAS[0]["name"]
    respond = lambda model, system, user: crit() if first in system else "not json"
    s = calibrate.calibrate(cards, ["panel"], 1, 1.0, 50.0, out, dry_run=True, base_rates_csv=write_csv(ONE),
                            provider_factory=lambda: ReplayProvider(respond))
    rep = json.load(open(os.path.join(out, "case-a", "panel-r1", "report.json")))
    assert rep["critics_valid"] == 1 and s["arms"]["panel"]["runs_scored"] == 1
    assert any("critic" in h for h in header(out)) or any("critic" in k for k in s["arms"]["panel"])

# 4. HIGH (integrity, P2 measure 3): P2 says the grader "sees the outcome". It sees only the cause
#    CATEGORY, so two different deaths with the same category give the same grader prompt: any objection
#    in the right category is a hit, whether or not it names what really killed the claim.
def test_grader_can_tell_two_deaths_of_the_same_category_apart():
    rows = [("case-a", "GMAT altitude agrees within 0.8 km", "t1", "yes", "our_error", "2026-12-01"),
            ("case-b", "Catalogue cross-match is complete", "t1", "yes", "our_error", "2026-12-01")]
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "case-a", "t1"); write_card(cards, "case-b", "t1")
    grader = ReplayProvider(lambda m, s, u: json.dumps({"hit": False, "matched_index": None, "reason": "r"}))
    calibrate.calibrate(cards, ["single"], 1, 1.0, 50.0, os.path.join(d, "out"), dry_run=True,
                        base_rates_csv=write_csv(rows), provider_factory=lambda: ReplayProvider(lambda m, s, u: crit()),
                        grade=True, grader_factory=lambda: grader)
    prompts = [c["user"] for c in grader.calls]
    assert len(prompts) == 2
    assert prompts[0] != prompts[1]  # v0.0.5: identical, the grader has nothing case-specific to judge against

# 5. MEDIUM (integrity, measure 2): the logged causes follow CAUSE_DESCRIPTIONS, but critics and the judge
#    get only the bare labels (routine_unpublished, determinism, our_error ...) and must guess their meaning.
def test_critics_and_judge_are_given_the_cause_definitions():
    for system in (panel.persona_system(PERSONAS[0]), panel.NEUTRAL_SYSTEM, panel.JUDGE_SYSTEM):
        for cause, text in ledger.CAUSE_DESCRIPTIONS.items():
            assert text in system, f"{cause} definition missing from a forecasting prompt"

# 6. MEDIUM (wasted paid run): summary.csv is written only after the last run, so an interrupt
#    (cancelled job, 6-hour Actions limit, Ctrl-C) loses every finished row and the spend total.
def test_interrupted_calibration_keeps_finished_rows():
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "out"); write_card(cards, "case-a", "t1")
    n = {"calls": 0}
    def respond(model, system, user):
        n["calls"] += 1
        if n["calls"] == 3:
            raise KeyboardInterrupt
        return crit()
    with pytest.raises(KeyboardInterrupt):
        calibrate.calibrate(cards, ["single"], 3, 1.0, 50.0, out, dry_run=True, base_rates_csv=write_csv(ONE),
                            provider_factory=lambda: ReplayProvider(respond))
    path = os.path.join(out, "summary.csv")
    assert os.path.exists(path), "two runs finished and were paid for, but no summary was written"
    assert len(list(csv.DictReader(open(path)))) == 2

# 7. MEDIUM (audit trail): grader calls are made on a throwaway _Run; the prompt and raw reply are never
#    saved, so "Taj checks every match" cannot be checked against what the grader was shown.
def test_grader_calls_are_saved_to_disk():
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "out"); write_card(cards, "case-a", "t1")
    grader = ReplayProvider(lambda m, s, u: json.dumps({"hit": True, "matched_index": 1, "reason": "r"}))
    calibrate.calibrate(cards, ["single"], 1, 1.0, 50.0, out, dry_run=True, base_rates_csv=write_csv(ONE),
                        provider_factory=lambda: ReplayProvider(lambda m, s, u: crit()),
                        grade=True, grader_factory=lambda: grader)
    assert len(grader.calls) == 1
    found = False
    for root, _, files in os.walk(out):
        for f in files:
            found = found or "REAL CAUSE OF DEATH" in open(os.path.join(root, f)).read()
    assert found, "no file under the run folder holds the grader prompt"

def _fake_anthropic(monkeypatch, create):
    mod = types.ModuleType("anthropic")
    class Anthropic:
        def __init__(self, **kw):
            self.messages = types.SimpleNamespace(create=create)
    mod.Anthropic = Anthropic
    monkeypatch.setitem(sys.modules, "anthropic", mod)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-not-real")

# 8. MEDIUM (wasted live run): a wrong key (401) or wrong model id (404) is retried 3 times with
#    backoff on every call, and each failed attempt is charged at the worst case against the caps.
def test_non_retryable_api_error_is_not_retried(monkeypatch):
    calls = []
    class AuthenticationError(Exception):
        status_code = 401
    def create(**kw):
        calls.append(kw); raise AuthenticationError("invalid x-api-key")
    _fake_anthropic(monkeypatch, create)
    prov = providers.AnthropicProvider(backoff=0)
    with pytest.raises(providers.ProviderError):
        prov.complete("claude-haiku-5-5", "sys", "usr", 100)
    assert len(calls) == 1  # v0.0.5: 3

# 9. LOW (wasted calls): a reply cut off at max_tokens is not flagged, so it is treated as bad JSON and
#    "repaired" with the same max_tokens, which will usually be cut off again.
def test_truncated_reply_is_flagged_by_the_provider(monkeypatch):
    def create(**kw):
        return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text='{"p_kill": 0.5, "cau')],
                                     usage=types.SimpleNamespace(input_tokens=10, output_tokens=kw["max_tokens"]),
                                     stop_reason="max_tokens")
    _fake_anthropic(monkeypatch, create)
    r = providers.AnthropicProvider(backoff=0).complete("claude-haiku-5-5", "sys", "usr", 100)
    assert r.get("stop_reason") == "max_tokens" or r.get("truncated") is True

# 10. LOW (integrity, measure 5): a case with one scored repeat counts as spread 0, so an arm that lost
#     two of three repeats looks perfectly stable.
def test_stability_ignores_cases_with_a_single_scored_repeat():
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "out"); write_card(cards, "case-a", "t1")
    n = {"runs": 0}
    def factory():
        n["runs"] += 1
        return ReplayProvider(lambda m, s, u: crit() if n["runs"] == 1 else "not json")
    s = calibrate.calibrate(cards, ["single"], 3, 1.0, 50.0, out, dry_run=True, base_rates_csv=write_csv(ONE),
                            provider_factory=factory)
    a = s["arms"]["single"]
    assert a["runs_scored"] == 1 and a["runs_failed"] == 2 and not a["incomplete"]
    assert a["mean_sd_across_repeats"] is None  # v0.0.5: 0.0, reported as zero spread
