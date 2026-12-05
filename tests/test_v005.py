"""v0.0.5: fixes for the round-2 audit beyond tests/test_audit2.py, and features A to D.
No network, no API key, no ledger outside temp dirs: ReplayProvider / injected fakes only."""
import csv, json, os, subprocess, sys, tempfile, types, pytest
from killswarm import calibrate, ledger, panel, providers, score, verify
from killswarm.cli import main
from killswarm.personas import PERSONAS
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
KILL_LOG = os.path.join(ROOT, "data", "kill_log.csv")
CARD = os.path.join(ROOT, "cards", "example-toy.json")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
GOOD_TEST = "Run an exact binomial test on the 20 flips."

def tmp():
    return tempfile.mkdtemp()

def obj(cause="statistics", text="Weak evidence", **kw):
    return dict({"text": text, "cause": cause, "severity": 4, "test": GOOD_TEST, "citations": []}, **kw)

def crit(objs=None, p=0.7):
    return json.dumps({"p_kill": p, "cause_probs": EVEN, "objections": objs if objs is not None else [obj()]})

def grade_json(hit=True, idx=1, reason="Objection 1 names it."):
    return json.dumps({"hit": hit, "matched_index": idx, "reason": reason})

def write_csv(rows, path=None):
    path = path or os.path.join(tmp(), "kl.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "claim_type", "killed", "cause", "resolved"]); w.writerows(rows)
    return path

def write_card(d, cid, ctype, text=None):
    os.makedirs(d, exist_ok=True)
    json.dump({"claim_id": cid, "claim_text": text or f"claim text {cid}", "claim_type": ctype},
              open(os.path.join(d, cid + ".json"), "w"))

ROWS = [("case-a", "t1", "yes", "prior_art", "2026-12-01"), ("case-b", "t1", "yes", "statistics", "2026-12-02"),
        ("case-c", "t1", "no", "", "2026-12-03"), ("case-d", "t2", "yes", "statistics", "2026-12-04")]

# ------------------------------------------------------------------ 1. money: retries inside the hard cap

class _FakeAnthropicModule:
    def __init__(self):
        self.kwargs = None
    def Anthropic(self, **kw):
        self.kwargs = kw
        return types.SimpleNamespace(messages=None)

def test_client_built_without_sdk_retries(monkeypatch):
    fake = _FakeAnthropicModule()
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    p = providers.AnthropicProvider(retries=4)
    assert fake.kwargs["max_retries"] == 0 and p.max_attempts == 4  # our loop is the only retry loop

def test_reservation_uses_provider_max_attempts():
    class P(ReplayProvider):
        max_attempts = 3
    worst = providers.worst_case_cost("claude-opus-5-5", "sys", "usr", 4000)
    run = panel._Run(P(["{}"]), 2.5 * worst)  # one attempt fits, three do not
    assert run.call("critic", "claude-opus-5-5", "sys", "usr") is None and run.stopped and run.spent == 0
    run = panel._Run(P(["{}"]), 3 * worst)
    assert run.call("critic", "claude-opus-5-5", "sys", "usr") == "{}"

def test_total_cap_reserves_attempts_too():
    class P(ReplayProvider):
        max_attempts = 3
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "case-a", "t1")
    csvp = write_csv(ROWS)
    one = providers.worst_case_cost("claude-opus-5-5", "x" * 3000, "y" * 300, 4000)
    s = calibrate.calibrate(cards, ["single"], 1, 1.0, 1.5 * one, os.path.join(d, "o"), dry_run=False,
                            base_rates_csv=csvp, provider_factory=lambda: P(lambda m, s, u: crit()), grade=False)
    assert s["total_budget_stopped"] and s["total_cost_usd"] == 0

# ------------------------------------------------------------------ 2. ledger

def test_append_refused_when_head_missing():
    p = os.path.join(tmp(), "f.jsonl")
    ledger.register(p, "a", "x", "t", 0.5, {}, when="2026-01-01T00:00:00+00:00")
    os.remove(p + ".head")
    with pytest.raises(ValueError, match="fails verify"):
        ledger.register(p, "b", "y", "t", 0.5, {}, when="2026-01-02T00:00:00+00:00")
    assert len(ledger.read(p)) == 1

# ------------------------------------------------------------------ 3. ties

def test_top_cause_tie_is_none():
    assert score.top_cause(EVEN) is None and score.top_cause({}) is None and score.top_cause(None) is None
    assert score.top_cause({"statistics": 0.5, "prior_art": 0.5}) is None
    assert score.top_cause({"statistics": 0.6, "prior_art": 0.4}) == "statistics"

def test_ledger_score_tie_is_no_cause_hit():
    p = os.path.join(tmp(), "f.jsonl")
    ledger.register(p, "a", "x", "t", 0.9, {"statistics": 0.5, "other": 0.5}, when="2026-01-01T00:00:00+00:00")
    ledger.resolve(p, "a", True, "statistics", when="2026-01-02T00:00:00+00:00")
    assert score.score(p)["top_cause_hits"] == 0

# ------------------------------------------------------------------ 4. non-budget failures

def _fail_on(case_text, repeats_fail=None):
    """Replay provider factory: no JSON for cards whose text contains case_text."""
    n = {"k": 0}
    def fn(m, s, u):
        if "ROLE: GRADER" in s:
            return grade_json()
        if case_text in u:
            n["k"] += 1
            if repeats_fail is None or n["k"] <= 2 * repeats_fail:  # 2 calls per failed run (call + repair)
                return "no JSON here"
        return crit()
    return lambda: ReplayProvider(fn)

def test_failures_reported_and_skill_on_common_cases():
    csvp = write_csv(ROWS); d = tmp(); cards = os.path.join(d, "cards")
    for cid, ct, *_ in ROWS:
        write_card(cards, cid, ct)
    s = calibrate.calibrate(cards, ["base", "single"], 1, 1.0, 50, os.path.join(d, "o"), dry_run=False,
                            base_rates_csv=csvp, provider_factory=_fail_on("claim text case-b"), grade=False)
    a, b = s["arms"]["single"], s["arms"]["base"]
    assert a["runs_failed_other"] == 1 and a["runs_failed"] == 1 and a["failures"][0].startswith("case-b r1")
    assert a["n_cases"] == 3 and a["n_cases_planned"] == 4 and a["cases_missing"] == ["case-b"]
    assert a["incomplete"] and "case-b" in a["incomplete_reason"]
    assert a["n_cases_common_with_base"] == 3 and b["n_cases"] == 4
    rows = list(csv.DictReader(open(os.path.join(d, "o", "summary.csv"))))
    failed = [r for r in rows if r["failed"] == "True"]
    assert [r["case_id"] for r in failed] == ["case-b"] and "no JSON object found" in failed[0]["failure"]
    # skill on the 3 common cases only
    p = {r["case_id"]: float(r["p_kill"]) for r in rows if r["arm"] == "single" and r["p_kill"]}
    q = {r["case_id"]: float(r["p_kill"]) for r in rows if r["arm"] == "base"}
    y = {"case-a": 1, "case-c": 0, "case-d": 1}
    bs = sum((p[c] - y[c]) ** 2 for c in y) / 3; bb = sum((q[c] - y[c]) ** 2 for c in y) / 3
    assert a["skill_vs_base"] == pytest.approx(1 - bs / bb) and a["brier_base_same_cases"] == pytest.approx(bb)

def test_one_failed_repeat_of_three_is_reported_not_incomplete():
    csvp = write_csv(ROWS); d = tmp(); cards = os.path.join(d, "cards")
    for cid, ct, *_ in ROWS:
        write_card(cards, cid, ct)
    s = calibrate.calibrate(cards, ["single"], 3, 1.0, 50, os.path.join(d, "o"), dry_run=False,
                            base_rates_csv=csvp, provider_factory=_fail_on("claim text case-b", 1), grade=False)
    a = s["arms"]["single"]
    assert a["runs_failed_other"] == 1 and a["n_cases"] == 4 and not a["incomplete"]

def test_three_failed_runs_make_arm_incomplete():
    csvp = write_csv(ROWS); d = tmp(); cards = os.path.join(d, "cards")
    for cid, ct, *_ in ROWS:
        write_card(cards, cid, ct)
    s = calibrate.calibrate(cards, ["single"], 3, 1.0, 50, os.path.join(d, "o"), dry_run=False,
                            base_rates_csv=csvp, provider_factory=_fail_on("claim text case-b", 3), grade=False)
    a = s["arms"]["single"]
    assert a["runs_failed_other"] == 3 and a["incomplete"] and "more than 2" in a["incomplete_reason"]

# ------------------------------------------------------------------ 5. leave-one-out and killed parsing

def test_loo_pool_own_date_missing_or_absent():
    rows = [{"case_id": "a", "claim_type": "t", "killed": False, "resolved": None},
            {"case_id": "b", "claim_type": "t", "killed": True, "resolved": None}]
    assert score.loo_pool(rows, "a") == []            # own row, no usable date: nothing is provably earlier
    assert [r["case_id"] for r in score.loo_pool(rows, "new")] == ["a", "b"]  # prospective claim: all cases

@pytest.mark.parametrize("v,want", [("yes", True), ("YES", True), (" True ", True), ("no", False),
                                    ("False", False), ("NO", False)])
def test_load_seed_killed_case_insensitive(v, want):
    assert score.load_seed(write_csv([("a", "t", v, "", "2026-12-01")]))[0]["killed"] is want

@pytest.mark.parametrize("v", ["y", "1", "", "killed", "nope"])
def test_load_seed_killed_rejects_other_values(v):
    with pytest.raises(ValueError, match="killed must be"):
        score.load_seed(write_csv([("a", "t", v, "", "2026-12-01")]))

# ------------------------------------------------------------------ 6. retrospective ids never registered

def test_register_command_refuses_kill_log_case(monkeypatch):
    d = tmp(); led = os.path.join(d, "f.jsonl")
    monkeypatch.chdir(ROOT)  # the register command checks data/kill_log.csv
    with pytest.raises(SystemExit, match="retrospective"):
        main(["--ledger", led, "register", "m10-xray", "--text", "x", "--type", "detection_method", "--p-kill", "0.5"])
    assert not os.path.exists(led)

def test_panel_register_refused_before_any_call(monkeypatch):
    calls = []
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: calls.append(1) or ReplayProvider([]))
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "m10-xray", "detection_method")
    with pytest.raises(SystemExit, match="retrospective"):
        main(["--ledger", os.path.join(d, "f.jsonl"), "panel", os.path.join(cards, "m10-xray.json"), "--register",
              "--base-rates", KILL_LOG, "--out", os.path.join(d, "r")])
    assert calls == []

# ------------------------------------------------------------------ 7. prompt honesty

# P3 (v0.1.0): the sentence needs at least 5 earlier cases (type pool first, else overall); otherwise none.
@pytest.mark.parametrize("pool,want", [
    ([("t", True)] * 3 + [("t", False)] * 2 + [("u", True)], "Of 5 earlier claims of this type, 3 were killed."),
    ([("t", True), ("t", False)] + [("u", True)] * 3 + [("u", False)], "Fewer than 5 earlier claims of this type; of 6 earlier claims overall, 4 were killed."),
    ([("u", True), ("u", False), ("u", True), ("u", True), ("u", False)], "No earlier claims of this type; of 5 earlier claims overall, 3 were killed."),
    ([("t", True), ("t", False), ("u", True)], None),
    ([("t", True)] * 4, None),
    ([], None),
])
def test_base_rate_sentence_raw_counts(pool, want):
    rows = [{"claim_type": t, "killed": k} for t, k in pool]
    card = load_card(CARD); card.claim_type = "t"
    u = panel.user_prompt(card, score.pool_counts(rows, "t"))
    if want is None:  # fewer than 5 earlier cases of the type and overall: nothing at all is said
        assert "Track record" not in u and "earlier claim" not in u and u == panel.user_prompt(card)
    else:
        assert want in u and "%" not in u.split("CLAIM CARD")[1].split("}")[-1]

def test_real_prompt_for_first_novelty_claim():
    d = tmp(); out = os.path.join(d, "r"); cards = os.path.join(d, "cards")
    write_card(cards, "tool-bugs-new", "novelty_claim")  # resolved 2 Dec; earlier: sarin-window (novelty) + 4 others
    main(["--ledger", os.path.join(d, "f.jsonl"), "panel", os.path.join(cards, "tool-bugs-new.json"), "--arm",
          "single", "--dry-run", "--base-rates", KILL_LOG, "--out", out])
    user = json.loads(open(os.path.join(out, "calls.jsonl")).readline())["user"]
    # one earlier claim of the type is too few (P3); the 5 earlier claims overall are just enough
    assert "Fewer than 5 earlier claims of this type; of 5 earlier claims overall, 2 were killed." in user

def test_no_kill_log_no_sentence():
    d = tmp(); out = os.path.join(d, "r")
    main(["--ledger", os.path.join(d, "f.jsonl"), "panel", CARD, "--arm", "single", "--dry-run",
          "--base-rates", os.path.join(d, "missing.csv"), "--out", out])
    user = json.loads(open(os.path.join(out, "calls.jsonl")).readline())["user"]
    assert "earlier claim" not in user

# ------------------------------------------------------------------ 9. minutes per run

def test_runtime_minutes_per_run_and_per_arm():
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "case-a", "t1")
    s = calibrate.calibrate(cards, ["base", "single"], 2, 1.0, 1.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=write_csv(ROWS))
    rows = list(csv.DictReader(open(os.path.join(d, "o", "summary.csv"))))
    assert all(float(r["runtime_min"]) >= 0 for r in rows)
    for arm in ("base", "single"):
        assert s["arms"][arm]["mean_runtime_min"] >= 0 and "total_runtime_min" in s["arms"][arm]

# ------------------------------------------------------------------ 10. arXiv ids by date

@pytest.mark.parametrize("text,ids", [
    ("arXiv:0704.0001", ["arxiv:0704.0001"]), ("1412.1234", ["arxiv:1412.1234"]),
    ("arXiv:1501.00001v2", ["arxiv:1501.00001"]), ("2502.09858", ["arxiv:2502.09858"]),
    ("0703.1234", []), ("1501.1234", []), ("1412.12345", []), ("2401.1234 s", []), ("0704.12345", []),
])
def test_arxiv_ids_by_date(text, ids):
    assert verify.extract_ids([text]) == ids

# ------------------------------------------------------------------ A. neutral ids

def _neutral(d, map_rows=None, rows=ROWS):
    csvp = write_csv(rows); cards = os.path.join(d, "cards")
    neutral = [(f"C{i + 1:02d}", r[0], r[1]) for i, r in enumerate(rows)]
    for cid, _, ct in neutral:
        write_card(cards, cid, ct, text=f"neutral claim {cid}")
    mp = os.path.join(d, "id_map.csv")
    with open(mp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["card_id", "case_id"])
        w.writerows(map_rows if map_rows is not None else [(c, case) for c, case, _ in neutral])
    return csvp, cards, mp

def test_id_map_outcomes_and_leave_one_out_by_case():
    d = tmp(); csvp, cards, mp = _neutral(d)
    out = os.path.join(d, "o")
    s = main(["calibrate", "--cards", cards, "--id-map", mp, "--arms", "base,single", "--repeats", "1",
              "--dry-run", "--out", out, "--base-rates", csvp])
    rows = list(csv.DictReader(open(os.path.join(out, "summary.csv"))))
    base = {r["card_id"]: (r["case_id"], float(r["p_kill"])) for r in rows if r["arm"] == "base"}
    assert base["C03"] == ("case-c", pytest.approx(0.75))  # earlier than case-c: case-a, case-b killed (t1)
    assert base["C01"] == ("case-a", 0.5)
    assert s["arms"]["base"]["n_cases"] == 4 and os.path.exists(os.path.join(out, "C02", "single-r1", "report.json"))
    for cid in ("C01", "C02", "C03", "C04"):  # prompts see the card only, never the case id
        for line in open(os.path.join(out, cid, "single-r1", "calls.jsonl")):
            assert "case-" not in json.loads(line)["user"] and cid in json.loads(line)["user"]
    user = json.loads(open(os.path.join(out, "C03", "single-r1", "calls.jsonl")).readline())["user"]
    assert "Track record" not in user  # P3: 2 earlier cases (type and overall) are fewer than 5: no sentence

@pytest.mark.parametrize("map_rows,msg", [
    ([("C01", "case-a"), ("C02", "case-b"), ("C03", "case-c")], "C04 has no mapping"),
    ([("C01", "case-a"), ("C02", "case-b"), ("C03", "case-c"), ("C04", "case-zz")], "not a case_id"),
    ([("C01", "case-a"), ("C02", "case-a"), ("C03", "case-c"), ("C04", "case-d")], "mapped twice"),
    ([("C01", "case-a"), ("C01", "case-b"), ("C03", "case-c"), ("C04", "case-d")], "appears twice"),
    ([("C01", "case-a"), ("C02", "case-d"), ("C03", "case-c"), ("C04", "case-b")], "claim_type"),
])
def test_id_map_errors(map_rows, msg):
    d = tmp(); csvp, cards, mp = _neutral(d, map_rows)
    with pytest.raises(SystemExit, match=msg):
        main(["calibrate", "--cards", cards, "--id-map", mp, "--arms", "base", "--dry-run",
              "--out", os.path.join(d, "o"), "--base-rates", csvp])

# ------------------------------------------------------------------ B. killer-in-top-5 grader

def _report(n=6):
    return {"claim_id": "SECRET-ID", "arm": "SECRET-ARM",
            "objections": [obj("prior_art" if i == 2 else "statistics", text=f"objection number {i + 1}")
                           for i in range(n)]}

def test_cause_descriptions_cover_every_cause():
    assert set(ledger.CAUSE_DESCRIPTIONS) == set(ledger.CAUSES)
    assert all(v.strip() and "\n" not in v for v in ledger.CAUSE_DESCRIPTIONS.values())

def test_grader_sees_only_cause_and_top5():
    prov = ReplayProvider([grade_json(True, 3)])
    g = calibrate.grade_killer_in_top5(_report(), "prior_art", prov, budget=1.0)
    assert g == {"hit": True, "matched_index": 3, "reason": "Objection 1 names it."}
    c = prov.calls[0]
    seen = c["system"] + c["user"]
    assert c["model"] == "claude-opus-5-5" and "ROLE: GRADER" in c["system"]
    assert ledger.CAUSE_DESCRIPTIONS["prior_art"] in c["user"] and "REAL CAUSE OF DEATH: prior_art" in c["user"]
    assert "objection number 5" in c["user"] and "objection number 6" not in c["user"]
    assert "SECRET" not in seen and GOOD_TEST not in seen  # no arm, no claim id, no tests or card

@pytest.mark.parametrize("bad", [
    '{"hit": "yes", "matched_index": 1, "reason": "r"}', '{"hit": true, "matched_index": 9, "reason": "r"}',
    '{"hit": true, "matched_index": null, "reason": "r"}', '{"hit": false, "matched_index": 2, "reason": "r"}',
    '{"hit": false, "matched_index": null, "reason": ""}', '{"hit": false, "matched_index": null}', "no json"])
def test_grader_validation_one_repair(bad):
    prov = ReplayProvider([bad, grade_json(False, None)])
    assert calibrate.grade_killer_in_top5(_report(), "prior_art", prov, budget=1.0)["hit"] is False
    assert len(prov.calls) == 2 and "failed validation" in prov.calls[1]["user"]
    prov = ReplayProvider([bad, bad])
    assert calibrate.grade_killer_in_top5(_report(), "prior_art", prov, budget=1.0) is None and len(prov.calls) == 2

def test_grader_charged_to_the_given_budget():
    prov = ReplayProvider([grade_json()])
    run = panel._Run(prov, 1.0); run.spent = 0.4
    calibrate.grade_killer_in_top5(_report(), "statistics", prov, budget=run)
    assert run.spent > 0.4 and len(run.log) == 1
    prov = ReplayProvider([grade_json()])
    run = panel._Run(prov, 1.0); run.spent = 1.0 - 1e-6  # no room left: refused, nothing called
    assert calibrate.grade_killer_in_top5(_report(), "statistics", prov, budget=run) is None
    assert prov.calls == [] and run.stopped
    with pytest.raises(ValueError):
        calibrate.grade_killer_in_top5(_report(), "statistics", ReplayProvider([]), budget=run)  # other provider
    with pytest.raises(ValueError):
        calibrate.grade_killer_in_top5(_report(), "not_a_cause", prov, budget=1.0)

def test_calibrate_grades_killed_cases_with_replay_grader():
    csvp = write_csv(ROWS); d = tmp(); cards = os.path.join(d, "cards")
    for cid, ct, *_ in ROWS:
        write_card(cards, cid, ct)
    graders = []
    def gf():
        graders.append(ReplayProvider(lambda m, s, u: grade_json(True, 1) if "statistics" in u.split("\n")[0]
                                      else grade_json(False, None)))
        return graders[-1]
    out = os.path.join(d, "o")
    s = calibrate.calibrate(cards, ["base", "single", "panel_sonnet"], 2, 1.0, 50, out, dry_run=True,
                            base_rates_csv=csvp, grade=True, grader_factory=gf)
    g = list(csv.DictReader(open(os.path.join(out, "grades.csv"))))
    assert list(g[0]) == calibrate.GRADE_COLUMNS
    assert sorted({r["case_id"] for r in g}) == ["case-a", "case-b", "case-d"]  # killed cases only
    assert {r["arm"] for r in g} == {"single", "panel_sonnet"} and len(g) == 3 * 2 * 2  # never the base arm
    assert all(r["status"] == "graded" and r["taj_agrees"] == "" for r in g)
    hit = {r["case_id"]: r["hit"] for r in g}
    assert hit == {"case-a": "False", "case-b": "True", "case-d": "True"}
    assert all(r["matched_objection"] for r in g if r["hit"] == "True")
    for arm in ("single", "panel_sonnet"):
        assert s["arms"][arm]["killer_in_top5"] == pytest.approx(2 / 3) and s["arms"][arm]["killed_cases_graded"] == 3
    assert s["arms"]["base"]["killer_in_top5"] is None
    rows = list(csv.DictReader(open(os.path.join(out, "summary.csv"))))
    assert s["total_cost_usd"] == pytest.approx(sum(float(r["cost_usd"]) + float(r["grade_cost_usd"]) for r in rows), abs=1e-4)
    assert all(not any(c["model"] != "claude-opus-5-5" for c in gp.calls) for gp in graders)

def test_dry_run_grading_needs_replay_grader():
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "case-a", "t1")
    with pytest.raises(ValueError, match="replay grader"):
        calibrate.calibrate(cards, ["single"], 1, 1.0, 1.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=write_csv(ROWS), grade=True, grader_factory=lambda: object())
    s = calibrate.calibrate(cards, ["single"], 1, 1.0, 1.0, os.path.join(d, "o2"), dry_run=True,
                            base_rates_csv=write_csv(ROWS))  # default: dry run does not grade
    assert s["killer_in_top5"].startswith("not computed") and not os.path.exists(os.path.join(d, "o2", "grades.csv"))

def test_live_run_grades_by_default():
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "case-a", "t1")
    prov = ReplayProvider(lambda m, s, u: grade_json(True, 1) if "ROLE: GRADER" in s else crit())
    s = calibrate.calibrate(cards, ["single"], 1, 1.0, 1.0, os.path.join(d, "o"), dry_run=False,
                            base_rates_csv=write_csv(ROWS), provider_factory=lambda: prov)
    assert s["arms"]["single"]["killer_in_top5"] == 1.0 and "Taj checks every match" in s["killer_in_top5"]
    assert sum("ROLE: GRADER" in c["system"] for c in prov.calls) == 1

def test_grade_refused_when_run_used_its_budget():
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "case-a", "t1")
    class Long(ReplayProvider):  # the forecast call uses almost all of its output allowance
        def complete(self, model, system, user, max_tokens):
            r = super().complete(model, system, user, max_tokens)
            if "ROLE: GRADER" not in system:
                r["output_tokens"] = max_tokens - 10
            return r
    one = providers.worst_case_cost("claude-opus-5-5", panel.NEUTRAL_SYSTEM, "x" * 400, panel.MAX_TOKENS["single"])
    prov = Long(lambda m, s, u: grade_json() if "ROLE: GRADER" in s else crit())
    s = calibrate.calibrate(cards, ["single"], 1, 1.02 * one, 50, os.path.join(d, "o"), dry_run=False,
                            base_rates_csv=write_csv(ROWS), provider_factory=lambda: prov)
    g = list(csv.DictReader(open(os.path.join(d, "o", "grades.csv"))))
    a = s["arms"]["single"]
    assert g[0]["status"] == "not graded: stopped by the budget" and a["killed_runs_not_graded"] == 1
    assert a["killer_in_top5"] is None and not s["total_budget_stopped"]  # the per-run cap bound, not the total
    assert a["cost_usd"] + a["grade_cost_usd"] <= 1.02 * one and len(prov.calls) == 1

# ------------------------------------------------------------------ C. panel_sonnet

def test_panel_sonnet_arm():
    assert "panel_sonnet" in panel.ARMS
    prov = ReplayProvider(lambda m, s, u: crit())
    r = panel.run_kill(load_card(CARD), prov, arm="panel_sonnet", personas=PERSONAS[:3])
    assert [c["model"] for c in prov.calls] == ["claude-sonnet-5-5"] * 3 + ["claude-opus-5-5"]
    assert all("ROLE: CRITIC" in c["system"] for c in prov.calls[:3]) and "ROLE: JUDGE" in prov.calls[3]["system"]
    assert r["models"] == {"critic": "claude-sonnet-5-5", "judge": "claude-opus-5-5"} and r["arm"] == "panel_sonnet"
    p2 = ReplayProvider(lambda m, s, u: crit())
    panel.run_kill(load_card(CARD), p2, arm="panel", personas=PERSONAS[:3])
    assert [c["system"] for c in p2.calls] == [c["system"] for c in prov.calls]  # same personas and judge

def test_panel_sonnet_cli_dry_run():
    out = os.path.join(tmp(), "r")
    s = main(["panel", CARD, "--arm", "panel_sonnet", "--dry-run", "--out", out])
    assert s["arm"] == "panel_sonnet" and json.load(open(os.path.join(out, "report.json")))["models"]["critic"] == "claude-sonnet-5-5"

# ------------------------------------------------------------------ D/E. workflows

WF = os.path.join(ROOT, ".github", "workflows")

def _wf(name):
    yaml = pytest.importorskip("yaml")  # installed in CI (tests.yml)
    text = open(os.path.join(WF, name)).read()
    return text, yaml.safe_load(text)

def test_calibrate_workflow():
    text, wf = _wf("calibrate.yml")
    inputs = wf[True]["workflow_dispatch"]["inputs"]  # YAML 1.1 reads the key `on` as True
    assert {k: v["default"] for k, v in inputs.items()} == {
        "cards_dir": "cards/calib", "id_map": "cards/calib/id_map.csv", "outcome_notes": "cards/calib/outcome_notes.csv",
        "arms": "half,base,single,samples,panel,panel_sonnet", "repeats": "3", "budget": "1.0", "total_budget": "50"}
    assert wf["permissions"] == {"contents": "read"} and "group" in wf["concurrency"]
    steps = wf["jobs"]["calibrate"]["steps"]
    assert text.count("secrets.ANTHROPIC_API_KEY") == 1
    keyed = [s for s in steps if "ANTHROPIC_API_KEY" in json.dumps(s)]
    assert len(keyed) == 1 and "killswarm calibrate" in keyed[0]["run"] and "ANTHROPIC" not in json.dumps(wf["jobs"]["calibrate"]["env"])
    assert any(s.get("run") == 'pip install -e . "anthropic>=0.40,<1"' for s in steps)
    up = [s for s in steps if s.get("uses", "").startswith("actions/upload-artifact")]
    assert up and up[0]["with"]["path"] == "runs/calib"
    assert "git push" not in text and "git commit" not in text and "git add" not in text and "--register" not in text
    for key in ("cards_dir", "id_map", "outcome_notes", "arms", "repeats", "budget", "total_budget"):  # inputs only via env
        assert text.count("inputs." + key) == 1

def _check_inputs(**env):
    _, wf = _wf("calibrate.yml")
    script = next(s["run"] for s in wf["jobs"]["calibrate"]["steps"] if s.get("name") == "Check inputs")
    base = {"BUDGET": "1.0", "TOTAL_BUDGET": "50", "REPEATS": "3", "ARMS": "base,panel_sonnet"}
    base.update(env)
    return subprocess.run(["bash", "-e", "-c", script], env=dict(os.environ, **base), capture_output=True).returncode

@pytest.mark.parametrize("env,ok", [
    ({}, True), ({"BUDGET": "0"}, False), ({"BUDGET": "abc"}, False), ({"TOTAL_BUDGET": "1e9"}, False),
    ({"TOTAL_BUDGET": ".5"}, False), ({"BUDGET": "0.25"}, True), ({"REPEATS": "0"}, False),
    ({"REPEATS": "2.5"}, False), ({"REPEATS": ""}, False), ({"ARMS": "panel;rm -rf"}, False)])
def test_calibrate_workflow_validates_inputs(env, ok):
    assert (_check_inputs(**env) == 0) is ok

def test_swarm_run_workflow_smoke_inputs():
    text, wf = _wf("swarm-run.yml")
    inputs = wf[True]["workflow_dispatch"]["inputs"]
    assert inputs["card"]["default"] == "cards/example-toy.json" and inputs["arm"]["default"] == "panel"
    assert inputs["register"]["default"] is False and set(inputs["arm"]["options"]) <= set(panel.ARMS)
    assert "panel_sonnet" in inputs["arm"]["options"] and os.path.exists(os.path.join(ROOT, "cards", "example-toy.json"))

def test_console_script_exits_zero_on_success():
    # sys.exit(main()) used to exit 1 (it printed the returned dict), failing swarm-run.yml after a good run
    assert 'killswarm = "killswarm.cli:entry"' in open(os.path.join(ROOT, "pyproject.toml")).read()
    out = os.path.join(tmp(), "r")
    p = subprocess.run([sys.executable, "-c", "import sys; from killswarm.cli import entry; sys.exit(entry())",
                        "panel", CARD, "--dry-run", "--out", out], cwd=ROOT, capture_output=True, text=True)
    assert p.returncode == 0 and p.stderr == "" and json.loads(p.stdout)["arm"] == "panel"
