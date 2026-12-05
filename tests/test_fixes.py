"""Tests for the v0.0.3 fixes beyond the audit file (A to E, plus extra checks on 3, 4, 6)."""
import csv, json, os, tempfile, pytest
from killswarm import ledger, panel, providers, score
from killswarm.cli import main
from killswarm.personas import PERSONAS
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card

HERE = os.path.dirname(__file__)
CARD = os.path.join(HERE, "..", "cards", "example-toy.json")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
GOOD_TEST = "Run an exact binomial test on the 20 flips."

def tmp():
    return tempfile.mkdtemp()

def obj(cause="statistics", test=GOOD_TEST, cites=(), **kw):
    return dict({"text": "Weak evidence", "cause": cause, "severity": 4, "test": test,
                 "citations": list(cites)}, **kw)

def crit(objs, p=0.7):
    return json.dumps({"p_kill": p, "cause_probs": EVEN, "objections": objs})

def card():
    return load_card(CARD)

# A. seeded baseline
def _seed_file(rows):
    p = os.path.join(tmp(), "seed.csv")
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["case_id", "claim_type", "killed", "resolved"])
        w.writeheader(); w.writerows(rows)
    return p

def test_score_seeded_baseline_uses_only_earlier_cases():
    led = os.path.join(tmp(), "f.jsonl")
    ledger.register(led, "x", "c", "t", 0.9, {"other": 1.0}, when="2026-03-01T00:00:00+00:00")
    ledger.resolve(led, "x", True, "other", when="2026-06-01T00:00:00+00:00")
    seed = _seed_file([
        {"case_id": "s1", "claim_type": "t", "killed": "yes", "resolved": "2026-01-01"},
        {"case_id": "s2", "claim_type": "t", "killed": "yes", "resolved": "2026-02-01"},
        {"case_id": "late", "claim_type": "t", "killed": "no", "resolved": "2026-07-01"},   # after: ignored
        {"case_id": "nodate", "claim_type": "t", "killed": "no", "resolved": ""},            # unknown: ignored
        {"case_id": "x", "claim_type": "t", "killed": "no", "resolved": "2026-01-15"}])      # own row: ignored
    plain, seeded = score.score(led), score.score(led, seed_csv=seed)
    assert plain["brier_base_rate"] == pytest.approx(0.25)       # prior 0.5, outcome 1
    assert seeded["brier_base_rate"] == pytest.approx((1 - 3 / 4) ** 2)  # 2 kills of 2: (2+1)/(2+2)
    assert "no seed" in plain["baseline"] and seed in seeded["baseline"]

def test_cli_score_reports_baseline(capsys):
    led = os.path.join(tmp(), "f.jsonl")
    ledger.register(led, "x", "c", "t", 0.9, {"other": 1.0}, when="2026-03-01T00:00:00+00:00")
    ledger.resolve(led, "x", True, "other", when="2026-06-01T00:00:00+00:00")
    main(["--ledger", led, "score", "--seed", _seed_file([])])
    assert "baseline" in json.loads(capsys.readouterr().out)

# B. workflow
def test_workflow_scopes_key_and_pins():
    wf = open(os.path.join(HERE, "..", ".github", "workflows", "swarm-run.yml")).read()
    assert wf.count("secrets.ANTHROPIC_API_KEY") == 1
    step = wf.split("secrets.ANTHROPIC_API_KEY")[0].rsplit("- name:", 1)[1]
    assert step.startswith(" Run panel")  # the key lives in the panel step only, not job env or pip install
    assert "concurrency:" in wf and 'anthropic>=0.40,<1' in wf

# C. claim_id sanitising
@pytest.mark.parametrize("bad", ["../x", "a/b", "a b", "..", ".", "x\n", "é", ""])
def test_claim_id_rejected(bad):
    p = os.path.join(tmp(), "c.json")
    json.dump({"claim_id": bad, "claim_text": "t", "claim_type": "k"}, open(p, "w"))
    with pytest.raises(ValueError):
        load_card(p)

def test_claim_id_ok():
    assert card().claim_id == "toy-coin-14of20"

# D. judge limits
def test_judge_cannot_make_vague_concrete_or_add_citations():
    vague = obj("prior_art", test="look closer")
    given = obj("statistics", cites=["arXiv:2502.09858"])
    judge = [obj("prior_art", cites=[], raised_by=2),                                  # was vague everywhere
             obj("statistics", cites=["arXiv:2502.09858", "arXiv:2601.07606", "Made Up 2020"], raised_by=2)]
    prov = ReplayProvider([crit([vague]), crit([given]), crit(judge)])
    r = panel.run_kill(card(), prov, personas=PERSONAS[:2])
    assert [o["cause"] for o in r["objections"]] == ["statistics"]
    assert r["objections"][0]["citations"] == ["arXiv:2502.09858"]
    assert [o["cause"] for o in r["vague"]] == ["prior_art"]

# E. failed attempts are charged
class _Boom:
    def __init__(self, fail_times):
        self.n, self.fail = 0, fail_times
        self.messages = self
    def create(self, **kw):
        self.n += 1
        if self.n <= self.fail:
            raise TimeoutError("slow")
        class U: input_tokens, output_tokens = 10, 10
        class B: type, text = "text", "{}"
        class R: usage, content = U, [B]
        return R

def _prov(fail):
    p = providers.AnthropicProvider.__new__(providers.AnthropicProvider)
    p.client, p.retries, p.backoff = _Boom(fail), 3, 0
    return p

def test_provider_reports_failed_attempts():
    assert _prov(2).complete("claude-haiku-5-5", "s", "u", 100)["failed_attempts"] == 2
    with pytest.raises(providers.ProviderError) as e:
        _prov(5).complete("claude-haiku-5-5", "s", "u", 100)
    assert e.value.failed_attempts == 3

def test_run_charges_failed_attempts():
    run = panel._Run(_prov(2), 1.0)
    assert run.call("critic", "claude-haiku-5-5", "sys", "usr", max_tokens=1000) == "{}"
    worst = providers.worst_case_cost("claude-haiku-5-5", "sys", "usr", 1000)
    assert run.spent == pytest.approx(providers.cost("claude-haiku-5-5", 10, 10) + 2 * worst)
    run = panel._Run(_prov(9), 1.0)
    assert run.call("critic", "claude-haiku-5-5", "sys", "usr", max_tokens=1000) is None
    assert run.spent == pytest.approx(3 * worst)

# extras for 3, 4, 5, 6
def test_budget_refuses_when_worst_case_would_exceed():
    class P(ReplayProvider):
        def complete(self, model, system, user, max_tokens, **kw):  # critics are called with cache=True
            # every reply uses its whole output room (a reply can never be longer than max_tokens)
            r = super().complete(model, system, user, max_tokens, **kw); r["output_tokens"] = max_tokens; return r
    prov = P(lambda m, s, u: crit([obj()]))
    r = panel.run_kill(card(), prov, budget_usd=0.0025)
    # v0.1.0: critics have 1500 tokens of output room (was 4000), so more calls fit under the same cap
    assert 2 <= len(prov.calls) < 8 and r["budget_stopped"] and r["cost_usd"] <= 0.0025

@pytest.mark.parametrize("bad", [float("nan"), float("inf"), 0, -1, "1", True])
def test_run_kill_rejects_bad_budget(bad):
    with pytest.raises(ValueError):
        panel.run_kill(card(), ReplayProvider([]), budget_usd=bad)

def test_dry_run_register_refused_and_ledger_untouched():
    d = tmp(); led = os.path.join(d, "f.jsonl")
    with pytest.raises(SystemExit) as e:
        main(["--ledger", led, "panel", CARD, "--dry-run", "--register", "--out", os.path.join(d, "r")])
    assert "dry-run" in str(e.value) and not os.path.exists(led)

def test_budget_stopped_real_run_refused_but_report_saved(monkeypatch):
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: ReplayProvider(lambda m, s, u: crit([obj()])))
    d = tmp(); led = os.path.join(d, "f.jsonl"); out = os.path.join(d, "r")
    with pytest.raises(SystemExit) as e:
        main(["--ledger", led, "panel", CARD, "--register", "--out", out, "--budget", "0.003"])
    assert "budget" in str(e.value) and os.path.exists(os.path.join(out, "report.json"))
    assert not os.path.exists(led)

def test_cli_rejects_nonpositive_budget():
    for b in ("0", "-1", "inf"):
        with pytest.raises(SystemExit):
            main(["panel", CARD, "--dry-run", "--out", os.path.join(tmp(), "r"), "--budget", b])

def test_verify_needs_head_file():
    p = os.path.join(tmp(), "f.jsonl")
    ledger.register(p, "a", "x", "t", 0.5, {})
    assert ledger.verify(p)
    os.remove(p + ".head")
    assert not ledger.verify(p)
    open(p, "w").write("not json\n")
    assert ledger.verify(p) is False

def test_when_needs_offset():
    p = os.path.join(tmp(), "f.jsonl")
    for w in ("2026-01-01T00:00:00", "garbage"):
        with pytest.raises(ValueError):
            ledger.register(p, "a", "x", "t", 0.5, {}, when=w)
    with pytest.raises(ValueError):
        ledger.register(p, "a", "x", "t", 0.5, {"other": float("nan")}, when="2026-01-01T00:00:00+00:00")

# F. resolve() time order (decision 5 Dec 2026)
def _led_with_forecast(when="2026-01-01T08:00:00+00:00"):
    p = os.path.join(tmp(), "f.jsonl")
    ledger.register(p, "a", "x", "t", 0.5, {}, when=when)
    return p

def test_resolve_before_forecast_refused():
    p = _led_with_forecast()
    with pytest.raises(ValueError):
        ledger.resolve(p, "a", False, when="2026-01-01T07:59:00+00:00")
    assert len(ledger.read(p)) == 1

def test_resolve_compares_datetimes_not_strings():
    p = _led_with_forecast()  # 08:00Z
    with pytest.raises(ValueError):  # 09:00+05:00 is 04:00Z, earlier than the forecast
        ledger.resolve(p, "a", False, when="2026-01-01T09:00:00+05:00")
    ledger.resolve(p, "a", False, when="2026-01-01T14:00:00+05:00")  # 09:00Z: fine
    assert ledger.verify(p)

def test_resolve_not_before_previous_entry_or_latest_forecast():
    p = _led_with_forecast("2026-01-01T08:00:00+00:00")
    ledger.register(p, "b", "y", "t", 0.5, {}, when="2026-01-02T00:00:00+00:00")
    with pytest.raises(ValueError):  # after a's forecast, but before the previous entry (b)
        ledger.resolve(p, "a", False, when="2026-01-01T12:00:00+00:00")
    ledger.resolve(p, "a", False, when="2026-01-02T00:00:00+00:00")  # equal times are allowed

def test_resolve_after_latest_of_several_forecasts():
    p = _led_with_forecast("2026-01-01T08:00:00+00:00")
    ledger.register(p, "a", "x", "t", 0.6, {}, when="2026-01-03T00:00:00+00:00")
    with pytest.raises(ValueError):
        ledger.resolve(p, "a", True, "other", when="2026-01-02T00:00:00+00:00")
    ledger.resolve(p, "a", True, "other", when="2026-01-03T00:00:01+00:00")

def test_resolve_without_forecast_and_format_still_checked():
    p = os.path.join(tmp(), "f.jsonl")
    ledger.resolve(p, "z", False, when="2026-01-01T00:00:00+00:00")  # no forecast: only order vs previous entry
    with pytest.raises(ValueError):
        ledger.resolve(p, "y", False, when="2026-01-01T00:00:00")  # no offset

# G. v0.0.5 extras: clean errors (one line, no traceback) for bad calibrate inputs and a missing package
def _calib_dir(cards):
    d = tmp(); cdir = os.path.join(d, "cards"); os.makedirs(cdir)
    for fname, cid in cards:
        json.dump({"claim_id": cid, "claim_text": "t", "claim_type": "detection_method"},
                  open(os.path.join(cdir, fname), "w"))
    return d, cdir

KILL_LOG = os.path.join(HERE, "..", "data", "kill_log.csv")

def test_calibrate_duplicate_card_ids_clean_error():
    from killswarm import calibrate
    d, cdir = _calib_dir([("a.json", "m10-xray"), ("b.json", "m10-xray")])
    with pytest.raises(ValueError, match="duplicate claim_id m10-xray in a.json and b.json"):
        calibrate.calibrate(cdir, ["base"], 1, 1.0, 1.0, os.path.join(d, "o"), dry_run=True, base_rates_csv=KILL_LOG)
    with pytest.raises(SystemExit) as e:
        main(["calibrate", "--cards", cdir, "--arms", "base", "--dry-run", "--out", os.path.join(d, "o"),
              "--base-rates", KILL_LOG])
    assert "duplicate claim_id" in str(e.value) and "\n" not in str(e.value)

def test_calibrate_missing_cards_folder_clean_error():
    with pytest.raises(SystemExit) as e:
        main(["calibrate", "--cards", os.path.join(tmp(), "nope"), "--dry-run", "--out", os.path.join(tmp(), "o"),
              "--base-rates", KILL_LOG])
    assert str(e.value).startswith("calibrate: cards folder not found") and "\n" not in str(e.value)

def test_missing_anthropic_package_clean_error(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules, "anthropic", None)  # import anthropic now raises ImportError
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    with pytest.raises(SystemExit) as e:
        main(["panel", CARD, "--out", os.path.join(tmp(), "r")])
    assert "anthropic package is not installed" in str(e.value) and "\n" not in str(e.value)
    d, cdir = _calib_dir([("a.json", "m10-xray")])
    with pytest.raises(SystemExit) as e:  # live calibration fails before any run, nothing written
        main(["calibrate", "--cards", cdir, "--arms", "base,single", "--out", os.path.join(d, "o"),
              "--base-rates", KILL_LOG])
    assert "anthropic package is not installed" in str(e.value) and "\n" not in str(e.value)
    assert not os.path.exists(os.path.join(d, "o"))

def test_missing_api_key_clean_error(monkeypatch):
    import sys, types
    monkeypatch.setitem(sys.modules, "anthropic", types.SimpleNamespace(Anthropic=lambda **kw: None))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(SystemExit) as e:
        main(["panel", CARD, "--out", os.path.join(tmp(), "r")])
    assert "ANTHROPIC_API_KEY is not set" in str(e.value)

# ======================================================================== v0.0.6 (round-3 audit follow-ups)
import sys, types
from killswarm import calibrate

def _cal_csv(rows):
    p = os.path.join(tmp(), "kl.csv")
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "claim", "claim_type", "killed", "cause", "resolved"]); w.writerows(rows)
    return p

def _cal_card(d, cid, ctype="t1", **extra):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, cid + ".json"), "w") as f:
        json.dump(dict({"claim_id": cid, "claim_text": f"claim text {cid}", "claim_type": ctype}, **extra), f)

def _notes(rows):
    p = os.path.join(tmp(), "notes.csv")
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "note"]); w.writerows(rows)
    return p

KL2 = [("case-a", "claim a", "t1", "yes", "our_error", "2026-12-01"),
       ("case-b", "claim b", "t1", "no", "", "2026-12-02")]
GRADE_HIT = json.dumps({"hit": True, "matched_index": 1, "reason": "r"})

# ---- 1. method field
def test_method_must_be_a_string_and_empty_method_leaves_the_prompt_unchanged():
    d = tmp(); _cal_card(d, "x", method=["not", "a", "string"])
    with pytest.raises(ValueError, match="method must be a string"):
        load_card(os.path.join(d, "x.json"))
    assert '"method"' not in panel.user_prompt(card())  # old cards: same prompt as before the field existed
    _cal_card(d, "y", method="Reproduce in GMAT.")
    c = load_card(os.path.join(d, "y.json"))
    assert c.to_dict()["method"] == "Reproduce in GMAT." and load_card(os.path.join(d, "y.json")) == c

# ---- 2/3. judge fallback and degraded runs
def test_degraded_threshold_six_of_eight_and_judge_skip():
    def run(n_valid):
        valid = {p["name"] for p in PERSONAS[:n_valid]}
        respond = lambda m, s, u: (crit([obj()]) if "ROLE: JUDGE" in s or any(v in s for v in valid) else "not json")
        return panel.run_kill(card(), ReplayProvider(respond), arm="panel")
    r6, r5, r1 = run(6), run(5), run(1)
    assert r6["critics_valid"] == 6 and not r6["degraded"] and r6["judge_status"] == "ok"
    assert r5["degraded"] and "5 of 8 critics valid" in r5["degraded_reason"]
    assert r1["degraded"] and r1["judge_status"] == "skipped" and "judge not called" in r1["degraded_reason"]
    assert not r1["judge_fallback"]  # skipped is not a fallback: the judge was never called
    single = panel.run_kill(card(), ReplayProvider([crit([obj()])]), arm="single")
    assert not single["degraded"] and single["judge_status"] == "not_applicable"

def test_three_judge_fallbacks_mark_the_arm_incomplete():
    d = tmp(); cards = os.path.join(d, "cards"); _cal_card(cards, "case-a")
    respond = lambda m, s, u: "not json" if "ROLE: JUDGE" in s else crit([obj()])
    s = calibrate.calibrate(cards, ["samples"], 3, 1.0, 50.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=_cal_csv(KL2[:1]), provider_factory=lambda: ReplayProvider(respond))
    a = s["arms"]["samples"]
    assert a["runs_scored"] == 3 and a["runs_judge_fallback"] == 3 and a["runs_scored_flawed"] == 3
    assert a["incomplete"] and "judge fallback" in a["incomplete_reason"]
    rows = list(csv.DictReader(open(os.path.join(d, "o", "summary.csv"))))
    assert [r["judge_fallback"] for r in rows] == ["True"] * 3 and rows[0]["n_valid_critics"] == "8"

# ---- 4. outcome notes: grader only
def test_outcome_note_reaches_the_grader_only():
    d = tmp(); cards = os.path.join(d, "cards"); _cal_card(cards, "case-a"); _cal_card(cards, "case-b")
    out = os.path.join(d, "o"); note = "GMAT disagreed by 40 km because of a frame bug in our export."
    prov = ReplayProvider(lambda m, s, u: GRADE_HIT if "ROLE: GRADER" in s else crit([obj()]))
    s = calibrate.calibrate(cards, ["single"], 1, 1.0, 50.0, out, dry_run=True, base_rates_csv=_cal_csv(KL2),
                            provider_factory=lambda: prov, grade=True, grader_factory=lambda: prov,
                            outcome_notes=_notes([("case-a", note)]))
    graders = [c for c in prov.calls if "ROLE: GRADER" in c["system"]]
    assert len(graders) == 1 and f"WHAT ACTUALLY KILLED IT: {note}" in graders[0]["user"]
    assert "CLAIM AS LOGGED: claim a" in graders[0]["user"]
    assert all(note not in c["user"] and note not in c["system"] for c in prov.calls if c not in graders)
    for cid in ("case-a", "case-b"):
        assert note not in open(os.path.join(out, cid, "single-r1", "calls.jsonl")).read()
    assert note in open(os.path.join(out, "case-a", "single-r1", "grader_calls.jsonl")).read()
    assert s["grader_basis"] == "note" and s["outcome_notes_sha256"]
    g = list(csv.DictReader(open(os.path.join(out, "grades.csv"))))
    assert g[0]["grader_basis"] == "note" and g[0]["hit"] == "True"

def test_without_notes_the_summary_says_the_grader_is_category_level():
    d = tmp(); cards = os.path.join(d, "cards"); _cal_card(cards, "case-a")
    prov = ReplayProvider(lambda m, s, u: GRADE_HIT if "ROLE: GRADER" in s else crit([obj()]))
    s = calibrate.calibrate(cards, ["single"], 1, 1.0, 50.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=_cal_csv(KL2[:1]), provider_factory=lambda: prov, grade=True,
                            grader_factory=lambda: prov)
    assert s["grader_basis"] == "category" and "grader_basis 'category'" in s["killer_in_top5"]
    assert "WHAT ACTUALLY KILLED IT" not in [c for c in prov.calls if "ROLE: GRADER" in c["system"]][0]["user"]

@pytest.mark.parametrize("rows,msg", [
    ([("case-zz", "n")], "not a case_id"), ([("case-b", "n")], "not killed"),
    ([("case-a", "n"), ("case-a", "m")], "appears twice"), ([("case-a", "line one\nline two")], "one non-empty line"),
    ([("case-a", "")], "one non-empty line"), ([("case-a", "x" * 401)], "one non-empty line"), ([], "no note for killed")])
def test_outcome_notes_are_checked(rows, msg):
    d = tmp(); cards = os.path.join(d, "cards"); _cal_card(cards, "case-a"); _cal_card(cards, "case-b")
    with pytest.raises(ValueError, match=msg):
        calibrate.calibrate(cards, ["single"], 1, 1.0, 50.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=_cal_csv(KL2), outcome_notes=_notes(rows))

# ---- 6. incremental rows and --resume
def test_resume_skips_finished_runs_and_carries_spend_forward():
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "o"); _cal_card(cards, "case-a")
    kl, calls = _cal_csv(KL2[:1]), {"n": 0}
    def respond(m, s, u):
        calls["n"] += 1
        if calls["n"] == 3:
            raise KeyboardInterrupt
        return crit([obj()])
    with pytest.raises(KeyboardInterrupt):
        calibrate.calibrate(cards, ["single"], 4, 1.0, 50.0, out, dry_run=True, base_rates_csv=kl,
                            provider_factory=lambda: ReplayProvider(respond))
    first = list(csv.DictReader(open(os.path.join(out, "summary.csv"))))
    assert len(first) == 2
    with pytest.raises(ValueError, match="already holds a calibration"):  # never silently mixed with a new run
        calibrate.calibrate(cards, ["single"], 4, 1.0, 50.0, out, dry_run=True, base_rates_csv=kl)
    with pytest.raises(ValueError, match="settings differ.*repeats"):
        calibrate.calibrate(cards, ["single"], 5, 1.0, 50.0, out, dry_run=True, base_rates_csv=kl, resume=True)
    fresh = []
    def factory():
        p = ReplayProvider(lambda m, s, u: crit([obj()])); fresh.append(p); return p
    s = calibrate.calibrate(cards, ["single"], 4, 1.0, 50.0, out, dry_run=True, base_rates_csv=kl,
                            provider_factory=factory, resume=True)
    rows = list(csv.DictReader(open(os.path.join(out, "summary.csv"))))
    assert len(fresh) == 2 and [r["repeat"] for r in rows] == ["1", "2", "3", "4"]  # only r3, r4 were run
    assert s["resumed"] and s["arms"]["single"]["runs_scored"] == 4
    assert s["total_cost_usd"] == pytest.approx(sum(float(r["cost_usd"]) for r in rows), abs=1e-5)
    assert rows[:2] == first

def test_resume_grades_a_run_whose_grading_was_interrupted():
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "o"); _cal_card(cards, "case-a")
    kl = _cal_csv(KL2[:1])
    def boom(m, s, u):
        raise KeyboardInterrupt
    run = ReplayProvider(lambda m, s, u: crit([obj()]))
    with pytest.raises(KeyboardInterrupt):  # the panel run finished and saved its report; the grader was interrupted
        calibrate.calibrate(cards, ["single"], 1, 1.0, 50.0, out, dry_run=True, base_rates_csv=kl,
                            provider_factory=lambda: run, grade=True, grader_factory=lambda: ReplayProvider(boom))
    assert os.path.exists(os.path.join(out, "case-a", "single-r1", "report.json"))
    assert len(list(csv.DictReader(open(os.path.join(out, "summary.csv"))))) == 0
    grader = ReplayProvider(lambda m, s, u: GRADE_HIT)
    s = calibrate.calibrate(cards, ["single"], 1, 1.0, 50.0, out, dry_run=True, base_rates_csv=kl,
                            provider_factory=lambda: ReplayProvider([]), grade=True, grader_factory=lambda: grader,
                            resume=True)
    assert len(grader.calls) == 1 and s["arms"]["single"]["killer_in_top5"] == 1.0
    rows = list(csv.DictReader(open(os.path.join(out, "summary.csv"))))
    assert len(rows) == 1 and rows[0]["killer_in_top5"] == "True" and rows[0]["runtime_min"] == ""

# ---- 8. retries
class _Err(Exception):
    def __init__(self, status, msg="boom", headers=None):
        super().__init__(msg)
        self.status_code = status
        self.response = types.SimpleNamespace(status_code=status, headers=headers or {})

def _raising(errors):
    """Client that raises errors[i] on attempt i, then succeeds."""
    calls = []
    def create(**kw):
        calls.append(kw)
        if len(calls) <= len(errors):
            raise errors[len(calls) - 1]
        return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text="{}")], stop_reason="end_turn",
                                     usage=types.SimpleNamespace(input_tokens=10, output_tokens=10))
    p = providers.AnthropicProvider.__new__(providers.AnthropicProvider)
    p.client, p.retries, p.backoff = types.SimpleNamespace(messages=types.SimpleNamespace(create=create)), 3, 2.0
    return p, calls

@pytest.fixture
def sleeps(monkeypatch):
    waits = []
    monkeypatch.setattr(providers.time, "sleep", waits.append)
    return waits

def test_retry_after_is_honoured_and_capped(sleeps):
    p, calls = _raising([_Err(429, headers={"retry-after": "7"}), _Err(529, headers={"retry-after": "300"})])
    r = p.complete("claude-haiku-5-5", "s", "u", 100)
    assert sleeps == [7.0, 60.0] and r["failed_attempts"] == 2 and len(calls) == 3

def test_backoff_is_2_4_seconds_without_retry_after(sleeps):
    p, _ = _raising([_Err(500), TimeoutError("slow")])
    assert p.complete("claude-haiku-5-5", "s", "u", 100)["failed_attempts"] == 2 and sleeps == [2.0, 4.0]
    p, _ = _raising([_Err(429, headers={"retry-after": "Wed, 21 Oct 2026 07:28:00 GMT"})])  # a date: backoff
    p.complete("claude-haiku-5-5", "s", "u", 100)
    assert sleeps[-1] == 2.0

@pytest.mark.parametrize("status,fatal", [(400, False), (401, True), (403, True), (404, True), (413, False)])
def test_non_retryable_errors_raise_at_once(sleeps, status, fatal):
    p, calls = _raising([_Err(status)] * 3)
    with pytest.raises(providers.ProviderError) as e:
        p.complete("claude-haiku-5-5", "s", "u", 100)
    assert len(calls) == 1 and sleeps == [] and e.value.failed_attempts == 1 and e.value.status == status
    assert isinstance(e.value, providers.FatalProviderError) is fatal

def test_overloaded_400_is_retried_and_failed_attempts_are_charged(sleeps):
    p, calls = _raising([_Err(400, "Overloaded"), _Err(529)])
    run = panel._Run(p, 1.0)
    assert run.call("critic", "claude-haiku-5-5", "sys", "usr", max_tokens=1000) == "{}" and len(calls) == 3
    worst = providers.worst_case_cost("claude-haiku-5-5", "sys", "usr", 1000)
    assert run.spent == pytest.approx(providers.cost("claude-haiku-5-5", 10, 10) + 2 * worst)

def test_fatal_error_aborts_the_whole_calibration_with_one_line(monkeypatch):
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "o")
    _cal_card(cards, "case-a"); _cal_card(cards, "case-b")
    class Bad(ReplayProvider):
        def complete(self, model, system, user, max_tokens, **kw):
            self.calls.append(1)
            raise providers.FatalProviderError("NotFoundError: model: claude-nope\nmore", 1, 404)
    bad = Bad([])
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: bad)
    with pytest.raises(SystemExit) as e:
        main(["calibrate", "--cards", cards, "--arms", "base,single", "--repeats", "2", "--out", out,
              "--base-rates", _cal_csv(KL2), "--no-grade"])
    msg = str(e.value)
    assert "\n" not in msg and "HTTP 404" in msg and "--resume" in msg
    assert len(bad.calls) == 1  # stopped at the first refused call, not once per run
    assert len(list(csv.DictReader(open(os.path.join(out, "summary.csv"))))) == 2  # base runs before it are kept
    assert json.load(open(os.path.join(out, "summary.json")))["aborted"].startswith("HTTP 404")
    with pytest.raises(SystemExit) as e:
        main(["panel", CARD, "--out", os.path.join(d, "p")])
    assert "HTTP 404" in str(e.value) and "\n" not in str(e.value)

# ---- 9. truncation
def test_truncated_reply_is_repaired_once_with_double_max_tokens():
    class Trunc(ReplayProvider):
        def complete(self, model, system, user, max_tokens):
            r = super().complete(model, system, user, max_tokens)
            self.calls[-1]["max_tokens"] = max_tokens
            if len(self.calls) == 1:
                r.update(text='{"p_kill": 0.5, "cau', stop_reason="max_tokens", truncated=True)
            return r
    prov = Trunc(lambda m, s, u: crit([obj()]))
    run = panel._Run(prov, 1.0)
    c, _ = run.critique("critic", "claude-haiku-5-5", "sys", "usr", "t")
    assert c and [x["max_tokens"] for x in prov.calls] == [4000, 8000] and run.log[0]["truncated"]
    assert "cut off" in prov.calls[1]["user"]
    # the doubled repair still passes the hard cap check: room for 4000 output tokens, not 8000
    prov = Trunc(lambda m, s, u: crit([obj()]))
    first = providers.worst_case_cost("claude-opus-5-5", "sys", "usr", 4000)
    run = panel._Run(prov, first * 1.9)
    c, errs = run.critique("critic", "claude-opus-5-5", "sys", "usr", "t")
    assert c is None and run.stopped and len(prov.calls) == 1 and run.spent <= run.budget

def test_untruncated_bad_reply_keeps_max_tokens():
    prov = ReplayProvider(["not json", crit([obj()])])
    seen = []
    orig = prov.complete
    prov.complete = lambda m, s, u, mt: seen.append(mt) or orig(m, s, u, mt)
    assert panel._Run(prov, 1.0).critique("critic", "claude-haiku-5-5", "sys", "usr", "t")[0]
    assert seen == [4000, 4000]

# ---- 10. stability
def test_stability_counts_only_cases_with_two_scored_repeats():
    d = tmp(); cards = os.path.join(d, "cards"); _cal_card(cards, "case-a"); _cal_card(cards, "case-b")
    n = {"runs": 0}
    def factory():
        n["runs"] += 1
        k = n["runs"]  # case-a: runs 1-2 scored (p 0.2, 0.6); case-b: run 3 scored, run 4 failed
        return ReplayProvider(lambda m, s, u: "not json" if k == 4 else crit([obj()], p={1: 0.2, 2: 0.6}.get(k, 0.5)))
    s = calibrate.calibrate(cards, ["single"], 2, 1.0, 50.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=_cal_csv(KL2), provider_factory=factory)
    a = s["arms"]["single"]
    assert a["n_cases_for_stability"] == 1 and a["mean_sd_across_repeats"] == pytest.approx(0.2)
    assert a["mean_range_across_repeats"] == pytest.approx(0.4)

# ---- id map vs cards, --estimate
def test_id_map_with_more_rows_than_cards_needs_allow_partial():
    d = tmp(); cards = os.path.join(d, "cards"); _cal_card(cards, "C01")
    mp = os.path.join(d, "map.csv")
    with open(mp, "w", newline="") as f:
        csv.writer(f).writerows([("card_id", "case_id"), ("C01", "case-a"), ("C02", "case-b")])
    args = (cards, ["base"], 1, 1.0, 1.0)
    with pytest.raises(ValueError, match="1 cards .* but 2 rows .*unused: C02.*--allow-partial"):
        calibrate.calibrate(*args, os.path.join(d, "o"), dry_run=True, base_rates_csv=_cal_csv(KL2), id_map=mp)
    s = calibrate.calibrate(*args, os.path.join(d, "o2"), dry_run=True, base_rates_csv=_cal_csv(KL2), id_map=mp,
                            allow_partial=True)
    assert s["id_map_unused"] == ["C02"]

def test_estimate_counts_calls_and_runs_nothing(capsys):
    d = tmp(); cards = os.path.join(d, "cards"); out = os.path.join(d, "o")
    _cal_card(cards, "case-a"); _cal_card(cards, "case-b")
    made = []
    e = calibrate.calibrate(cards, ["base", "single", "panel"], 2, 1.0, 50.0, out, base_rates_csv=_cal_csv(KL2),
                            provider_factory=lambda: made.append(1), estimate=True)
    # per repeat: single 1 call per card + 1 grader call for killed case-a; panel 9 calls per card + 1 grader
    assert made == [] and not os.path.exists(out)
    assert e["runs_planned"] == 12 and e["calls_planned"] == 2 * (1 + 1 + 1 + 9 + 9 + 1) == 44
    assert e["calls_max_with_repairs"] == 88 and e["rough_minutes"] == pytest.approx(44 * 20 / 60, abs=0.05)
    assert e["by_arm"]["base"]["calls"] == 0 and 0 < e["worst_case_usd"] <= e["worst_case_usd_uncapped"]
    assert e["by_arm"]["panel"]["worst_case_usd"] <= 4 * 1.0  # each run capped at the per-run budget
    tiny = calibrate.calibrate(cards, ["panel"], 2, 1.0, 0.01, out, base_rates_csv=_cal_csv(KL2), estimate=True)
    assert tiny["worst_case_usd"] == 0.01  # never above the total cap
    main(["calibrate", "--cards", cards, "--arms", "single", "--repeats", "1", "--out", out, "--estimate",
          "--base-rates", _cal_csv(KL2), "--no-grade"])
    printed = json.loads(capsys.readouterr().out)
    assert printed["calls_planned"] == 2 and not printed["grading"] and not os.path.exists(out)

# ---- workflow
def test_calibrate_workflow_timeout_summary_and_pin():
    yaml = pytest.importorskip("yaml")
    wf_dir = os.path.join(HERE, "..", ".github", "workflows")
    wf = yaml.safe_load(open(os.path.join(wf_dir, "calibrate.yml")))
    job = wf["jobs"]["calibrate"]
    assert job["timeout-minutes"] == 340
    summary = [s for s in job["steps"] if s.get("name") == "Job summary"]
    assert summary and summary[0]["if"] == "always()" and "GITHUB_STEP_SUMMARY" in summary[0]["run"]
    assert all(s["if"] == "always()" for s in job["steps"] if s.get("uses", "").startswith("actions/upload-artifact"))
    est = [s for s in job["steps"] if "--estimate" in s.get("run", "")]
    assert est and "ANTHROPIC" not in json.dumps(est)
    pins = lambda name: [s["run"] for s in yaml.safe_load(open(os.path.join(wf_dir, name)))["jobs"].popitem()[1]["steps"]
                         if "anthropic" in s.get("run", "") and "pip install" in s.get("run", "")]
    assert pins("calibrate.yml") == pins("swarm-run.yml") == ['pip install -e . "anthropic>=0.40,<1"']
