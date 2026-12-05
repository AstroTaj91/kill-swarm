import json, os, tempfile, pytest
from killswarm import ledger, panel, providers, verify
from killswarm.cli import main
from killswarm.personas import PERSONAS
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card, validate_critique

CARD = os.path.join(os.path.dirname(__file__), "..", "cards", "example-toy.json")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}

def crit(p=0.7, objs=None, causes=None):
    return {"p_kill": p, "cause_probs": causes or EVEN,
            "objections": objs if objs is not None else [
                {"text": "Weak evidence", "cause": "statistics", "severity": 4,
                 "test": "Run an exact binomial test on the 20 flips.", "citations": []}]}

def j(o):
    return json.dumps(o)

def card():
    return load_card(CARD)

def three():
    return PERSONAS[:3]

def test_valid_flow():
    prov = ReplayProvider([j(crit(0.6)), j(crit(0.7)), j(crit(0.8)), "```json\n" + j(dict(crit(0.75), objections=[
        {"text": "Weak evidence", "cause": "statistics", "severity": 4, "raised_by": 3,
         "test": "Run an exact binomial test on the 20 flips.", "citations": ["arXiv:2502.09858"]}])) + "\n```"])
    r = panel.run_kill(card(), prov, personas=three())
    assert r["header"] == "Simulated critique, not expert opinion."
    assert r["p_kill"] == 0.75 and r["critics_valid"] == 3 and r["calls"] == 4
    assert r["objections"][0]["raised_by"] == 3 and not r["judge_fallback"]
    assert r["cost_usd"] > 0 and not r["budget_stopped"]
    # critics never see each other: only the judge prompt mentions critics
    assert all("CRITIC A" not in c["user"] for c in prov.calls[:3]) and "CRITIC A" in prov.calls[3]["user"]

def test_repair_exactly_once():
    prov = ReplayProvider(["not json at all", j(crit(0.6))])
    r = panel.run_kill(card(), prov, personas=PERSONAS[:1])
    assert len(prov.calls) == 2 and r["critics_valid"] == 1
    assert "no JSON object found" in prov.calls[1]["user"]

def test_still_invalid_dropped():
    bad = dict(crit(), p_kill=3)
    prov = ReplayProvider([j(bad), j(bad), j(crit(0.5)), j(crit(0.9))])
    r = panel.run_kill(card(), prov, personas=PERSONAS[:2], arm="panel")
    assert len(r["critics_dropped"]) == 1 and r["critics_dropped"][0]["critic"] == PERSONAS[0]["id"]
    assert r["critics_valid"] == 1 and r["p_kill"] == 0.5  # one valid critic: no judge
    assert len(prov.calls) == 3

def test_vague_separated():
    objs = [{"text": "Too vague", "cause": "other", "severity": 5, "test": "look closer", "citations": []},
            {"text": "Concrete", "cause": "statistics", "severity": 2, "test": "Run the exact binomial test at alpha 0.05.", "citations": []}]
    r = panel.run_kill(card(), ReplayProvider([j(crit(objs=objs))]), personas=PERSONAS[:1])
    assert [o["text"] for o in r["objections"]] == ["Concrete"]
    assert [o["text"] for o in r["vague"]] == ["Too vague"]

def test_budget_stop():
    prov = ReplayProvider(lambda m, s, u: j(crit()))
    r = panel.run_kill(card(), prov, budget_usd=1e-9)  # even the first call's worst case exceeds the cap
    assert r["budget_stopped"] and len(prov.calls) == 0 and r["critics_valid"] == 0
    assert r["p_kill"] is None and r["cost_usd"] == 0 and not r["complete"]

def test_judge_invalid_falls_back():
    prov = ReplayProvider([j(crit(0.2)), j(crit(0.6)), j(crit(0.9)), "garbage", "still garbage"])
    r = panel.run_kill(card(), prov, personas=three())
    assert r["judge_fallback"] and r["p_kill"] == 0.6
    assert abs(sum(r["cause_probs"].values()) - 1) < 1e-9 and len(r["objections"]) == 3

def test_arms():
    prov = ReplayProvider(lambda m, s, u: j(crit()))
    r = panel.run_kill(card(), prov, arm="single")
    assert len(prov.calls) == 1 and prov.calls[0]["model"] == "claude-opus-5-5" and r["arm"] == "single"
    prov = ReplayProvider(lambda m, s, u: j(crit()))
    r = panel.run_kill(card(), prov, arm="samples", personas=three())
    assert len(prov.calls) == 4 and [c["model"] for c in prov.calls][-1] == "claude-opus-5-5"

def test_normalise_and_errors():
    c, e = validate_critique(crit(causes={"statistics": 0.5, "other": 0.52}))
    assert c and abs(sum(c["cause_probs"].values()) - 1) < 1e-9
    c, e = validate_critique(crit(causes={"statistics": 0.5}))
    assert c is None and e
    c, e = validate_critique(crit(causes={"nope": 1.0}))
    assert c is None

def test_verify_ids_and_check():
    ids = verify.extract_ids(["POPPER arXiv:2502.09858.", "doi:10.64898/2026.09.23.26363773).", "no id here"])
    assert ids == ["arxiv:2502.09858", "doi:10.64898/2026.09.23.26363773"]
    def fetch(url):
        if "2502" in url: return 200
        if "doi.org" in url: return 404
        raise OSError("down")
    res = verify.check(ids + ["arxiv:2601.07606"], fetch)
    assert res == {"verified": ["arxiv:2502.09858"], "unverified": ["doi:10.64898/2026.09.23.26363773"],
                   "unchecked": ["arxiv:2601.07606"]}
    assert verify.check(["arxiv:2601.07606"], lambda u: (_ for _ in ()).throw(OSError()))["unchecked"]

def test_run_kill_verify_flag():
    o = [{"text": "t", "cause": "prior_art", "severity": 3, "test": "Search ADS for the exact result.",
          "citations": ["arXiv:2502.09858", "Some Author 2020"]}]
    r = panel.run_kill(card(), ReplayProvider([j(crit(objs=o))]), personas=PERSONAS[:1],
                       verify_citations=True, fetch=lambda u: 404)
    assert "Some Author 2020: no identifier" in r["unverified_citations"]
    assert "arxiv:2502.09858: not found" in r["unverified_citations"]

def test_cost():
    assert providers.cost("claude-haiku-5-5", 1_000_000, 1_000_000) == pytest.approx(0.60)
    assert providers.cost("claude-opus-5-5", 500_000, 100_000) == pytest.approx(4.0)
    assert providers.cost("mystery", 1_000_000, 0) == 8.0

def test_cli_dry_run_and_register(capsys):
    # --dry-run with --register is now refused (see test_fixes); a dry run never touches the ledger
    d = tempfile.mkdtemp(); led = os.path.join(d, "f.jsonl"); out = os.path.join(d, "run")
    s = main(["--ledger", led, "panel", CARD, "--dry-run", "--out", out])
    assert json.loads(capsys.readouterr().out)["p_kill"] == s["p_kill"]
    assert open(os.path.join(out, "report.md")).readline().strip() == panel.HEADER
    for name in ("card.json", "calls.jsonl", "report.json"):
        assert os.path.exists(os.path.join(out, name))
    assert not os.path.exists(led) and s["registered"] is False
