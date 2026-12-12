"""Void resolutions: a card's own VOID rule applied. Recorded, blocks new forecasts, never scored."""
import json, subprocess, sys
import pytest
from killswarm import ledger, score

T = lambda d: f"2026-03-0{d}T00:00:00+00:00"

def _two_claims(p):
    ledger.register(p, "a", "claim a", "detection_method", 0.7, {}, when=T(1))
    ledger.register(p, "b", "claim b", "detection_method", 0.2, {}, when=T(1))

def test_void_recorded_and_chain_intact(tmp_path):
    p = str(tmp_path / "l.jsonl"); _two_claims(p)
    e = ledger.resolve(p, "a", False, evidence="usability rule failed", when=T(2), void=True)
    assert e["void"] is True and e["killed"] is False and e["cause"] is None
    assert ledger.verify(p)

def test_void_not_scored(tmp_path):
    p = str(tmp_path / "l.jsonl"); _two_claims(p)
    ledger.resolve(p, "a", False, evidence="usability rule failed", when=T(2), void=True)
    ledger.resolve(p, "b", False, when=T(3))
    out = score.score(p)
    assert out["n"] == 1 and out["voided"] == 1 and out["kills"] == 0

def test_only_void_gives_n0(tmp_path):
    p = str(tmp_path / "l.jsonl"); _two_claims(p)
    ledger.resolve(p, "a", False, evidence="x", when=T(2), void=True)
    assert score.score(p) == {"n": 0, "voided": 1, "baseline": score.score(p)["baseline"]}

def test_void_blocks_later_forecast_and_second_resolution(tmp_path):
    p = str(tmp_path / "l.jsonl"); _two_claims(p)
    ledger.resolve(p, "a", False, evidence="x", when=T(2), void=True)
    with pytest.raises(ValueError):
        ledger.register(p, "a", "claim a", "detection_method", 0.5, {}, when=T(3))
    with pytest.raises(ValueError):
        ledger.resolve(p, "a", True, "statistics", when=T(3))

@pytest.mark.parametrize("kw", [dict(killed=True, cause="statistics", evidence="x"),
                                dict(killed=False, cause="other", evidence="x"),
                                dict(killed=False, cause=None, evidence="  ")])
def test_void_rejects_bad_input(tmp_path, kw):
    p = str(tmp_path / "l.jsonl"); _two_claims(p)
    with pytest.raises(ValueError):
        ledger.resolve(p, "a", kw["killed"], kw["cause"], kw["evidence"], when=T(2), void=True)
    assert len(ledger.read(p)) == 2

def test_cli_void(tmp_path):
    p = str(tmp_path / "l.jsonl"); _two_claims(p)
    r = subprocess.run([sys.executable, "-m", "killswarm.cli", "--ledger", p, "resolve", "a", "--killed", "void",
                        "--evidence", "usability rule failed"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["void"] is True
