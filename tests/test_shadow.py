"""Shadow arm (PROTOCOL.md P4): formula, eligibility, isolation from the official ledger, scoring."""
import hashlib, json, os, tempfile, pytest
from killswarm import ledger, shadow
from killswarm.cli import main

EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
T = "2026-12-08T10:00:0%d+00:00"


def rep(claim="c1", p_kill=0.5, sev=(5,), cause_probs=None):
    return {"claim_id": claim, "p_kill": p_kill, "cause_probs": cause_probs or EVEN,
            "objections": [{"text": f"o{i}", "cause": "statistics", "severity": s, "test": "t", "citations": []}
                           for i, s in enumerate(sev)]}


@pytest.fixture
def env():
    d = tempfile.mkdtemp()
    return {"dir": d, "off": os.path.join(d, "forecasts.jsonl"), "sh": os.path.join(d, "shadow.jsonl")}


def write_report(env, report, name="report.json"):
    p = os.path.join(env["dir"], name)
    with open(p, "w") as f:
        json.dump(report, f)
    return p


def register(env, claim="c1", p_kill=0.5, when=T % 1, card=None):
    ledger.register(env["off"], claim, "text", "novelty_claim", p_kill, EVEN, source="check:lean:x",
                    when=when, card=card or {"claim_id": claim})


def read_bytes(p):
    return open(p, "rb").read() if os.path.exists(p) else None


# ---- formula ----

def test_constants_equal_p4():
    assert (shadow.SEVERITY_WEIGHT, shadow.W_OFFICIAL, shadow.W_OBJECTIONS) == (0.06, 0.5, 0.5)
    assert (shadow.CLIP_LOW, shadow.CLIP_HIGH, shadow.TOP_N) == (0.05, 0.95, 5)
    assert shadow.SOURCE == "shadow:p4:objection-weighted"


def test_exact_values_by_hand():
    # severities 5,4,3,2,1 -> factors 1-0.30, 1-0.24, 1-0.18, 1-0.12, 1-0.06
    keep = 0.70 * 0.76 * 0.82 * 0.88 * 0.94
    assert keep == pytest.approx(0.360857728)
    p_obj = 1 - 0.360857728                      # 0.639142272
    r = shadow.shadow_p(rep(p_kill=0.2, sev=(5, 4, 3, 2, 1)))
    assert r["p_obj"] == pytest.approx(0.639142272, abs=1e-12)
    assert r["p_shadow"] == pytest.approx(0.5 * 0.2 + 0.5 * p_obj, abs=1e-12)
    assert r["p_shadow"] == pytest.approx(0.419571136, abs=1e-12)
    assert r["p_kill"] == 0.2 and r["n_objections"] == 5


def test_single_objection():
    r = shadow.shadow_p(rep(p_kill=0.5, sev=(5,)))
    assert r["p_obj"] == pytest.approx(0.30) and r["p_shadow"] == pytest.approx(0.40)


def test_clip_low():
    r = shadow.shadow_p(rep(p_kill=0.0, sev=(1,)))      # 0.5*0 + 0.5*0.06 = 0.03 -> 0.05
    assert r["p_obj"] == pytest.approx(0.06) and r["p_shadow"] == 0.05


def test_clip_high(monkeypatch):
    # With the P4 constants the maximum is 0.5 + 0.5*(1-0.7**5) = 0.916, so 0.95 cannot be reached.
    assert shadow.shadow_p(rep(p_kill=1.0, sev=(5,) * 5))["p_shadow"] == pytest.approx(0.5 + 0.5 * (1 - 0.7 ** 5))
    monkeypatch.setattr(shadow, "SEVERITY_WEIGHT", 0.2)  # s=5 -> factor 0 -> p_obj = 1 -> raw 1.0
    assert shadow.shadow_p(rep(p_kill=1.0, sev=(5,)))["p_shadow"] == 0.95


def test_top5_only():
    base = shadow.shadow_p(rep(sev=(3, 3, 3, 3, 3)))
    more = shadow.shadow_p(rep(sev=(3, 3, 3, 3, 3, 5, 5, 5)))
    assert more["p_shadow"] == base["p_shadow"] and more["n_objections"] == 5
    # ranked order is the report's order: a late severity-5 is ignored, an early one is used
    assert shadow.shadow_p(rep(sev=(1, 1, 1, 1, 1, 5)))["p_obj"] == pytest.approx(1 - 0.94 ** 5)


def test_refuses_without_objections_or_pkill():
    with pytest.raises(shadow.ShadowRefused):
        shadow.shadow_p(rep(sev=()))
    with pytest.raises(shadow.ShadowRefused):
        shadow.shadow_p(rep(p_kill=None))
    with pytest.raises(shadow.ShadowRefused):
        shadow.shadow_p({"claim_id": "c1", "p_kill": 0.5})
    with pytest.raises(shadow.ShadowRefused):
        shadow.shadow_p(rep(sev=(6,)))
    with pytest.raises(shadow.ShadowRefused):
        shadow.shadow_p(rep(sev=(0,)))


# ---- eligibility and the shadow ledger ----

def test_record_writes_expected_entry(env):
    card = {"claim_id": "c1", "x": 1}
    register(env, p_kill=0.2, card=card)
    p = write_report(env, rep(p_kill=0.2, sev=(5, 4, 3, 2, 1)))
    e = shadow.record(p, env["sh"], env["off"])
    assert e["kind"] == "shadow_forecast" and e["replay"] is False
    assert e["claim_id"] == "c1" and e["card_sha256"] == ledger.card_sha256(card)
    assert e["official_p_kill"] == 0.2 and e["cause_probs"] == EVEN
    assert e["p_shadow"] == pytest.approx(0.419571136, abs=1e-12) and e["p_obj"] == pytest.approx(0.639142272)
    assert e["source"] == "shadow:p4:objection-weighted"
    assert e["report_sha256"] == hashlib.sha256(open(p, "rb").read()).hexdigest()
    assert ledger.parse_time(e["time"]) and ledger.verify(env["sh"])


def test_cause_probs_copied_from_official_not_report(env):
    official = {c: 0.0 for c in ledger.CAUSES}; official["prior_art"] = 1.0
    ledger.register(env["off"], "c1", "t", "novelty_claim", 0.5, official, when=T % 1, card={"a": 1})
    e = shadow.record(write_report(env, rep()), env["sh"], env["off"])
    assert e["cause_probs"] == official


def test_refuse_unregistered(env):
    register(env, claim="other")
    with pytest.raises(shadow.ShadowRefused, match="no registered official forecast"):
        shadow.record(write_report(env, rep()), env["sh"], env["off"])
    assert not os.path.exists(env["sh"])


def test_refuse_resolved(env):
    register(env)
    ledger.resolve(env["off"], "c1", True, "prior_art", when=T % 2)
    with pytest.raises(shadow.ShadowRefused, match="already resolved"):
        shadow.record(write_report(env, rep()), env["sh"], env["off"])


def test_refuse_pkill_mismatch(env):
    register(env, p_kill=0.5)
    with pytest.raises(shadow.ShadowRefused, match="does not match"):
        shadow.record(write_report(env, rep(p_kill=0.51)), env["sh"], env["off"])
    # equal within 1e-9 is accepted
    e = shadow.record(write_report(env, rep(p_kill=0.5 + 1e-10)), env["sh"], env["off"])
    assert e["replay"] is False


def test_refuse_duplicate(env):
    register(env)
    p = write_report(env, rep())
    shadow.record(p, env["sh"], env["off"])
    with pytest.raises(shadow.ShadowRefused, match="already has a shadow forecast"):
        shadow.record(p, env["sh"], env["off"])
    assert len(ledger.read(env["sh"])) == 1


def test_refuse_unusable_report_before_writing(env):
    register(env)
    with pytest.raises(shadow.ShadowRefused):
        shadow.record(write_report(env, rep(sev=())), env["sh"], env["off"])
    with pytest.raises(shadow.ShadowRefused):
        shadow.record(write_report(env, rep(p_kill=None)), env["sh"], env["off"], replay=True)
    assert not os.path.exists(env["sh"])


def test_replay_path_writes_replay_true(env):
    register(env)
    ledger.resolve(env["off"], "c1", False, when=T % 2)
    e = shadow.record(write_report(env, rep()), env["sh"], env["off"], replay=True)
    assert e["replay"] is True and e["claim_id"] == "c1" and ledger.verify(env["sh"])
    # replay of a claim that was never registered is also allowed, and labelled
    e2 = shadow.record(write_report(env, rep(claim="never")), env["sh"], env["off"], replay=True)
    assert e2["replay"] is True and e2["card_sha256"] is None


def test_replay_does_not_block_a_later_real_entry(env):
    register(env)
    p = write_report(env, rep())
    shadow.record(p, env["sh"], env["off"], replay=True)
    assert shadow.record(p, env["sh"], env["off"])["replay"] is False


def test_official_ledger_bytes_unchanged(env):
    register(env, claim="c1"); register(env, claim="c2", when=T % 2)
    ledger.resolve(env["off"], "c2", True, "other", when=T % 3)
    before = (read_bytes(env["off"]), read_bytes(env["off"] + ".head"))
    shadow.record(write_report(env, rep("c1")), env["sh"], env["off"])
    shadow.record(write_report(env, rep("c2"), "r2.json"), env["sh"], env["off"], replay=True)
    for bad in (rep("c1"), rep("c2"), rep("zzz"), rep("c1", sev=())):
        try:
            shadow.record(write_report(env, bad, "r3.json"), env["sh"], env["off"])
        except shadow.ShadowRefused:
            pass
    shadow.shadow_score(env["off"], env["sh"])
    assert (read_bytes(env["off"]), read_bytes(env["off"] + ".head")) == before
    assert ledger.verify(env["off"])


def test_shadow_chain_verifies_and_detects_tampering(env):
    for i, c in enumerate(["a", "b", "c"]):
        register(env, claim=c, when=T % (i + 1))
        shadow.record(write_report(env, rep(c), f"{c}.json"), env["sh"], env["off"])
    assert ledger.verify(env["sh"])
    lines = open(env["sh"]).read().splitlines()
    e = json.loads(lines[1]); e["p_shadow"] = 0.99
    tampered = lines[:1] + [json.dumps(e, sort_keys=True)] + lines[2:]
    open(env["sh"], "w").write("\n".join(tampered) + "\n")
    assert not ledger.verify(env["sh"])
    # truncation is caught by the head file too
    open(env["sh"], "w").write("\n".join(lines[:2]) + "\n")
    assert not ledger.verify(env["sh"])
    with pytest.raises(shadow.ShadowRefused):
        shadow.shadow_score(env["off"], env["sh"])


# ---- scoring ----

def toy(env):
    """A and B: shadow-eligible, resolved. C: replay only. D: shadow, still open. E: official only."""
    for i, c in enumerate("ABCDE"):
        register(env, claim=c, p_kill=0.5, when=T % i)
    shadow.record(write_report(env, rep("A"), "A.json"), env["sh"], env["off"], when="2026-12-08T11:00:00+00:00")
    shadow.record(write_report(env, rep("B"), "B.json"), env["sh"], env["off"], when="2026-12-08T11:00:01+00:00")
    shadow.record(write_report(env, rep("D"), "D.json"), env["sh"], env["off"], when="2026-12-08T11:00:02+00:00")
    ledger.resolve(env["off"], "A", True, "prior_art", when="2026-12-08T12:00:00+00:00")
    ledger.resolve(env["off"], "B", False, when="2026-12-08T12:00:01+00:00")
    ledger.resolve(env["off"], "C", True, "other", when="2026-12-08T12:00:02+00:00")
    ledger.resolve(env["off"], "E", True, "other", when="2026-12-08T12:00:03+00:00")
    shadow.record(write_report(env, rep("C"), "C.json"), env["sh"], env["off"], replay=True,
                  when="2026-12-08T13:00:00+00:00")


def test_shadow_score_toy_pair_and_replay_excluded(env):
    toy(env)
    s = shadow.shadow_score(env["off"], env["sh"])
    # p_shadow = 0.5*0.5 + 0.5*0.30 = 0.40 ; official 0.5.  A killed, B not.
    assert s["n"] == 2 and sorted(s["claims"]) == ["A", "B"]          # C (replay), D (open), E (no shadow) excluded
    assert s["brier_shadow"] == pytest.approx((0.6 ** 2 + 0.4 ** 2) / 2)    # 0.26
    assert s["brier_official"] == pytest.approx(0.25)
    assert s["brier_diff_shadow_minus_official"] == pytest.approx(0.01)
    lo, hi = s["diff_ci95"]
    assert lo <= 0.01 <= hi and s["exploratory"] is True
    assert "exploratory until 20" in s["note"] and "never quote as skill before 20" in s["note"]
    assert s["bootstrap"] == {"resamples": 10000, "seed": shadow.BOOTSTRAP_SEED}
    assert shadow.shadow_score(env["off"], env["sh"]) == s            # seeded, so repeatable


def test_shadow_score_empty(env):
    register(env)
    shadow.record(write_report(env, rep()), env["sh"], env["off"])
    s = shadow.shadow_score(env["off"], env["sh"])
    assert s["n"] == 0 and s["exploratory"] is True and "brier_shadow" not in s


def test_score_excludes_shadow_entry_committed_after_resolution(env):
    register(env)
    shadow.record(write_report(env, rep()), env["sh"], env["off"], when="2026-12-08T14:00:00+00:00")
    ledger.resolve(env["off"], "c1", True, "other", when="2026-12-08T12:00:00+00:00")
    assert shadow.shadow_score(env["off"], env["sh"])["n"] == 0


# ---- CLI ----

def test_cli_shadow_score_and_verify(env, capsys):
    register(env, p_kill=0.5)
    p = write_report(env, rep())
    out = main(["shadow", p, "--shadow-ledger", env["sh"], "--ledger", env["off"]])
    assert out["p_shadow"] == pytest.approx(0.4) and ledger.verify(env["sh"])
    assert main(["verify", "--ledger", env["sh"]]) == None and '"intact": true' in capsys.readouterr().out
    assert main(["--ledger", env["off"], "shadow-score", "--shadow-ledger", env["sh"]])["n"] == 0
    assert "exploratory until 20" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="already has a shadow forecast"):
        main(["shadow", p, "--shadow-ledger", env["sh"], "--ledger", env["off"]])
    with pytest.raises(SystemExit, match="no registered official forecast"):
        main(["shadow", write_report(env, rep("nope"), "n.json"), "--shadow-ledger", env["sh"],
              "--ledger", env["off"]])
