"""Independent audit tests. Each test FAILS on v0.0.2 and documents one defect.
No network, no API key: ReplayProvider / dry-run only."""
import csv, json, os, tempfile, pytest
from killswarm import ledger, panel, score, verify
from killswarm.cli import main
from killswarm.personas import PERSONAS
from killswarm.providers import ReplayProvider

CARD = os.path.join(os.path.dirname(__file__), "..", "cards", "example-toy.json")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}


def tmp():
    return tempfile.mkdtemp()


def crit(p=0.7, objs=None):
    return {"p_kill": p, "cause_probs": EVEN, "objections": objs if objs is not None else [
        {"text": "Weak evidence", "cause": "statistics", "severity": 4,
         "test": "Run an exact binomial test on the 20 flips.", "citations": []}]}


def card():
    from killswarm.schema import load_card
    return load_card(CARD)


# 1. score: ISO times compared as strings; mixed offsets let a forecast made AFTER the
#    outcome be scored (peeking).
def test_score_mixed_offsets_admits_forecast_made_after_outcome():
    p = os.path.join(tmp(), "f.jsonl")
    # forecast at 08:00Z; resolution at 09:00+05:00 == 04:00Z, i.e. 4 h BEFORE the forecast
    # Setup changed by lead decision 5 Dec 2026: resolve() now refuses out-of-order times;
    # this test now simulates a hand-built ledger.
    ledger._append(p, {"kind": "forecast", "claim_id": "a", "claim_type": "t", "claim_sha256": "0" * 64,
                       "p_kill": 0.99, "cause_probs": {"other": 1.0}, "source": "human",
                       "mode": "prospective", "time": "2026-01-01T08:00:00+00:00"})
    ledger._append(p, {"kind": "resolution", "claim_id": "a", "killed": True, "cause": "other",
                       "evidence": "", "time": "2026-01-01T09:00:00+05:00"})
    assert score.score(p)["n"] == 0, "forecast made after the outcome was scored"


# 2. cli._panel: base rate shown to the critics is computed from data that includes the
#    card's own outcome (retrospective calibration on kill_log cases leaks the answer).
def _run_with_csv(rows, claim_id, claim_type):
    d = tmp()
    cpath = os.path.join(d, "card.json")
    json.dump({"claim_id": claim_id, "claim_text": "c", "claim_type": claim_type}, open(cpath, "w"))
    csvp = os.path.join(d, "kl.csv")
    with open(csvp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["case_id", "claim_type", "killed"])
        w.writeheader(); w.writerows(rows)
    out = os.path.join(d, "run")
    main(["--ledger", os.path.join(d, "l.jsonl"), "panel", cpath, "--dry-run", "--out", out,
          "--base-rates", csvp, "--arm", "single"])
    return json.loads(open(os.path.join(out, "calls.jsonl")).readline())["user"]


def test_base_rate_prompt_does_not_depend_on_own_outcome(capsys):
    others = [{"case_id": "o1", "claim_type": "cand", "killed": "yes"},
              {"case_id": "o2", "claim_type": "cand", "killed": "no"}]
    u_killed = _run_with_csv(others + [{"case_id": "me", "claim_type": "cand", "killed": "yes"}], "me", "cand")
    u_held = _run_with_csv(others + [{"case_id": "me", "claim_type": "cand", "killed": "no"}], "me", "cand")
    assert u_killed == u_held, "prompt base rate changes with the claim's own recorded outcome"


# 3. cli: --dry-run --register writes CANNED output into the ledger, labelled exactly like a
#    real panel forecast.
def test_dry_run_forecast_not_registered_as_real(capsys):
    d = tmp(); led = os.path.join(d, "f.jsonl")
    try:
        main(["--ledger", led, "panel", CARD, "--dry-run", "--out", os.path.join(d, "r"), "--register"])
    except (SystemExit, ValueError):
        return  # refusing is a valid fix
    e = ledger.read(led)
    assert not e or "dry" in e[0]["source"], f"canned forecast registered as {e[0]['source']!r}"


# 4. panel._Run.call: budget checked only before a call, so one call can blow past the
#    'hard' cap, and the report then says budget_stopped=False.
def test_budget_is_a_hard_cap():
    prov = ReplayProvider(lambda m, s, u: json.dumps(crit()))
    r = panel.run_kill(card(), prov, arm="single", budget_usd=1e-6)
    assert r["cost_usd"] <= r["budget_usd"] or r["budget_stopped"], \
        f"spent {r['cost_usd']} on a {r['budget_usd']} cap and reported not stopped"


# 5. cli/panel: --budget nan (or inf) is accepted and disables the cap entirely.
def test_nan_budget_rejected(capsys):
    d = tmp()
    with pytest.raises((SystemExit, ValueError)):
        main(["--ledger", os.path.join(d, "f.jsonl"), "panel", CARD, "--dry-run",
              "--out", os.path.join(d, "r"), "--budget", "nan"])


# 6. cli: a budget-stopped run (1 of 8 critics, no judge) is registered under the same
#    source label as a full panel, contaminating the arm's calibration record.
def test_budget_stopped_run_not_registered_as_full_arm(capsys):
    d = tmp(); led = os.path.join(d, "f.jsonl")
    try:
        s = main(["--ledger", led, "panel", CARD, "--dry-run", "--out", os.path.join(d, "r"),
                  "--register", "--budget", "1e-9"])
    except (SystemExit, ValueError):
        return
    assert s["budget_stopped"]
    e = ledger.read(led)
    assert not e or e[0]["source"] != "panel:panel:claude-haiku-5-5+claude-opus-5-5", \
        "partial (budget-stopped) run registered as a full panel forecast"


# 7. ledger.verify: deleting the tail (e.g. an embarrassing resolution) is not detected.
def test_verify_detects_tail_truncation():
    p = os.path.join(tmp(), "f.jsonl")
    ledger.register(p, "a", "x", "t", 0.1, {"other": 1.0}, when="2026-01-01T00:00:00+00:00")
    ledger.resolve(p, "a", True, "other", when="2026-01-02T00:00:00+00:00")
    lines = open(p).readlines()
    open(p, "w").writelines(lines[:-1])
    assert not ledger.verify(p), "removing the last entry leaves verify() == True"


# 8. ledger.register: cause_probs only checked for sum; negative values (and NaN) accepted.
def test_register_rejects_negative_cause_probs():
    p = os.path.join(tmp(), "f.jsonl")
    with pytest.raises(ValueError):
        ledger.register(p, "a", "x", "t", 0.5, {"other": 1.5, "statistics": -0.5})


# 9. ledger.register/resolve: `when` is unvalidated; garbage or out-of-order times are
#    chained and verify() passes, and score() then orders by string.
def test_register_rejects_unparseable_or_backdated_time():
    p = os.path.join(tmp(), "f.jsonl")
    ledger.register(p, "a", "x", "t", 0.5, {}, when="2026-06-01T00:00:00+00:00")
    with pytest.raises(ValueError):
        ledger.register(p, "b", "y", "t", 0.5, {}, when="2020-01-01T00:00:00+00:00")


# 10. ledger.verify: crashes (KeyError) on an entry with a stripped field instead of
#     reporting the ledger as not intact.
def test_verify_returns_false_on_malformed_entry():
    p = os.path.join(tmp(), "f.jsonl")
    ledger.register(p, "a", "x", "t", 0.5, {})
    e = json.loads(open(p).read()); del e["prev"]
    open(p, "w").write(json.dumps(e) + "\n")
    assert ledger.verify(p) is False


# 11. panel: judge's raised_by is not bounded by the number of valid critics, so the
#     ranking can be driven by an invented consensus.
def test_judge_raised_by_bounded_by_critics():
    o = [{"text": "Weak", "cause": "statistics", "severity": 4, "raised_by": 99,
          "test": "Run an exact binomial test on the 20 flips.", "citations": []}]
    prov = ReplayProvider([json.dumps(crit()), json.dumps(crit()), json.dumps(crit()),
                           json.dumps(crit(objs=o))])
    r = panel.run_kill(card(), prov, personas=PERSONAS[:3])
    assert all(x["raised_by"] <= r["critics_valid"] for x in r["objections"])


# 12. verify.ARXIV_RE: any NNNN.NNNN(N) is an arXiv id (dates/decimals, impossible months);
#     old-style ids are missed and reported as "no identifier".
def test_arxiv_regex_false_positive_date():
    assert verify.extract_ids(["Data release of 2026.1205, table 3"]) == []


def test_arxiv_regex_old_style_id():
    assert verify.extract_ids(["arXiv:astro-ph/0601001"]) == ["arxiv:astro-ph/0601001"]
