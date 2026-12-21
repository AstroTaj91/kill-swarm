"""Model-upgrade readiness: refusals, served model, effort, and the P5 shadow arm. No network, no spend."""
import json, os, sys, types, pytest
from killswarm import check, ledger, panel, providers, shadow
from killswarm.cli import main
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CARD = os.path.join(ROOT, "cards", "example-toy.json")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
GOOD = json.dumps({"p_kill": 0.7, "cause_probs": EVEN,
                   "objections": [{"text": "Weak evidence", "cause": "statistics", "severity": 4,
                                   "test": "Run an exact binomial test on the 20 flips.", "citations": []}]})


class Fake(ReplayProvider):
    """ReplayProvider with a served model and a stop reason."""
    def __init__(self, text=GOOD, served=None, stop=None, category=None):
        super().__init__(lambda m, s, u: text)
        self.served, self.stop, self.category = served, stop, category

    def complete(self, model, system, user, max_tokens, **kw):
        r = super().complete(model, system, user, max_tokens, **kw)
        r.update(model=self.served or model, stop_reason=self.stop or "end_turn", refusal_category=self.category,
                 truncated=self.stop == "max_tokens")
        return r


def use(monkeypatch, prov):
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: prov)
    return prov


def official(tmp_path, monkeypatch):
    led = str(tmp_path / "forecasts.jsonl")
    use(monkeypatch, Fake())
    main(["--ledger", led, "check", CARD, "--register", "--out", str(tmp_path / "official")])
    return led, str(tmp_path / "shadow_p5.jsonl")


def run_p5(tmp_path, led, *extra):
    return main(["--ledger", led, "model-shadow", CARD, "--out", str(tmp_path / "p5"), *extra])


def test_new_prices():
    assert providers.PRICES["claude-opus-5-6"] == (4.0, 20.0)
    assert providers.PRICES["claude-sonnet-5-6"] == (2.0, 10.0)


@pytest.mark.parametrize("category", ["cyber", None])
def test_refusal_is_not_repaired_still_costs_and_blocks_register(tmp_path, monkeypatch, category):
    prov = use(monkeypatch, Fake(text="I cannot help", stop="refusal", category=category))
    led = str(tmp_path / "f.jsonl")
    with pytest.raises(SystemExit, match="refused"):
        main(["--ledger", led, "check", CARD, "--register", "--out", str(tmp_path / "o")])
    r = json.load(open(tmp_path / "o" / "report.json"))
    assert len(prov.calls) == 1 and r["cost_usd"] > 0 and r["p_kill"] is None
    assert r["refusals"][0]["category"] == (category or "not given")
    assert "The model refused the single call" in open(tmp_path / "o" / "report.md").read()
    assert ledger.read(led) == []


def test_refusal_with_valid_json_is_still_not_read(tmp_path):
    r = panel.run_kill(load_card(CARD), Fake(stop="refusal"), arm="single")
    assert r["p_kill"] is None and r["calls"] == 1


def test_served_model_recorded_date_suffix_ignored_mismatch_refused(tmp_path, monkeypatch):
    led = str(tmp_path / "f.jsonl")
    use(monkeypatch, Fake(served="claude-sonnet-5-6"))
    with pytest.raises(SystemExit, match="different model"):
        main(["--ledger", led, "check", CARD, "--register", "--out", str(tmp_path / "o")])
    r = json.load(open(tmp_path / "o" / "report.json"))
    assert r["model_calls"][0] == {"role": "single", "tag": "single", "requested": "claude-opus-5-5",
                                   "served": "claude-sonnet-5-6"}
    assert "served by claude-sonnet-5-6" in open(tmp_path / "o" / "report.md").read() and ledger.read(led) == []
    use(monkeypatch, Fake(served="claude-opus-5-5-20261101"))
    assert main(["--ledger", led, "check", CARD, "--register", "--out", str(tmp_path / "o2")])["registered"]


def fake_sdk(monkeypatch, sent, **reply):
    def create(**kw):
        sent.append(kw)
        return types.SimpleNamespace(content=[], usage=types.SimpleNamespace(input_tokens=1, output_tokens=1), **reply)
    client = types.SimpleNamespace(messages=types.SimpleNamespace(create=create))
    monkeypatch.setitem(sys.modules, "anthropic", types.SimpleNamespace(Anthropic=lambda **kw: client))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    return providers.AnthropicProvider()


def test_request_unchanged_without_effort_and_refusal_fields(monkeypatch):
    sent = []
    p = fake_sdk(monkeypatch, sent, stop_reason="refusal", model="claude-opus-5-6",
                 stop_details=types.SimpleNamespace(category="bio"))
    r = p.complete("claude-opus-5-6", "s", "u", 10)
    assert set(sent[0]) == {"model", "max_tokens", "system", "messages"}
    assert r["refusal_category"] == "bio" and r["model"] == "claude-opus-5-6"
    p.complete("claude-opus-5-6", "s", "u", 10, effort="medium")
    assert sent[1]["extra_body"] == {"output_config": {"effort": "medium"}}


def test_official_arms_never_send_effort():
    for deep in (False, True):
        prov = providers.dry_run_provider()
        check.run_check(load_card(CARD), prov, deep=deep)
        assert prov.calls and all("effort" not in c for c in prov.calls)


def test_p5_registers_once_and_never_touches_other_ledgers(tmp_path, monkeypatch):
    led, sh = official(tmp_path, monkeypatch)
    before = open(led, "rb").read(), open(led + ".head", "rb").read()
    off_call = use(monkeypatch, Fake())
    check.run_check(load_card(CARD), off_call)
    prov = use(monkeypatch, Fake())
    assert run_p5(tmp_path, led, "--register")["registered"]
    c = prov.calls[0]
    assert len(prov.calls) == 1 and (c["model"], c["effort"], c["max_tokens"]) == ("claude-opus-5-6", "medium", 6000)
    assert c["system"] == off_call.calls[0]["system"] and c["system"] == panel.NEUTRAL_SYSTEM
    e = ledger.read(sh)
    assert len(e) == 1 and e[0]["source"] == shadow.SOURCE and ledger.verify(sh)
    assert (open(led, "rb").read(), open(led + ".head", "rb").read()) == before
    assert not (tmp_path / "shadow.jsonl").exists()
    with pytest.raises(SystemExit, match="already has a P5 entry"):
        run_p5(tmp_path, led, "--register")
    assert len(prov.calls) == 1


@pytest.mark.parametrize("case", ["none", "other_card", "resolved"])
def test_p5_refuses_before_any_call(tmp_path, monkeypatch, case):
    led = str(tmp_path / "forecasts.jsonl")
    card = load_card(CARD)
    if case != "none":
        d = card.to_dict()
        if case == "other_card":
            d = dict(d, claim_text="changed")
        ledger.register(led, card.claim_id, d["claim_text"], card.claim_type, 0.5, EVEN,
                        source=shadow.OFFICIAL_SOURCE, card=d)
        if case == "resolved":
            ledger.resolve(led, card.claim_id, False)
    prov = use(monkeypatch, Fake())
    with pytest.raises(SystemExit, match="not registered"):
        run_p5(tmp_path, led, "--register")
    assert prov.calls == [] and not (tmp_path / "shadow_p5.jsonl").exists()


@pytest.mark.parametrize("kw", [{"stop": "refusal"}, {"stop": "max_tokens"}, {"served": "claude-opus-5-5"},
                                {"text": "not json"}])
def test_p5_bad_runs_are_not_registered(tmp_path, monkeypatch, kw):
    led, sh = official(tmp_path, monkeypatch)
    use(monkeypatch, Fake(**kw))
    with pytest.raises(SystemExit, match="not registered"):
        run_p5(tmp_path, led, "--register")
    assert ledger.read(sh) == []


def test_p5_dry_run_needs_no_key(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    s = run_p5(tmp_path, str(tmp_path / "f.jsonl"), "--dry-run")
    assert not s["registered"] and s["p_kill_shadow_unvalidated"] == 0.8
    assert os.listdir(tmp_path) == ["p5"]
    with pytest.raises(SystemExit, match="dry-run"):
        run_p5(tmp_path, str(tmp_path / "f.jsonl"), "--dry-run", "--register")


@pytest.mark.parametrize("n", [3, 20])
def test_paired_score(tmp_path, n):
    led, sh = str(tmp_path / "f.jsonl"), str(tmp_path / "shadow_p5.jsonl")
    for i in range(n):
        d = {"claim_id": f"c{i}"}
        ledger.register(led, f"c{i}", "t", "x", 0.5, EVEN, source=shadow.OFFICIAL_SOURCE, card=d)
        ledger.register(sh, f"c{i}", "t", "x", 0.9, EVEN, source=shadow.SOURCE, card=d)
        ledger.resolve(led, f"c{i}", True, "other")
    s = shadow.paired_score(led, sh, n_boot=200)
    assert s["n"] == n and s["quotable"] == (n >= 20)
    assert s["note"] == ("" if n >= 20 else "not quotable: n<20")
    assert s["brier_difference"] == pytest.approx(0.01 - 0.25)
    assert s["difference_ci95"] == pytest.approx([-0.24, -0.24])
    assert main(["--ledger", led, "model-shadow-score"])["n"] == n
