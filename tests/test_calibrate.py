"""Base arm (P2) and the calibration runner. Dry-run / ReplayProvider only; no network."""
import csv, json, os, tempfile, pytest
from killswarm import ledger, panel, providers, calibrate
from killswarm.cli import main
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card

def tmp():
    return tempfile.mkdtemp()

ROWS = [  # case_id, claim_type, killed, cause, resolved
    ("a", "t1", "yes", "prior_art", "2026-12-01"),
    ("b", "t1", "yes", "prior_art", "2026-12-02"),
    ("c", "t1", "no", "", "2026-12-03"),
    ("d", "t2", "yes", "statistics", "2026-12-04"),
]

def setup(rows=ROWS):
    d = tmp()
    csvp = os.path.join(d, "kl.csv")
    with open(csvp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "claim_type", "killed", "cause", "resolved"]); w.writerows(rows)
    cards = os.path.join(d, "cards"); os.makedirs(cards)
    for cid, ct, *_ in rows:
        json.dump({"claim_id": cid, "claim_text": f"claim {cid}", "claim_type": ct}, open(os.path.join(cards, cid + ".json"), "w"))
    return d, csvp, cards

def test_base_arm_leave_one_out_and_causes():
    d, csvp, cards = setup()
    out = os.path.join(d, "r")
    s = main(["panel", os.path.join(cards, "c.json"), "--arm", "base", "--dry-run", "--out", out, "--base-rates", csvp])
    r = json.load(open(os.path.join(out, "report.json")))
    # earlier than c (12-03): a, b both killed t1 -> (2+1)/(2+2)
    assert r["p_kill"] == pytest.approx(0.75) and r["cost_usd"] == 0 and r["calls"] == 0 and r["objections"] == []
    assert not r["budget_stopped"] and s["cost_usd"] == 0
    assert r["cause_probs"]["prior_art"] == pytest.approx(3 / 10)      # (2+1)/(2+8)
    assert r["cause_probs"]["statistics"] == pytest.approx(1 / 10)
    assert sum(r["cause_probs"].values()) == pytest.approx(1)

def test_base_arm_uses_only_earlier_cases_and_uniform_when_none():
    d, csvp, cards = setup()
    out = os.path.join(d, "r")
    main(["panel", os.path.join(cards, "a.json"), "--arm", "base", "--out", out, "--base-rates", csvp])  # no key needed
    r = json.load(open(os.path.join(out, "report.json")))
    assert r["p_kill"] == 0.5 and set(r["cause_probs"].values()) == {1 / len(ledger.CAUSES)}

def test_base_arm_needs_no_provider():
    card = load_card(os.path.join(setup()[2], "a.json"))
    r = panel.run_kill(card, None, arm="base")
    assert r["p_kill"] == 0.5 and r["complete"]

def test_calibrate_dry_run_files_and_scores():
    d, csvp, cards = setup()
    out = os.path.join(d, "calib"); led = os.path.join(d, "f.jsonl")
    s = main(["--ledger", led, "calibrate", "--cards", cards, "--arms", "base,single,panel", "--repeats", "2",
              "--out", out, "--dry-run", "--base-rates", csvp])
    assert not os.path.exists(led)  # never registers
    assert os.path.exists(os.path.join(out, "a", "panel-r2", "report.json"))
    rows = list(csv.DictReader(open(os.path.join(out, "summary.csv"))))
    assert len(rows) == 4 * 3 * 2 and list(rows[0]) == calibrate.COLUMNS
    js = json.load(open(os.path.join(out, "summary.json")))
    assert js["dry_run"] and js["killer_in_top5"].startswith("not computed")
    assert set(js["arms"]) == {"base", "single", "panel"} and js["arms"]["base"]["cost_usd"] == 0
    p = js["arms"]["panel"]
    # canned critic says p_kill 0.8, cause statistics: held case c is a false kill; killed d is a cause hit
    assert p["false_kills_cases_mean_p_above_0.5"] == 1 and p["held_cases_scored"] == 1
    assert p["cause_hit_rate_killed"] == pytest.approx(1 / 3)  # statistics matches only d
    assert p["mean_sd_across_repeats"] == 0 and not p["incomplete"]
    assert p["brier"] == pytest.approx((3 * 0.04 + 0.64) / 4)
    assert js["total_cost_usd"] == pytest.approx(sum(float(r["cost_usd"]) for r in rows), abs=1e-4)

def test_calibrate_total_budget_stops_everything():
    d, csvp, cards = setup()
    out = os.path.join(d, "calib")
    s = calibrate.calibrate(cards, ["single", "base"], 3, 1.0, 0.0035, out, dry_run=True, base_rates_csv=csvp)
    assert s["total_budget_stopped"] and s["runs_not_run"] > 0
    assert s["total_cost_usd"] <= 0.0035
    assert s["arms"]["single"]["incomplete"] and s["arms"]["single"]["runs_not_run"] > 0
    rows = list(csv.DictReader(open(os.path.join(out, "summary.csv"))))
    assert any(r["budget_stopped"] == "True" for r in rows)
    stopped = [r for r in rows if r["budget_stopped"] == "True"]
    assert all(r["p_kill"] == "" or r["complete"] == "False" for r in stopped)

def test_calibrate_stopped_runs_excluded_and_arm_marked_incomplete():
    d, csvp, cards = setup()
    s = calibrate.calibrate(cards, ["single"], 1, 1e-9, 50, os.path.join(d, "o"), dry_run=True, base_rates_csv=csvp)
    a = s["arms"]["single"]
    assert a["runs_stopped_by_budget"] == 4 and a["runs_scored"] == 0 and a["brier"] is None and a["incomplete"]

def test_calibrate_rejects_bad_args_and_unknown_cards():
    d, csvp, cards = setup()
    for kw in ({"budget": 0}, {"total_budget": float("nan")}, {"repeats": 0}, {"arms": ["nope"]}):
        args = dict(cards_dir=cards, arms=["base"], repeats=1, budget=1.0, total_budget=1.0, out=os.path.join(d, "o"),
                    dry_run=True, base_rates_csv=csvp); args.update(kw)
        with pytest.raises(ValueError):
            calibrate.calibrate(**args)
    json.dump({"claim_id": "zz", "claim_text": "t", "claim_type": "t1"}, open(os.path.join(cards, "zz.json"), "w"))
    s = calibrate.calibrate(cards, ["base"], 1, 1.0, 1.0, os.path.join(d, "o2"), dry_run=True, base_rates_csv=csvp)
    assert s["cards_without_outcome"] == ["zz"]

def test_killer_in_top5_no_objections_is_a_miss_without_a_call():
    # was a TODO up to v0.0.4; built in v0.0.5 (see tests/test_v005.py for the grader itself)
    prov = ReplayProvider([])
    g = calibrate.grade_killer_in_top5({"objections": []}, "prior_art", prov, budget=1.0)
    assert g == {"hit": False, "matched_index": None, "reason": "no ranked objections"} and prov.calls == []
