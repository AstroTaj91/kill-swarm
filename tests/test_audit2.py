import pytest
pytestmark = pytest.mark.xfail(strict=True, reason="Round-2 audit: proven open defects, to be fixed next round (see claude/Build_Loop.md)")
"""Independent audit, round 2 (v0.0.4). Each test FAILS on v0.0.4 and documents one defect.
No network, no API key, no ledger outside temp dirs: ReplayProvider / injected fakes only."""
import csv, json, os, tempfile, pytest
from killswarm import calibrate, ledger, panel, providers, verify
from killswarm.cli import main
from killswarm.personas import PERSONAS
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card

HERE = os.path.dirname(os.path.abspath(__file__))
KILL_LOG = os.path.join(HERE, "..", "data", "kill_log.csv")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
GOOD_TEST = "Run an exact binomial test on the 20 flips."


def tmp():
    return tempfile.mkdtemp()


def obj(cause="statistics", cites=(), **kw):
    return dict({"text": "Weak evidence", "cause": cause, "severity": 4, "test": GOOD_TEST,
                 "citations": list(cites)}, **kw)


def crit(objs=None, p=0.7):
    return json.dumps({"p_kill": p, "cause_probs": EVEN, "objections": objs if objs is not None else [obj()]})


def write_card(d, cid, ctype, text=None):
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, cid + ".json")
    json.dump({"claim_id": cid, "claim_text": text or f"claim {cid}", "claim_type": ctype}, open(p, "w"))
    return p


def write_csv(rows):
    p = os.path.join(tmp(), "kl.csv")
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "claim_type", "killed", "cause", "resolved"]); w.writerows(rows)
    return p


# 1. MONEY. panel._Run.call checks ONE worst-case attempt against the cap, but AnthropicProvider
#    makes up to 3 attempts, each charged at the worst case afterwards. The "hard cap" is passed.
class _Flaky:
    """Stands in for anthropic.Anthropic: fails `fail` times, then succeeds."""
    def __init__(self, fail):
        self.n, self.fail, self.messages = 0, fail, self
    def create(self, **kw):
        self.n += 1
        if self.n <= self.fail:
            raise TimeoutError("slow")
        class U: input_tokens, output_tokens = 10, 10
        class B: type, text = "text", "{}"
        class R: usage, content = U, [B]
        return R


def _anthropic(fail):
    p = providers.AnthropicProvider.__new__(providers.AnthropicProvider)
    p.client, p.retries, p.backoff = _Flaky(fail), 3, 0
    return p


@pytest.mark.parametrize("fail", [2, 5])  # 2 = success on 3rd attempt; 5 = all 3 attempts fail
def test_retries_cannot_push_spend_past_hard_cap(fail):
    worst = providers.worst_case_cost("claude-opus-5-5", "sys", "usr", 4000)
    run = panel._Run(_anthropic(fail), 1.5 * worst)  # cap allows one worst-case attempt, not three
    run.call("critic", "claude-opus-5-5", "sys", "usr")
    assert run.spent <= run.budget, f"charged {run.spent / worst:.2f} x worst case on a 1.5 x cap"


# 2. LEDGER. ledger._append never checks the head file before appending, so the NEXT append
#    after a tail truncation rewrites the head to match and verify() passes again.
def test_append_after_tail_truncation_does_not_launder_it():
    p = os.path.join(tmp(), "f.jsonl")
    ledger.register(p, "a", "x", "t", 0.1, {"other": 1.0}, when="2026-01-01T00:00:00+00:00")
    ledger.resolve(p, "a", True, "other", when="2026-01-02T00:00:00+00:00")
    lines = open(p).readlines()
    open(p, "w").writelines(lines[:-1])          # delete the embarrassing resolution
    assert not ledger.verify(p)                  # caught ... until the next append
    try:
        ledger.register(p, "b", "y", "t", 0.5, {"other": 1.0}, when="2026-01-03T00:00:00+00:00")
    except ValueError:
        return  # refusing to append to a ledger that fails verify() is a valid fix
    assert not ledger.verify(p), "truncation hidden by an ordinary later append"


# 3. P2 SCORING. calibrate._top breaks ties by the order of ledger.CAUSES, whose first entry is
#    'statistics'. With no earlier killed case the base arm is uniform, yet on the REAL kill log
#    it scores a full cause hit on m10-xray (logged cause: statistics) with zero information.
def test_uniform_causes_do_not_score_a_full_cause_hit():
    d = tmp(); cards = os.path.join(d, "cards")
    write_card(cards, "m10-xray", "detection_method")
    s = calibrate.calibrate(cards, ["base"], 1, 1.0, 1.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=KILL_LOG)
    hit = s["arms"]["base"]["cause_hit_rate_killed"]
    assert hit is not None and hit < 0.5, f"uniform cause_probs scored cause hit {hit}"


# 4. P2 SCORING. A run that ends with no forecast for a reason other than the budget (all critic
#    output invalid) is silently dropped from Brier, and the arm is still reported complete.
#    P2 excludes only budget-stopped runs; arms can then be compared on different case sets.
def test_non_budget_failure_not_silently_excluded():
    rows = [("a", "t1", "yes", "prior_art", "2026-12-01"), ("b", "t1", "yes", "prior_art", "2026-12-02"),
            ("c", "t1", "no", "", "2026-12-03"), ("d", "t2", "yes", "statistics", "2026-12-04")]
    csvp = write_csv(rows); d = tmp(); cards = os.path.join(d, "cards")
    for cid, ct, *_ in rows:
        write_card(cards, cid, ct)
    fn = lambda m, s, u: "I refuse to answer in JSON." if "claim b" in u else crit()
    s = calibrate.calibrate(cards, ["single"], 1, 1.0, 50, os.path.join(d, "o"), dry_run=False,
                            base_rates_csv=csvp, provider_factory=lambda: ReplayProvider(fn))
    a = s["arms"]["single"]
    assert a["incomplete"] or a["cases_scored"] == 4, \
        f"failed case dropped from scoring ({a['cases_scored']}/4 cases) and arm not flagged incomplete"


# 5. P2 LEAVE-ONE-OUT. score.loo_pool: when the claim's own resolved date is missing or unreadable
#    (load_seed turns it into None silently), the pool keeps EVERY other case, including ones
#    resolved later. P2 allows only cases resolved before this one.
def test_missing_own_date_does_not_admit_later_cases():
    csvp = write_csv([("a", "t", "no", "", "2026-12-1x"),          # typo in the date
                      ("b", "t", "yes", "statistics", "2026-12-05")])
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "a", "t")
    try:
        calibrate.calibrate(cards, ["base"], 1, 1.0, 1.0, os.path.join(d, "o"), dry_run=True, base_rates_csv=csvp)
    except ValueError:
        return  # refusing a case with no usable resolved date is a valid fix
    rows = [r for r in csv.DictReader(open(os.path.join(d, "o", "summary.csv"))) if r["case_id"] == "a"]
    assert not rows or float(rows[0]["p_kill"]) == 0.5, \
        f"base arm used a case resolved later (p_kill {rows[0]['p_kill']})"


# 6. P1/P2. cli._panel --register accepts a card whose claim_id is a resolved retrospective case
#    in the kill log, and writes it to the ledger as a 'prospective' forecast.
def test_retrospective_case_cannot_be_registered_as_prospective():
    d = tmp(); led = os.path.join(d, "f.jsonl")
    cp = write_card(os.path.join(d, "cards"), "m10-xray", "detection_method")
    try:
        main(["--ledger", led, "panel", cp, "--arm", "base", "--register", "--base-rates", KILL_LOG,
              "--out", os.path.join(d, "r")])
    except SystemExit:
        pass
    assert not ledger.read(led), "a resolved kill-log case was registered as a prospective forecast"


# 7. PROMPT. panel.user_prompt says "X% of past claims of type T were killed". When no earlier case
#    of type T exists, cli._base_rate silently substitutes the overall rate, so the prompt states a
#    false fact. Real data: sarin-window-discovery (novelty_claim, 1 Dec) has zero earlier
#    novelty claims; the critics are told "33% of past claims of type 'novelty_claim' ... were killed".
#    (The figure is also Laplace-smoothed, so even a true 1-of-1 is shown as 67%.)
def test_prompt_does_not_attribute_overall_rate_to_claim_type():
    d = tmp(); out = os.path.join(d, "r")
    cp = write_card(os.path.join(d, "cards"), "sarin-window-discovery", "novelty_claim")
    main(["--ledger", os.path.join(d, "f.jsonl"), "panel", cp, "--arm", "single", "--dry-run",
          "--base-rates", KILL_LOG, "--out", out])
    user = json.loads(open(os.path.join(out, "calls.jsonl")).readline())["user"]
    assert "of type 'novelty_claim'" not in user, "prompt: " + user.split("\n\n")[-1]


# 8. JUDGE. panel.constrain_judge keeps a citation string if ANY id in it was given by a critic,
#    so the judge can add an invented id by putting it in the same string as a real one.
def test_judge_cannot_smuggle_invented_id_next_to_given_one():
    given = obj(cites=["arXiv:2502.09858"])
    judge = [obj(cites=["arXiv:2502.09858; arXiv:2601.07606"], raised_by=2)]
    prov = ReplayProvider([crit([given]), crit([given]), crit(judge)])
    r = panel.run_kill(load_card(os.path.join(HERE, "..", "cards", "example-toy.json")), prov, personas=PERSONAS[:2])
    cites = [c for o in r["objections"] for c in o["citations"]]
    assert not any("2601.07606" in c for c in cites), f"invented id kept: {cites}"


# 9. P2 MEASURE 6 ("Cost and minutes per run"): the runner records cost but no time per run.
def test_calibration_records_minutes_per_run():
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "m10-xray", "detection_method")
    s = calibrate.calibrate(cards, ["single"], 1, 1.0, 1.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=KILL_LOG)
    keys = list(calibrate.COLUMNS) + list(s["arms"]["single"])
    assert any(w in k for k in keys for w in ("minute", "second", "duration", "elapsed", "time")), keys


# 10. VERIFY. ARXIV_RE only rejects impossible months: any decimal with a valid YYMM and 4 digits
#     is taken as an arXiv id, though ids from 2015 on have 5 digits. Measurements in citation text
#     then count as identifiers (never flagged 'no identifier', and --verify queries arXiv for them).
def test_arxiv_regex_ignores_post_2014_four_digit_decimals():
    assert verify.extract_ids(["Exposure 2401.1234 s, Smith et al. (2024)"]) == []
