import os, tempfile, pytest
from killswarm import ledger, score

def led():
    return os.path.join(tempfile.mkdtemp(), "f.jsonl")

def test_chain_and_tamper():
    p = led()
    ledger.register(p, "a", "claim a", "t", 0.7, {"prior_art": 1.0}, when="2026-01-01T00:00:00+00:00")
    ledger.resolve(p, "a", True, "prior_art", when="2026-01-02T00:00:00+00:00")
    assert ledger.verify(p)
    txt = open(p).read().replace("0.7", "0.9"); open(p, "w").write(txt)
    assert not ledger.verify(p)

def test_no_forecast_after_outcome():
    p = led()
    ledger.resolve(p, "a", False)
    with pytest.raises(ValueError):
        ledger.register(p, "a", "x", "t", 0.5, {})

def test_validation():
    p = led()
    with pytest.raises(ValueError): ledger.register(p, "a", "x", "t", 1.2, {})
    with pytest.raises(ValueError): ledger.register(p, "a", "x", "t", 0.5, {"nope": 1.0})
    with pytest.raises(ValueError): ledger.register(p, "a", "x", "t", 0.5, {"other": 0.4})

def test_score_and_base_rate():
    p = led()
    cases = [(0.9, True), (0.1, False), (0.8, True), (0.2, False)]
    for i, (pk, killed) in enumerate(cases):  # entry times may no longer go backwards: register all first
        ledger.register(p, f"c{i}", f"claim {i}", "t", pk, {"statistics": 0.6, "other": 0.4}, when=f"2026-01-0{i+1}T00:00:00+00:00")
    for i, (pk, killed) in enumerate(cases):
        ledger.resolve(p, f"c{i}", killed, "statistics" if killed else None, when=f"2026-02-0{i+1}T00:00:00+00:00")
    s = score.score(p)
    assert s["n"] == 4 and abs(s["brier"] - 0.025) < 1e-9
    assert s["skill_vs_base_rate"] > 0 and s["top_cause_hits"] == 2
    assert score.base_rates([{"claim_type": "t", "killed": True}])["t"] == pytest.approx(2 / 3)
