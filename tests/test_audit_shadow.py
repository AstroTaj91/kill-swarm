"""Independent audit of the P4 shadow arm (branch shadow-arm, 25c9a40 + e6a0b9e).

Every test here encodes a defect: it FAILS on the audited code and should pass once the defect is fixed.
Not committed to the branch. Helpers mirror tests/test_shadow.py.
"""
import json, os, shutil, tempfile, pytest
from killswarm import ledger, shadow
from killswarm.cli import main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
T = "2026-12-08T10:00:0%d+00:00"


def rep(claim="c1", p_kill=0.5, sev=(5,), registered=True):
    return {"claim_id": claim, "p_kill": p_kill, "cause_probs": EVEN, "registered": registered,
            "objections": [{"text": f"o{i}", "cause": "statistics", "severity": s, "test": "t", "citations": []}
                           for i, s in enumerate(sev)]}


@pytest.fixture
def env():
    d = tempfile.mkdtemp()
    return {"dir": d, "off": os.path.join(d, "forecasts.jsonl"), "sh": os.path.join(d, "shadow.jsonl")}


def write_report(env, report, sub="run1", card=None):
    d = os.path.join(env["dir"], sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "report.json")
    with open(p, "w") as f:
        json.dump(report, f)
    # panel.py writes card.json beside report.json in every run folder; decision 4 refuses a non-replay
    # record without one, so the default is the card register() commits ({"claim_id": ...}).
    with open(os.path.join(d, "card.json"), "w") as f:
        json.dump(card if card is not None else {"claim_id": report.get("claim_id")}, f)
    return p


def register(env, claim="c1", p_kill=0.5, when=T % 1, card=None):
    ledger.register(env["off"], claim, "text", "novelty_claim", p_kill, EVEN, source="panel:single:x",
                    when=when, card=card or {"claim_id": claim})


def snap(p):
    return tuple(open(x, "rb").read() if os.path.exists(x) else None for x in (p, p + ".head"))


# ---------------- (1) scientific integrity / isolation ----------------

def test_audit_record_refuses_shadow_ledger_equal_to_official(env):
    """P4: shadow forecasts go only to the shadow ledger, never to forecasts.jsonl. Nothing stops
    shadow_ledger == official_ledger; the entry is appended to the official ledger."""
    register(env, when="2026-12-01T00:00:00+00:00")  # earlier than now, so the time-order check does not mask it
    before = snap(env["off"])
    p = write_report(env, rep())
    with pytest.raises(shadow.ShadowRefused):
        shadow.record(p, env["off"], env["off"])
    assert snap(env["off"]) == before


def test_audit_cli_refuses_shadow_ledger_alias_of_official(env):
    """Same hole through the CLI with an aliased path (dir/../dir/forecasts.jsonl)."""
    register(env, when="2026-12-01T00:00:00+00:00")
    before = snap(env["off"])
    alias = os.path.join(env["dir"], "..", os.path.basename(env["dir"]), "forecasts.jsonl")
    p = write_report(env, rep())
    with pytest.raises(SystemExit):
        main(["--ledger", env["off"], "shadow", p, "--shadow-ledger", alias])
    assert snap(env["off"]) == before


def test_audit_score_pairs_with_the_forecast_the_shadow_was_built_on(env):
    """shadow_score takes the LATEST official forecast at scoring time, even one registered after the
    shadow entry, so p_shadow (built on p_kill 0.5) is compared with an official p_kill (0.9) it never saw."""
    register(env, p_kill=0.5, when=T % 1)
    e = shadow.record(write_report(env, rep(p_kill=0.5)), env["sh"], env["off"], when=T % 2)
    register(env, p_kill=0.9, when=T % 3)                       # a second official forecast, same claim
    ledger.resolve(env["off"], "c1", True, "other", when=T % 4)
    s = shadow.shadow_score(env["off"], env["sh"])
    assert e["official_p_kill"] == 0.5
    # either pair with the 0.5 forecast (Brier 0.25) or exclude the claim; never pair with 0.9 (Brier 0.01)
    assert s["n"] == 0 or s["brier_official"] == pytest.approx(0.25)


def test_audit_record_refuses_report_of_unregistered_run(env):
    """The only link between report.json and the official forecast is an equal p_kill (both M16
    forecasts are 0.45). A rerun whose report says registered: false is accepted as the forecast run."""
    register(env, p_kill=0.45)
    p = write_report(env, rep(p_kill=0.45, sev=(1,), registered=False))
    with pytest.raises(shadow.ShadowRefused):
        shadow.record(p, env["sh"], env["off"])


def test_audit_record_refuses_when_card_changed(env):
    """card_sha256 is copied from the official entry but never checked: the run's card.json (written by
    panel.py beside report.json) can differ from the registered card and the entry is still made."""
    register(env, card={"claim_id": "c1", "passes_if": "original"})
    p = write_report(env, rep(), card={"claim_id": "c1", "passes_if": "EDITED after the forecast"})
    with pytest.raises(shadow.ShadowRefused):
        shadow.record(p, env["sh"], env["off"])


def test_audit_score_refuses_tampered_official_ledger(env):
    """shadow_score verifies the shadow ledger but not the official one: an edited resolution
    (killed flipped, chain broken) is scored without complaint."""
    register(env)
    shadow.record(write_report(env, rep()), env["sh"], env["off"], when=T % 2)
    ledger.resolve(env["off"], "c1", True, "other", when=T % 3)
    lines = open(env["off"]).read().splitlines()
    r = json.loads(lines[-1]); r["killed"] = False
    open(env["off"], "w").write("\n".join(lines[:-1] + [json.dumps(r, sort_keys=True)]) + "\n")
    assert not ledger.verify(env["off"])
    with pytest.raises(shadow.ShadowRefused):
        shadow.shadow_score(env["off"], env["sh"])


def test_audit_record_refuses_time_before_official_forecast(env):
    """A non-replay entry may carry a time earlier than the official forecast it post-processes,
    and shadow_score counts it."""
    register(env, when="2026-12-08T10:00:00+00:00")
    with pytest.raises((shadow.ShadowRefused, ValueError)):
        shadow.record(write_report(env, rep()), env["sh"], env["off"], when="2026-12-01T00:00:00+00:00")


def test_audit_record_refuses_future_time(env):
    """A non-replay entry stamped years ahead is accepted; afterwards every real-time record is refused
    ("earlier than the previous entry"), so one bad call blocks the shadow ledger."""
    register(env, claim="a"); register(env, claim="b", when=T % 2)
    with pytest.raises((shadow.ShadowRefused, ValueError)):
        shadow.record(write_report(env, rep("a")), env["sh"], env["off"], when="2030-01-01T00:00:00+00:00")


def test_audit_zero_objections_follow_p4_formula():
    """P4's formula is defined for an empty objection set (empty product = 1, p_obj = 0). A lean check whose
    objections are all vague has objections == [] (panel.py moves them to 'vague'); the code refuses, so such
    claims can never be shadow-eligible (a selection effect on the 20-claim comparison).
    NOTE: contradicts the first assertion of tests/test_shadow.py::test_refuses_without_objections_or_pkill."""
    r = shadow.shadow_p(rep(p_kill=0.4, sev=()))
    assert r["p_obj"] == 0.0 and r["p_shadow"] == pytest.approx(0.2)


# ---------------- (2) ledger integrity ----------------

def test_audit_committed_shadow_ledger_verifies():
    """ledger/shadow.jsonl was committed without ledger/shadow.jsonl.head (forecasts.jsonl.head is committed).
    On a clean checkout verify() is False, shadow-score refuses and the next shadow record refuses to append."""
    path = os.path.join(ROOT, "ledger", "shadow.jsonl")
    assert os.path.exists(path)
    assert ledger.verify(path)


# ---------------- (3) edge cases ----------------

def test_audit_score_malformed_chained_entry_refused_cleanly(env):
    """A chained shadow_forecast entry missing p_shadow makes shadow_score raise KeyError, which the CLI does
    not catch (it catches ShadowRefused, ValueError, OSError), so the user gets a traceback."""
    register(env)
    ledger._append(env["sh"], {"kind": "shadow_forecast", "claim_id": "c1", "replay": False, "time": T % 2})
    ledger.resolve(env["off"], "c1", True, "other", when=T % 3)
    with pytest.raises(shadow.ShadowRefused):
        shadow.shadow_score(env["off"], env["sh"])
