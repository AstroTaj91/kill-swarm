"""Audit 5 (independent): defects in the P5 model shadow arm. Fakes only; no network, no spend."""
import json, os, re
import pytest
from killswarm import ledger, providers, shadow
from killswarm.cli import main
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CARD = os.path.join(ROOT, "cards", "example-toy.json")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
GOOD = json.dumps({"p_kill": 0.7, "cause_probs": EVEN,
                   "objections": [{"text": "Weak", "cause": "statistics", "severity": 4,
                                   "test": "Run an exact binomial test.", "citations": []}]})
# how .github/workflows/swarm-run.yml registers the lean call (31 of the 32 forecasts in the ledger)
PANEL_SINGLE = "panel:single:claude-haiku-5-5+claude-opus-5-5"


class Fake(ReplayProvider):
    def __init__(self, text=GOOD):
        super().__init__(lambda m, s, u: text)

    def complete(self, model, *a, **kw):
        return dict(super().complete(model, *a, **kw), model=model, stop_reason="end_turn")


def test_panel_single_makes_the_same_request_as_lean_check(tmp_path, monkeypatch):
    """Control (passes): `panel --arm single` IS the official lean call; only the source label differs."""
    calls = []
    for i, cmd in enumerate((["check", CARD], ["panel", CARD, "--arm", "single"])):
        prov = Fake()
        monkeypatch.setattr(providers, "AnthropicProvider", lambda: prov)
        main(["--ledger", str(tmp_path / f"{i}.jsonl"), *cmd, "--out", str(tmp_path / str(i))])
        calls.append(prov.calls)
    assert calls[0] == calls[1]


def test_card_registered_by_swarm_run_single_is_eligible(tmp_path, monkeypatch):
    """SPEC 5: a registered, unresolved official forecast with the same card_sha256 is enough."""
    led = str(tmp_path / "forecasts.jsonl")
    monkeypatch.setattr(providers, "AnthropicProvider", Fake)
    main(["--ledger", led, "panel", CARD, "--arm", "single", "--register", "--out", str(tmp_path / "o")])
    assert ledger.read(led)[0]["source"] == PANEL_SINGLE
    shadow.check_eligible(led, shadow.shadow_path(led), load_card(CARD))


def test_paired_score_counts_swarm_run_single_forecasts(tmp_path):
    led, sh = str(tmp_path / "f.jsonl"), str(tmp_path / "shadow_p5.jsonl")
    ledger.register(led, "c", "t", "x", 0.5, EVEN, source=PANEL_SINGLE, card={"claim_id": "c"})
    ledger.register(sh, "c", "t", "x", 0.9, EVEN, source=shadow.SOURCE, card={"claim_id": "c"})
    ledger.resolve(led, "c", True, "other")
    assert shadow.paired_score(led, sh, n_boot=10)["n"] == 1


def test_paired_score_counts_each_claim_once(tmp_path):
    """One claim must not add to n twice (n is the quotable gate); score.score takes one per claim."""
    led, sh = str(tmp_path / "f.jsonl"), str(tmp_path / "shadow_p5.jsonl")
    ledger.register(led, "c", "t", "x", 0.5, EVEN, source=shadow.OFFICIAL_SOURCE, card={"claim_id": "c"})
    for p in (0.9, 0.8):
        ledger.register(sh, "c", "t", "x", p, EVEN, source=shadow.SOURCE, card={"claim_id": "c"})
    ledger.resolve(led, "c", True, "other")
    assert shadow.paired_score(led, sh, n_boot=10)["n"] == 1


def test_p5_prompt_equals_the_official_prompt_when_the_kill_log_has_grown(tmp_path, monkeypatch):
    """SPEC 5 'same prompt': cases logged after the official forecast must not reach only the newer model."""
    led, log = str(tmp_path / "forecasts.jsonl"), tmp_path / "kill_log.csv"
    ctype = load_card(CARD).claim_type
    rows = ["case_id,claim_type,killed,cause,resolved"] + [f"k{i},{ctype},no,,2026-12-0{i + 1}" for i in range(6)]
    log.write_text("\n".join(rows) + "\n")
    off, p5 = Fake(), Fake()
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: off)
    main(["--ledger", led, "check", CARD, "--register", "--base-rates", str(log), "--out", str(tmp_path / "o")])
    log.write_text("\n".join(rows + [f"n{i},{ctype},yes,other,2099-01-0{i + 1}" for i in range(6)]) + "\n")
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: p5)
    try:
        main(["--ledger", led, "model-shadow", CARD, "--register", "--base-rates", str(log), "--out", str(tmp_path / "p")])
    except SystemExit:
        return  # refusing is also fair
    assert p5.calls[0]["user"] == off.calls[0]["user"]


def test_workflow_keeps_the_report_of_a_paid_but_refused_run():
    """--register exits 1 after a paid refusal/mismatch; without always() the report is lost with the runner."""
    y = open(os.path.join(ROOT, ".github", "workflows", "model-shadow.yml")).read()
    step = re.search(r"- uses: actions/upload-artifact@v4.*?(?=\n      - )", y, re.S).group(0)
    assert re.search(r"if:.*(always\(\)|!cancelled\(\)|failure\(\))", step)
