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
        def complete(self, model, system, user, max_tokens):
            r = super().complete(model, system, user, max_tokens); r["output_tokens"] = 3000; return r
    prov = P(lambda m, s, u: crit([obj()]))
    r = panel.run_kill(card(), prov, budget_usd=0.004)
    assert len(prov.calls) == 2 and r["budget_stopped"] and r["cost_usd"] <= 0.004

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
