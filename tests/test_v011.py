"""v0.1.1: the fixes for audit 4, checked from the other side (what must still work, and edge cases)."""
import itertools, json, os, re, shutil, tempfile, pytest
from killswarm import grader_control as gc, issue_card, ledger, panel, providers
from killswarm.cli import main
from killswarm.providers import ReplayProvider
from killswarm.schema import load_card

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
KILL_LOG = os.path.join(ROOT, "data", "kill_log.csv")
CARD = os.path.join(ROOT, "cards", "example-toy.json")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}


def crit(p=0.7):
    return json.dumps({"p_kill": p, "cause_probs": EVEN,
                       "objections": [{"text": "Weak evidence", "cause": "statistics", "severity": 4,
                                       "test": "Run an exact binomial test on the 20 flips.", "citations": []}]})


def test_registered_check_says_so_and_commits_the_whole_card(monkeypatch):
    monkeypatch.setattr(providers, "AnthropicProvider", providers.dry_run_provider)
    d = tempfile.mkdtemp(); led = os.path.join(d, "f.jsonl"); out = os.path.join(d, "o")
    s = main(["--ledger", led, "check", CARD, "--register", "--base-rates", KILL_LOG, "--out", out])
    md = open(os.path.join(out, "report.md")).read()
    assert s["registered"] and "Registered forecast (unvalidated): p_kill = 0.80" in md and "not registered" not in md
    assert json.load(open(os.path.join(out, "report.json")))["registered"] is True
    e = ledger.read(led)[0]
    assert e["card_sha256"] == ledger.card_sha256(load_card(CARD).to_dict()) and ledger.verify(led)
    # canonical: key order in the file does not matter
    assert ledger.card_sha256({"b": 1, "a": "é"}) == ledger.card_sha256({"a": "é", "b": 1})


def test_card_in_a_calibration_folder_or_explicit_id_map_is_refused(monkeypatch):
    prov = ReplayProvider(lambda m, s, u: crit())
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: prov)
    d = tempfile.mkdtemp(); led = os.path.join(d, "f.jsonl")
    folder = os.path.join(d, "calib"); os.makedirs(folder)
    shutil.copy(CARD, os.path.join(folder, "card.json"))  # its id is not in the map, but the folder is a calibration one
    open(os.path.join(folder, "id_map.csv"), "w").write("card_id,case_id\nZ9,some-case\n")
    with pytest.raises(SystemExit, match="retrospective"):
        main(["--ledger", led, "check", os.path.join(folder, "card.json"), "--register", "--out", os.path.join(d, "o")])
    mp = os.path.join(d, "elsewhere.csv"); open(mp, "w").write("card_id,case_id\ntoy-coin-14of20,x\n")
    with pytest.raises(SystemExit, match="retrospective"):
        main(["--ledger", led, "check", CARD, "--register", "--id-map", mp, "--out", os.path.join(d, "o2")])
    assert prov.calls == [] and ledger.read(led) == []


def test_register_command_refuses_a_calibration_card_id(monkeypatch):
    monkeypatch.chdir(ROOT)  # the default id map is cards/calib/id_map.csv, relative like data/kill_log.csv
    led = os.path.join(tempfile.mkdtemp(), "f.jsonl")
    with pytest.raises(SystemExit, match="retrospective"):
        main(["--ledger", led, "register", "C01", "--text", "t", "--type", "t1", "--p-kill", "0.5"])
    assert ledger.read(led) == []


def test_panel_register_refuses_a_judge_fallback_run(monkeypatch):
    def respond(m, s, u):
        return "not json" if "ROLE: JUDGE" in s else crit()
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: ReplayProvider(respond))
    d = tempfile.mkdtemp(); led = os.path.join(d, "f.jsonl")
    with pytest.raises(SystemExit, match="degraded run"):
        main(["--ledger", led, "panel", CARD, "--register", "--base-rates", KILL_LOG, "--out", os.path.join(d, "o")])
    assert ledger.read(led) == []


def test_derangement_is_found_whenever_it_exists_exhaustive():
    for n in range(2, 7):
        ids = [f"c{i}" for i in range(n)]
        for causes in itertools.product("xyz", repeat=n):
            cause = dict(zip(ids, causes))
            exists = any(all(cause[a] != cause[b] for a, b in zip(ids, p)) for p in itertools.permutations(ids))
            m, ok = gc.derangement(ids, cause)
            assert sorted(m) == ids and sorted(m.values()) == ids and all(a != b for a, b in m.items())
            assert ok == exists and (not ok or all(cause[a] != cause[b] for a, b in m.items()))
            assert gc.derangement(list(reversed(ids)), cause) == (m, ok)  # deterministic


@pytest.mark.parametrize("text", ["&#64;octocat", "&#x40;octocat", "&commat;octocat", "@octocat", "a.@octocat",
                                  "see GH-12 and #3 and owner/repo#4", "go to https://evil.example or www.evil.example",
                                  "<a href=x>y</a> [t](u) ![i](s) [t] [r]"])
def test_defang_breaks_every_pattern(text):
    out = issue_card.defang(text)
    assert out.replace(issue_card.ZWSP, "") == text  # reads the same
    for bad in ("&#", "&commat;", "@octocat", "GH-1", "#3", "#4", "://", "www.e", "<a", "</", "](", "] ["):
        assert bad not in out


def test_report_cannot_close_its_code_block():
    md = "line\n````\n# not a heading\n```\n@octocat"
    c = issue_card.build_comment("ab", md)
    fence = re.search(r"^(`{3,})text$", c, re.M).group(1)
    assert len(fence) == 5 and c.rstrip().endswith(fence) and c.count(fence) == 2
