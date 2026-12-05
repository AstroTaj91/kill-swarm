"""v0.1.0: check (P3), track-record threshold, half arm, prompt caching and max_tokens, grader control,
issue form + workflow, protocol label. No network, no API key: ReplayProvider and injected fakes only."""
import csv, json, os, re, subprocess, sys, tempfile, types, pytest
from killswarm import calibrate, check, grader_control as gc, issue_card, ledger, panel, providers, score
from killswarm.cli import main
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

def live_like(monkeypatch, prov=None):
    """AnthropicProvider replaced by canned replies: a 'live' run with no key and no network."""
    prov = prov or providers.dry_run_provider()
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: prov)
    return prov

def write_card(d, cid, ctype="t1", **extra):
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, cid + ".json")
    json.dump(dict({"claim_id": cid, "claim_text": f"claim text {cid}", "claim_type": ctype}, **extra), open(p, "w"))
    return p

# ================================================================== 1. check

def _sections(md):
    return [ln for ln in md.splitlines() if ln.startswith("#") or ln.startswith("Forecast (unvalidated")]

def test_check_lean_report_order_and_single_opus_call():
    out = os.path.join(tmp(), "o")
    s = main(["check", CARD, "--dry-run", "--out", out])
    md = open(os.path.join(out, "report.md")).read()
    lines = md.splitlines()
    assert lines[0] == "Simulated critique, not expert opinion."
    order = _sections(md)
    assert order[0].startswith("# Kill Swarm check: toy-coin-14of20 (lean, claude-opus-5-5)")
    assert order[1] == "## Objections, most serious first" and order[-1] == "## Cost"
    i_obj, i_fc, i_cost = (md.index("## Objections"), md.index("Forecast (unvalidated"), md.index("## Cost"))
    assert i_obj < md.index("Test that would settle it:") < i_fc < i_cost
    assert "Cause: statistics" in md
    # v0.1.1 (audit 4): not registered, so the report must not say it was logged
    assert ("Forecast (unvalidated, not registered): p_kill = 0.80 — calibration 1 found these forecasts no "
            "better than 50/50") in md
    r = json.load(open(os.path.join(out, "report.json")))
    assert r["arm"] == "single" and r["models"] == {"critic": None, "judge": "claude-opus-5-5"}
    assert r["budget_usd"] == 0.50 and s["budget_usd"] == 0.50 and not s["registered"]  # lean cap 0.50 since v0.1.1
    calls = [json.loads(l) for l in open(os.path.join(out, "calls.jsonl"))]
    assert [c["model"] for c in calls] == ["claude-opus-5-5"] and "cache" not in calls[0]
    # report.json keeps the panel report's shape
    pr = os.path.join(tmp(), "p"); main(["panel", CARD, "--arm", "single", "--dry-run", "--out", pr])
    assert set(json.load(open(os.path.join(pr, "report.json")))) == set(r)

def test_check_deep_is_the_persona_panel_with_fixed_default_budget(monkeypatch):
    prov = live_like(monkeypatch)
    out = os.path.join(tmp(), "o")
    s = main(["check", CARD, "--deep", "--out", out])
    r = json.load(open(os.path.join(out, "report.json")))
    assert r["arm"] == "panel" and r["budget_usd"] == 0.50 and s["check"] == "deep"
    assert [c["model"] for c in prov.calls] == ["claude-haiku-5-5"] * 8 + ["claude-opus-5-5"]
    assert [c["max_tokens"] for c in prov.calls] == [1500] * 8 + [2500]
    assert [c["cache"] for c in prov.calls] == [True] * 8 + [False]
    md = open(os.path.join(out, "report.md")).read()
    assert "(deep, claude-haiku-5-5 critics, claude-opus-5-5 judge)" in md and "raised by 3 of 8 critics" in md

@pytest.mark.parametrize("deep,source", [(False, "check:lean:claude-opus-5-5"),
                                         (True, "check:deep:claude-haiku-5-5+claude-opus-5-5")])
def test_check_register_source(monkeypatch, deep, source):
    live_like(monkeypatch)
    d = tmp(); led = os.path.join(d, "f.jsonl")
    main(["--ledger", led, "check", CARD, "--register", "--out", os.path.join(d, "o")] + (["--deep"] if deep else []))
    e = ledger.read(led)
    assert len(e) == 1 and e[0]["source"] == source and e[0]["mode"] == "prospective" and ledger.verify(led)
    assert e[0]["p_kill"] == 0.8

def test_check_register_refusals(monkeypatch):
    d = tmp(); led = os.path.join(d, "f.jsonl")
    with pytest.raises(SystemExit, match="--dry-run cannot be combined"):
        main(["--ledger", led, "check", CARD, "--dry-run", "--register"])
    prov = live_like(monkeypatch)
    case = write_card(os.path.join(d, "c"), "m10-xray", "detection_method")  # a kill-log case id
    with pytest.raises(SystemExit, match="retrospective"):
        main(["--ledger", led, "check", case, "--register", "--out", os.path.join(d, "o")])
    assert prov.calls == []  # refused before any money is spent
    with pytest.raises(SystemExit, match="stopped by the budget"):
        main(["--ledger", led, "check", CARD, "--register", "--budget", "1e-6", "--out", os.path.join(d, "o2")])
    assert not os.path.exists(led)
    assert "BUDGET STOPPED" in open(os.path.join(d, "o2", "report.md")).read()
    for bad in ("0", "nan", "-1"):
        with pytest.raises(SystemExit, match="--budget"):
            main(["check", CARD, "--dry-run", "--budget", bad])

def test_check_needs_a_key_for_live_runs(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(SystemExit, match="check: "):
        main(["check", CARD, "--out", os.path.join(tmp(), "o")])

# ================================================================== 2. track record (P3)

def test_check_prompt_track_record_on_real_kill_log():
    out = os.path.join(tmp(), "o")
    main(["check", CARD, "--dry-run", "--out", out, "--base-rates", KILL_LOG])  # prospective: all 11 cases
    user = json.loads(open(os.path.join(out, "calls.jsonl")).readline())["user"]
    assert "No earlier claims of this type; of 11 earlier claims overall, 7 were killed." in user

def test_no_track_record_under_five_cases_in_check_and_calibrate():
    d = tmp()
    kl = os.path.join(d, "kl.csv")
    with open(kl, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "claim_type", "killed", "cause", "resolved"])
        w.writerows([("a", "t1", "yes", "prior_art", "2026-12-01"), ("b", "t1", "no", "", "2026-12-02"),
                     ("c", "t1", "yes", "statistics", "2026-12-03")])
    out = os.path.join(d, "o")
    main(["check", CARD, "--dry-run", "--out", out, "--base-rates", kl])
    assert "Track record" not in json.loads(open(os.path.join(out, "calls.jsonl")).readline())["user"]
    cards = os.path.join(d, "cards")
    for cid in "abc":
        write_card(cards, cid)
    calibrate.calibrate(cards, ["single", "panel"], 1, 1.0, 5.0, os.path.join(d, "cal"), dry_run=True, base_rates_csv=kl)
    for cid in "abc":
        for arm in ("single", "panel"):
            for line in open(os.path.join(d, "cal", cid, f"{arm}-r1", "calls.jsonl")):
                assert "Track record" not in json.loads(line)["user"]

def test_sentence_threshold_is_five():
    rows = lambda n, t="t": [{"claim_type": t, "killed": True}] * n
    assert panel.base_rate_sentence(score.pool_counts(rows(4), "t")) is None
    assert panel.base_rate_sentence(score.pool_counts(rows(5), "t")) == "Of 5 earlier claims of this type, 5 were killed."
    assert panel.base_rate_sentence(score.pool_counts(rows(4) + rows(1, "u"), "t")).startswith(
        "Fewer than 5 earlier claims of this type; of 5 earlier claims overall")

# ================================================================== 3. half arm

def test_half_arm_no_calls():
    r = panel.run_kill(load_card(CARD), None, arm="half")
    assert r["p_kill"] == 0.5 and r["calls"] == 0 and r["cost_usd"] == 0 and score.top_cause(r["cause_probs"]) is None
    out = os.path.join(tmp(), "o")
    assert main(["panel", CARD, "--arm", "half", "--out", out])["p_kill"] == 0.5  # no key needed

def test_calibrate_half_arm_and_skill_vs_half(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    d = tmp(); cards = os.path.join(d, "cards")
    rows = [("a", "t1", "yes", "prior_art", "2026-12-01"), ("b", "t1", "no", "", "2026-12-02")]
    kl = os.path.join(d, "kl.csv")
    with open(kl, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "claim_type", "killed", "cause", "resolved"]); w.writerows(rows)
    for cid, *_ in rows:
        write_card(cards, cid)
    s = calibrate.calibrate(cards, ["half", "base"], 1, 1.0, 1.0, os.path.join(d, "o0"), dry_run=False, base_rates_csv=kl)
    assert s["arms"]["half"]["brier"] == 0.25 and s["arms"]["half"]["skill_vs_half"] == 0  # live, no key: no calls
    s = calibrate.calibrate(cards, ["half", "base", "single"], 2, 1.0, 1.0, os.path.join(d, "o"), dry_run=True,
                            base_rates_csv=kl)
    h, single = s["arms"]["half"], s["arms"]["single"]
    assert h["brier"] == 0.25 and h["cost_usd"] == 0 and h["killer_in_top5"] is None and not h["incomplete"]
    assert single["brier"] == pytest.approx((0.2 ** 2 + 0.8 ** 2) / 2)  # canned 0.8 on a killed and a held case
    assert single["skill_vs_half"] == pytest.approx(1 - single["brier"] / 0.25) and single["brier_half"] == 0.25
    assert "skill_vs_base" in single
    rows_csv = list(csv.DictReader(open(os.path.join(d, "o", "summary.csv"))))
    assert {r["arm"] for r in rows_csv} == {"half", "base", "single"}
    est = calibrate.calibrate(cards, ["half"], 1, 1.0, 1.0, os.path.join(d, "e"), dry_run=True, base_rates_csv=kl,
                              estimate=True)
    assert est["calls_planned"] == 0

def test_cli_calibrate_default_arms_include_half():
    import argparse
    from killswarm import cli
    seen = {}
    real = calibrate.calibrate
    def fake(cards, arms, *a, **kw):
        seen["arms"] = arms
        return {"estimate": True}
    calibrate.calibrate = fake
    try:
        cli.main(["calibrate", "--cards", "x", "--estimate"])
    finally:
        calibrate.calibrate = real
    assert seen["arms"][0] == "half" and "base" in seen["arms"]

# ================================================================== 4. caching, prices, max_tokens

def test_cost_with_cache_multipliers():
    pin, pout = providers.PRICES["claude-opus-5-5"]
    assert providers.PRICES["cache_write_multiplier"] == 1.25 and providers.PRICES["cache_read_multiplier"] == 0.1
    assert providers.cost("claude-opus-5-5", 100, 10, 1000, 2000) == pytest.approx(
        (100 * pin + 1000 * pin * 1.25 + 2000 * pin * 0.1 + 10 * pout) / 1e6)
    assert providers.cost("unknown-model", 1, 1) == providers.cost("claude-fable-5-2", 1, 1)
    plain = providers.worst_case_cost("claude-opus-5-5", "s" * 300, "u" * 300, 100)
    cached = providers.worst_case_cost("claude-opus-5-5", "s" * 300, "u" * 300, 100, cache=True)
    tok = providers.estimate_tokens("s" * 300) + providers.estimate_tokens("u" * 300)  # v0.1.1: 2 chars per token
    assert cached == pytest.approx(plain + tok * pin * 0.25 / 1e6)  # never discounted; a write is the most it costs

def _fake_client(monkeypatch, usage):
    sent = []
    def create(**kw):
        sent.append(kw)
        return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text=crit())], stop_reason="end_turn",
                                     usage=types.SimpleNamespace(input_tokens=10, output_tokens=20, **usage))
    mod = types.ModuleType("anthropic")
    mod.Anthropic = lambda **kw: types.SimpleNamespace(messages=types.SimpleNamespace(create=create))
    monkeypatch.setitem(sys.modules, "anthropic", mod)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-not-real")
    return providers.AnthropicProvider(backoff=0), sent

def test_anthropic_request_marks_cache_breakpoints(monkeypatch):
    p, sent = _fake_client(monkeypatch, {"cache_creation_input_tokens": 300, "cache_read_input_tokens": 0})
    r = p.complete("claude-haiku-5-5", "SYS", ["USER", "TAIL"], 100, cache=True)
    kw = sent[-1]
    assert kw["system"] == [{"type": "text", "text": "SYS", "cache_control": {"type": "ephemeral"}}]
    assert kw["messages"][0]["content"] == [{"type": "text", "text": "USER", "cache_control": {"type": "ephemeral"}},
                                            {"type": "text", "text": "TAIL"}]
    assert r["cache_write_tokens"] == 300 and r["cache_read_tokens"] == 0
    p.complete("claude-haiku-5-5", "SYS", "USER", 100)  # no cache: plain strings, as before
    assert sent[-1]["system"] == "SYS" and sent[-1]["messages"][0]["content"] == "USER"

def test_run_accounts_cache_tokens(monkeypatch):
    p, _ = _fake_client(monkeypatch, {"cache_creation_input_tokens": 0, "cache_read_input_tokens": 500})
    run = panel._Run(p, 1.0)
    assert run.call("critic", "claude-haiku-5-5", "s", "u", max_tokens=100, cache=True)
    assert run.spent == pytest.approx(providers.cost("claude-haiku-5-5", 10, 20, 0, 500))
    assert run.cache_read == 500 and run.log[0]["cache_read_tokens"] == 500 and run.log[0]["cache"]

def test_samples_critics_share_one_cached_prefix_and_report_counts(monkeypatch):
    p, sent = _fake_client(monkeypatch, {"cache_creation_input_tokens": 0, "cache_read_input_tokens": 400})
    r = panel.run_kill(load_card(CARD), p, arm="samples")
    critics = [k for k in sent if k["model"] == "claude-haiku-5-5"]
    assert len(critics) == 8 and len({json.dumps(k["system"]) + json.dumps(k["messages"]) for k in critics}) == 1
    assert r["cache_read_tokens"] == 9 * 400  # the fake reports reads on every call, the judge's included
    assert "cache written 0 read 3600" in open_report(r)

def open_report(r):
    return panel.to_markdown(r)

def test_cached_repair_reuses_the_prefix():
    prov = ReplayProvider(["not json", crit()])
    run = panel._Run(prov, 1.0)
    seen = []
    orig = prov.complete
    prov.complete = lambda m, s, u, mt, **kw: seen.append((u, kw)) or orig(m, s, u, mt, **kw)
    assert run.critique("critic", "claude-haiku-5-5", "SYS", "USER", "t", max_tokens=1500, cache=True)[0]
    assert seen[0] == ("USER", {"cache": True})
    assert isinstance(seen[1][0], list) and seen[1][0][0] == "USER" and "failed validation" in seen[1][0][1]
    assert prov.calls[1]["user"].startswith("USER\n\nYour previous reply")  # logged joined

def test_truncated_critic_repair_doubles_1500():
    class Trunc(ReplayProvider):
        def complete(self, model, system, user, max_tokens, **kw):
            r = super().complete(model, system, user, max_tokens, **kw)
            if len(self.calls) == 1:
                r.update(text='{"p_kill": 0.5, "cau', stop_reason="max_tokens", truncated=True)
            return r
    prov = Trunc(lambda m, s, u: crit())
    r = panel.run_kill(load_card(CARD), prov, arm="panel", personas=panel.PERSONAS[:1])
    assert [c["max_tokens"] for c in prov.calls][:2] == [1500, 3000] and r["p_kill"] is not None

def test_max_tokens_defaults_overrides_and_errors():
    assert panel.MAX_TOKENS == {"critic": 1500, "judge": 2500, "single": 2500, "grader": 600}
    assert panel.parse_max_tokens("critic=1000, grader=300")["critic"] == 1000
    assert panel.parse_max_tokens("")["judge"] == 2500
    for bad in ("critic=0", "nope=5", "judge=abc", "single=99999"):
        with pytest.raises(ValueError):
            panel.parse_max_tokens(bad)
    prov = ReplayProvider(lambda m, s, u: crit())
    panel.run_kill(load_card(CARD), prov, arm="single", max_tokens={"single": 777})
    assert prov.calls[0]["max_tokens"] == 777
    with pytest.raises(SystemExit, match="--max-tokens"):
        main(["check", CARD, "--dry-run", "--max-tokens", "critic=x"])
    out = os.path.join(tmp(), "o")
    main(["check", CARD, "--dry-run", "--max-tokens", "single=900", "--out", out])
    assert json.loads(open(os.path.join(out, "calls.jsonl")).readline())["user"]  # ran

def test_grader_uses_600_tokens():
    prov = ReplayProvider([grade_json()])
    calibrate.grade_killer_in_top5({"objections": [obj()]}, "statistics", prov, budget=1.0)
    assert prov.calls[0]["max_tokens"] == 600

def test_estimate_uses_role_max_tokens():
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "case-a")
    kl = os.path.join(d, "kl.csv")
    with open(kl, "w", newline="") as f:
        csv.writer(f).writerows([["case_id", "claim_type", "killed", "cause", "resolved"],
                                 ["case-a", "t1", "yes", "prior_art", "2026-12-01"]])
    e = calibrate.calibrate(cards, ["single"], 1, 1.0, 1.0, os.path.join(d, "o"), base_rates_csv=kl, estimate=True,
                            grade=False)
    e2 = calibrate.calibrate(cards, ["single"], 1, 1.0, 1.0, os.path.join(d, "o"), base_rates_csv=kl, estimate=True,
                             grade=False, max_tokens={"single": 5000})
    assert e["max_tokens"]["single"] == 2500 and e2["cost_usd_if_every_reply_hits_max_tokens_no_repairs"] > \
        e["cost_usd_if_every_reply_hits_max_tokens_no_repairs"]

# ================================================================== 5. grader control

KL = [  # case_id, claim, claim_type, killed, cause, resolved
    ("k1", "claim one", "t1", "yes", "prior_art", "2026-12-01"),
    ("k2", "claim two", "t1", "yes", "statistics", "2026-12-02"),
    ("k3", "claim three", "t1", "yes", "our_error", "2026-12-03"),
    ("h1", "claim held", "t1", "no", "", "2026-12-04"),
]
NOTES = {"k1": "NOTE-ONE was already published.", "k2": "NOTE-TWO no effect beyond chance.",
         "k3": "NOTE-THREE a wrong input file."}

def _calibration(d, grader_hits=True):
    kl = os.path.join(d, "kl.csv")
    with open(kl, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "claim", "claim_type", "killed", "cause", "resolved"]); w.writerows(KL)
    notes = os.path.join(d, "notes.csv")
    with open(notes, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "note"]); w.writerows(NOTES.items())
    cards = os.path.join(d, "cards"); mp = os.path.join(d, "map.csv")
    with open(mp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["card_id", "case_id"])
        for i, r in enumerate(KL):
            write_card(cards, f"C{i + 1}"); w.writerow([f"C{i + 1}", r[0]])
    prov = ReplayProvider(lambda m, s, u: grade_json(grader_hits, 1 if grader_hits else None) if "ROLE: GRADER" in s
                          else crit())
    out = os.path.join(d, "calib")
    calibrate.calibrate(cards, ["base", "single"], 2, 1.0, 5.0, out, dry_run=False, base_rates_csv=kl, id_map=mp,
                        outcome_notes=notes, provider_factory=lambda: prov)
    return out, kl, notes, mp

def test_derangement_and_held_decoy_are_fixed_and_honest():
    cause = {"a": "x", "b": "x", "c": "y", "d": "z"}
    m, ok = gc.derangement(cause, cause)
    assert ok and all(k != v and cause[k] != cause[v] for k, v in m.items()) and sorted(m.values()) == sorted(cause)
    assert gc.derangement(cause, cause) == (m, ok)
    m2, ok2 = gc.derangement(["a", "b"], {"a": "x", "b": "x"})
    assert not ok2 and m2 == {"a": "b", "b": "a"}
    with pytest.raises(ValueError):
        gc.derangement(["a"], {"a": "x"})
    assert gc.held_decoy("C4", "single", 1, ["k1", "k2", "k3"]) == gc.held_decoy("C4", "single", 1, ["k3", "k1", "k2"])

def test_grader_control_regrades_against_wrong_outcomes():
    d = tmp(); out, kl, notes, mp = _calibration(d)
    def respond(m, s, u):
        return grade_json(True, 1) if "NOTE-TWO" in u else grade_json(False, None, "No match.")
    s = gc.grader_control(out, notes, id_map=mp, base_rates_csv=kl, budget=1.0,
                          provider_factory=lambda: ReplayProvider(respond))
    rows = list(csv.DictReader(open(os.path.join(out, "grader_control", "grader_control.csv"))))
    assert len(rows) == 8 and all(r["arm"] == "single" for r in rows)  # 4 cases x 2 repeats; base is skipped
    for r in rows:
        assert r["decoy_case"] != r["case_id"] and r["status"] == "graded"
    claim_of = {k[0]: k[1] for k in KL}
    calls = [json.loads(l) for l in open(os.path.join(out, "grader_control", "grader_control_calls.jsonl"))]
    assert len(calls) == 8
    for r in rows:  # the grader saw the run's own claim and the DECOY case's cause and note
        u = next(c["user"] for c in calls if c["tag"] == f"{r['card_id']}/single-r{r['repeat']}")
        assert f"CLAIM AS LOGGED: {claim_of[r['case_id']]}\n" in u and NOTES[r["decoy_case"]] in u
        assert f"REAL CAUSE OF DEATH: {r['decoy_cause']}:" in u
        assert all(NOTES[c] not in u for c in NOTES if c != r["decoy_case"])
    a = s["arms"]["single"]
    assert a["killer_in_top5"] == 1.0  # the calibration grader said hit on every killed run
    expected_fm = sum(r["decoy_case"] == "k2" for r in rows)
    per_case = {}
    for r in rows:
        per_case.setdefault(r["card_id"], []).append(1.0 if r["decoy_case"] == "k2" else 0.0)
    fm = sum(sum(v) / len(v) for v in per_case.values()) / len(per_case)
    assert a["false_match_rate"] == pytest.approx(fm) and a["false_matches"] == expected_fm
    # v0.1.1 (audit 4): corrected = hit - false-match over the SAME killed-case runs (held runs excluded)
    per_k = {}
    for r in rows:
        if r["run_outcome"] == "killed":
            per_k.setdefault(r["card_id"], []).append(1.0 if r["decoy_case"] == "k2" else 0.0)
    fmk = sum(sum(v) / len(v) for v in per_k.values()) / len(per_k)
    assert a["false_match_rate_killed_runs"] == pytest.approx(fmk)
    assert a["corrected_killer_in_top5"] == pytest.approx(1.0 - fmk) and a["corrected_note"] is None
    assert s["derangement_all_causes_differ"] and not s["budget_stopped"]
    with pytest.raises(ValueError, match="already holds"):
        gc.grader_control(out, notes, id_map=mp, base_rates_csv=kl, provider_factory=lambda: ReplayProvider(respond))

def test_grader_control_budget_cap_and_cli_dry_run(capsys):
    d = tmp(); out, kl, notes, mp = _calibration(d)
    s = gc.grader_control(out, notes, id_map=mp, base_rates_csv=kl, budget=0.02, out=os.path.join(d, "gc1"),
                          provider_factory=lambda: ReplayProvider(lambda m, s_, u: grade_json(False, None, "No.")))
    a = s["arms"]["single"]
    assert s["budget_stopped"] and s["cost_usd"] <= 0.02 and a["controls_not_graded"] > 0
    main(["grader-control", "--runs", out, "--id-map", mp, "--outcome-notes", notes, "--base-rates", kl,
          "--dry-run", "--out", os.path.join(d, "gc2")])
    printed = json.loads(capsys.readouterr().out)
    assert printed["arms"]["single"]["false_match_rate"] == 0.0  # canned grader: never a hit
    with pytest.raises(SystemExit, match="grader-control"):
        main(["grader-control", "--runs", os.path.join(d, "missing"), "--outcome-notes", notes, "--dry-run"])

def test_grader_control_skips_ungraded_killed_runs():
    d = tmp(); out, kl, notes, mp = _calibration(d)
    rj = os.path.join(out, "C1", "single-r1", "row.json")
    saved = json.load(open(rj)); saved["row"]["killer_in_top5"] = None; json.dump(saved, open(rj, "w"))
    s = gc.grader_control(out, notes, id_map=mp, base_rates_csv=kl, dry_run=True)
    assert any("C1/single-r1" in x for x in s["skipped"]) and s["arms"]["single"]["controls"] == 7

# ================================================================== 6. protocol label

def test_protocol_label_lists_every_amendment_heading():
    lab = calibrate.protocol_label()
    assert "P2-A1, P2-A2, P2-A3, P2-A4" in lab and "P3" not in lab.split("(")[0].replace("P2-A", "")
    p = os.path.join(tmp(), "PROTOCOL.md")
    open(p, "w").write(open(calibrate.PROTOCOL_MD).read() + "\n### Amendment P2-A5 (later)\ntext\n")
    assert calibrate.protocol_label(p).startswith("P2 with amendments P2-A1, P2-A2, P2-A3, P2-A4, P2-A5")
    assert "not found" in calibrate.protocol_label(os.path.join(tmp(), "none.md"))
    d = tmp(); cards = os.path.join(d, "cards"); write_card(cards, "a")
    kl = os.path.join(d, "kl.csv")
    with open(kl, "w", newline="") as f:
        csv.writer(f).writerows([["case_id", "claim_type", "killed", "cause", "resolved"], ["a", "t1", "no", "", "2026-12-01"]])
    s = calibrate.calibrate(cards, ["half"], 1, 1.0, 1.0, os.path.join(d, "o"), dry_run=True, base_rates_csv=kl)
    assert "P2-A4" in s["protocol"]

def test_protocol_p3_appended_not_edited():
    text = open(os.path.join(ROOT, "PROTOCOL.md")).read()
    assert text.index("### Amendment P2-A4") < text.index("## P3. Production use (5 Dec 2026)")
    p3 = text.split("## P3. Production use (5 Dec 2026)")[1]
    for must in ("check", "--deep", "objections first", "P1", "fewer than 5", "grader-control"):
        assert must.lower() in p3.lower()

# ================================================================== 7. issue form -> card

BODY = """### Claim

The 2035 window has one optimum
at 108.3 m/s.

### Claim type

numerical_result

### Passes if

A full-model rerun finds a single optimum.

### Method

_No response_

### Evidence (one per line)

- Survey grid found one minimum
* Full model agrees
1. Third item
### Not a form heading, kept as text

### Prior work (one per line)

_No response_

### Data sources (one per line)

JPL DE440

### Options

- [X] deep: panel of 8 critics and a judge (about $0.10) instead of one call (about $0.03)
- [ ] register forecast: log p_kill in the ledger for the prospective test (not a verdict)
"""

def test_card_from_issue():
    card, flags = issue_card.card_from_issue(BODY.replace("\n", "\r\n"), 42)
    assert card == {"claim_id": "issue-42", "claim_text": "The 2035 window has one optimum at 108.3 m/s.",
                    "claim_type": "numerical_result", "measurable": "A full-model rerun finds a single optimum.",
                    "evidence": ["Survey grid found one minimum", "Full model agrees", "Third item",
                                 "### Not a form heading, kept as text"],
                    "prior_work": [], "data_sources": ["JPL DE440"]}
    assert flags == {"deep": True, "register": False}
    _, flags = issue_card.card_from_issue(BODY.replace("- [ ] register", "- [x] register").replace("[X] deep", "[ ] deep"), 1)
    assert flags == {"deep": False, "register": True}

@pytest.mark.parametrize("edit,msg", [
    (lambda b: b.replace("numerical_result", "planet"), "claim type"),
    (lambda b: b.replace("The 2035 window has one optimum\nat 108.3 m/s.", "_No response_"), "missing: Claim"),
    (lambda b: b.replace("A full-model rerun finds a single optimum.", ""), "Passes if"),
    (lambda b: b.replace("JPL DE440", "\n".join(f"s{i}" for i in range(31))), "more than 30"),
    (lambda b: b + "\n### Claim\n\nagain\n", "twice"),
])
def test_card_from_issue_errors(edit, msg):
    with pytest.raises(ValueError, match=msg):
        issue_card.card_from_issue(edit(BODY), 3)

@pytest.mark.parametrize("n", [0, -1, None, "7", True])
def test_issue_number_must_be_positive_int(n):
    with pytest.raises(ValueError):
        issue_card.claim_id_for(n)

def test_parse_event_outputs(tmp_path):
    ev = tmp_path / "event.json"
    ev.write_text(json.dumps({"issue": {"number": 7, "body": BODY}}))
    gh = tmp_path / "out.txt"
    out = issue_card.parse_event(str(ev), str(tmp_path / "runs" / "card.json"), str(gh))
    assert out["ok"] == "true" and out["deep"] == "true" and out["claim_id"] == "issue-7"
    assert load_card(str(tmp_path / "runs" / "card.json")).claim_id == "issue-7"
    ev.write_text(json.dumps({"issue": {"number": 8, "body": "### Claim\n\nx\n\n### Claim type\n\nbad\nline=injected"}}))
    gh.write_text("")
    out = issue_card.parse_event(str(ev), str(tmp_path / "c2.json"), str(gh))
    lines = gh.read_text().splitlines()
    assert out["ok"] == "false" and len(lines) == 6 and all("=" in l for l in lines)  # one line per key: no injection
    assert not (tmp_path / "c2.json").exists()

def test_build_comment():
    md = "Simulated critique, not expert opinion.\n\n1. As @someone showed, see me@example.com\n"
    c = issue_card.build_comment("abc", md)
    assert c.startswith("<!-- kill-swarm body-sha256=abc -->") and "@​someone" in c and "me@example.com" in c
    c = issue_card.build_comment("abc", md, register=True, rc="0", commit_outcome="success", commit_sha="1234567")
    assert "commit `1234567`" in c  # v0.1.1: untrusted fields shown as code
    c = issue_card.build_comment("abc", md, register=True, rc="1", stderr="Traceback...\nnot registered: budget")
    assert "Not logged in the ledger: `not registered: budget`" in c
    c = issue_card.build_comment("abc", None, parse_error="claim type must be one of x")
    assert "could not read the claim form" in c and "kill-swarm" in c
    c = issue_card.build_comment("abc", "x" * 100000)
    assert len(c) <= 65536 and "Report cut" in c

def test_template_matches_parser():
    yaml = pytest.importorskip("yaml")
    t = yaml.safe_load(open(os.path.join(ROOT, ".github", "ISSUE_TEMPLATE", "claim.yml")))
    assert t["labels"] == ["kill-swarm"]
    fields = [b for b in t["body"] if b["type"] != "markdown"]
    assert [f["attributes"]["label"] for f in fields] == list(issue_card.FIELDS)
    drop = next(f for f in fields if f["type"] == "dropdown")
    assert drop["attributes"]["options"] == issue_card.CLAIM_TYPES
    kinds = {f["attributes"]["label"]: f["type"] for f in fields}
    assert kinds["Claim"] == "textarea" and kinds["Options"] == "checkboxes"
    req = {f["attributes"]["label"] for f in fields if f.get("validations", {}).get("required")}
    assert req == {"Claim", "Claim type", "Passes if"}
    opts = [o["label"] for o in next(f for f in fields if f["type"] == "checkboxes")["attributes"]["options"]]
    assert opts[0].startswith(issue_card.OPTION_DEEP) and opts[1].startswith(issue_card.OPTION_REGISTER)

# ================================================================== 8. check-issue workflow

def _wf(name):
    yaml = pytest.importorskip("yaml")
    text = open(os.path.join(ROOT, ".github", "workflows", name)).read()
    return text, yaml.safe_load(text)

def test_check_issue_workflow_security():
    text, wf = _wf("check-issue.yml")
    assert wf[True] == {"issues": {"types": ["opened", "labeled"]}}
    assert wf["permissions"] == {"issues": "write", "contents": "write"}
    assert wf["concurrency"]["group"] == _wf("swarm-run.yml")[1]["concurrency"]["group"]
    assert wf["concurrency"]["cancel-in-progress"] is False
    job = wf["jobs"]["check"]
    cond = " ".join(job["if"].split())
    assert cond.startswith("github.event.sender.login == github.repository_owner &&")
    assert "github.event.issue.user.login == github.repository_owner &&" in cond  # v0.1.1: owner-authored only
    assert "github.event.label.name == 'kill-swarm'" in cond and "'kill-swarm')" in cond
    steps = job["steps"]
    assert text.count("secrets.ANTHROPIC_API_KEY") == 1
    keyed = [s for s in steps if "ANTHROPIC_API_KEY" in json.dumps(s)]
    assert len(keyed) == 1 and "killswarm check" in keyed[0]["run"] and "ANTHROPIC" not in json.dumps(job.get("env", {}))
    run = keyed[0]["run"]
    assert "budget=0.50" in run and "budget=0.25" not in run and '--budget "$budget"' in run  # v0.1.1 caps
    for s in steps:  # untrusted text never reaches a shell; inputs: none
        assert "github.event.issue.body" not in json.dumps(s) and "github.event.issue.title" not in json.dumps(s)
        assert "github.event.comment" not in json.dumps(s)
    assert "workflow_dispatch" not in text and "inputs." not in text
    assert any(s.get("run") == 'pip install -e . "anthropic>=0.40,<1"' for s in steps)
    post = next(s for s in steps if s.get("name") == "Post the report")
    assert "gh issue comment" in post["run"] and "github.token" in json.dumps(post["env"])
    commit = next(s for s in steps if s.get("name") == "Commit the ledger line")
    assert "register == 'true'" in commit["if"] and "rc == '0'" in commit["if"]
    assert "git add ledger/forecasts.jsonl ledger/forecasts.jsonl.head" in commit["run"]

def test_check_issue_run_step_flags(tmp_path):
    """Run the workflow's own run-step script with a stub killswarm: the flags and budget it passes."""
    _, wf = _wf("check-issue.yml")
    script = next(s["run"] for s in wf["jobs"]["check"]["steps"] if s.get("id") == "run")
    stub = tmp_path / "bin"; stub.mkdir()
    (stub / "killswarm").write_text('#!/bin/sh\necho "$@" > args.txt\nexit 3\n'); (stub / "killswarm").chmod(0o755)
    (tmp_path / "runs" / "issue").mkdir(parents=True)
    for deep, reg, want in (("true", "false", "--deep --budget 0.50"), ("false", "true", "--register --budget 0.50")):
        gh = tmp_path / "gh.txt"; gh.write_text("")
        env = dict(os.environ, PATH=f"{stub}:{os.environ['PATH']}", DEEP=deep, REGISTER=reg, GITHUB_OUTPUT=str(gh))
        p = subprocess.run(["bash", "-e", "-c", script], cwd=tmp_path, env=env, capture_output=True, text=True)
        assert p.returncode == 0, p.stderr
        assert want in (tmp_path / "args.txt").read_text() and gh.read_text().strip() == "rc=3"

def test_issue_pipeline_end_to_end_dry(tmp_path):
    ev = tmp_path / "event.json"
    ev.write_text(json.dumps({"issue": {"number": 9, "body": BODY}}))
    issue_card.main(["parse", str(ev), "--card", str(tmp_path / "runs/issue/card.json")])
    out = tmp_path / "runs/issue/out"
    main(["check", str(tmp_path / "runs/issue/card.json"), "--deep", "--dry-run", "--out", str(out)])
    text = issue_card.main(["comment", "--out", str(tmp_path / "x" / "comment.md"), "--sha", "s1",
                            "--report", str(out / "report.md"), "--rc", "0"])
    assert "Simulated critique, not expert opinion." in text and "issue-9" in text
    assert "Forecast (unvalidated, not registered)" in text and "Logged forecast" not in text

# ================================================================== 9. version and README

def test_version_and_readme():
    from killswarm import __version__
    assert __version__ == "0.1.1" and 'version = "0.1.1"' in open(os.path.join(ROOT, "pyproject.toml")).read()
    readme = open(os.path.join(ROOT, "README.md")).read()
    assert "## Use it in 2 minutes" in readme and "killswarm check" in readme and "$0.03" in readme and "$0.10" in readme
