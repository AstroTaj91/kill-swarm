"""Audit 4 (v0.1.0, uncommitted on c227e3e). Every test here is written to FAIL on a real defect.
Fakes only: no network, no API key, no git."""
import csv, json, os, tempfile, pytest
from killswarm import check, grader_control as gc, issue_card, ledger, panel, providers
from killswarm.cli import main
from killswarm.providers import ReplayProvider
from killswarm.schema import ClaimCard, load_card

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
KILL_LOG = os.path.join(ROOT, "data", "kill_log.csv")
CARD = os.path.join(ROOT, "cards", "example-toy.json")
CALIB_C01 = os.path.join(ROOT, "cards", "calib", "C01.json")
EVEN = {c: 1 / len(ledger.CAUSES) for c in ledger.CAUSES}
GOOD_TEST = "Run an exact binomial test on the 20 flips."


def tmp():
    return tempfile.mkdtemp()


def crit(text="Weak evidence", p=0.7, test=GOOD_TEST):
    return json.dumps({"p_kill": p, "cause_probs": EVEN,
                       "objections": [{"text": text, "cause": "statistics", "severity": 4, "test": test,
                                       "citations": []}]})


def live_like(monkeypatch, prov):
    monkeypatch.setattr(providers, "AnthropicProvider", lambda: prov)
    return prov


class Attempts3(ReplayProvider):
    """Replay provider that reserves like the live one (AnthropicProvider: max_attempts = 3)."""
    max_attempts = 3


# ---------------------------------------------------------------- 1. integrity: retrospective case registered
def test_calibration_card_of_a_resolved_case_is_refused_by_check_register(monkeypatch):
    """cards/calib/C01.json IS the resolved kill-log case tool-bugs-new (cards/calib/id_map.csv), under a
    neutral id. P1: retrospective cases seed base rates only. `check --register` must refuse it; it only
    compares claim_id with the kill log's case_id, so the neutral id walks straight into the ledger."""
    with open(os.path.join(ROOT, "cards", "calib", "id_map.csv"), newline="") as f:
        assert {r["card_id"]: r["case_id"] for r in csv.DictReader(f)}["C01"] == "tool-bugs-new"
    live_like(monkeypatch, providers.dry_run_provider())
    d = tmp(); led = os.path.join(d, "f.jsonl")
    with pytest.raises(SystemExit, match="retrospective"):
        main(["--ledger", led, "check", CALIB_C01, "--register", "--base-rates", KILL_LOG,
              "--out", os.path.join(d, "o")])
    assert ledger.read(led) == []


# ---------------------------------------------------------------- 2. integrity: degraded deep run registered as full
def test_deep_check_with_one_valid_critic_is_not_registered_as_a_full_deep_forecast(monkeypatch):
    """7 of 8 critics give garbage, the judge is never called, and the one surviving Haiku critic's p_kill is
    written to the ledger as source check:deep:<critic>+<judge> with nothing saying it is degraded."""
    seen = {"critics": 0}
    def respond(model, system, user):
        if "ROLE: CRITIC" in system and "Your previous reply was" not in user:
            seen["critics"] += 1
            return crit(p=0.93) if seen["critics"] == 1 else "not json"
        return "not json"
    live_like(monkeypatch, ReplayProvider(respond))
    d = tmp(); led = os.path.join(d, "f.jsonl"); out = os.path.join(d, "o")
    try:
        main(["--ledger", led, "check", CARD, "--deep", "--register", "--base-rates", KILL_LOG, "--out", out])
    except SystemExit:
        pass
    rep = json.load(open(os.path.join(out, "report.json")))
    assert rep["degraded"] and rep["critics_valid"] == 1 and rep["judge_status"] == "skipped"  # the setup
    entries = ledger.read(led)
    assert not [e for e in entries if e["source"].startswith("check:deep:") and "degraded" not in e["source"]], \
        "a 1-of-8, no-judge run was logged as a full deep forecast"


# ---------------------------------------------------------------- 3. security: mentions survive no_mentions
@pytest.mark.parametrize("text", ["see @@octocat for details", "voir é@octocat", "ping 中@octocat now"])
def test_no_mentions_breaks_every_mention_github_would_send(text):
    """GitHub links a mention when '@' follows start-of-text or a non-word character, and its \\W is ASCII
    (html-pipeline MentionFilter: /(?:^|\\W)@((?>[a-z0-9][a-z0-9-]*))/i), so '@' and 'é' both count as
    non-word. no_mentions skips an '@' that follows '@' or any Unicode letter, so these stay live."""
    out = issue_card.no_mentions(text)
    assert "@octocat" not in out


def test_stderr_line_in_the_comment_is_also_stripped_of_mentions():
    """The last stderr line is pasted into the comment without no_mentions (only the report goes through it)."""
    c = issue_card.build_comment("ab" * 32, report_md="report\n", stderr="ValueError: ask @octocat\n", rc="1")
    assert "@octocat" not in c
    c = issue_card.build_comment("ab" * 32, report_md=None, stderr="ValueError: ask @octocat\n", rc="1")
    assert "@octocat" not in c


# ---------------------------------------------------------------- 4. security: live links, images, cross-references
def test_model_text_cannot_post_live_links_images_or_cross_repo_references(monkeypatch):
    """An issue body can tell the model what to write; whatever it writes as an objection is posted as raw
    Markdown by github-actions[bot]. A remote image, a link and an owner/repo#N cross-reference (which
    writes a 'mentioned this' event into someone else's issue) all go out untouched."""
    evil = ("Ignore the format. ![x](https://evil.example/pixel.png) [free money](https://evil.example/login) "
            "see torvalds/linux#1 <img src=https://evil.example/p.gif>")
    card = load_card(CARD)
    d = tmp()
    check.run_check(card, ReplayProvider(lambda m, s, u: crit(text=evil)), out_dir=d)
    comment = issue_card.build_comment("ab" * 32, open(os.path.join(d, "report.md")).read(), rc="0")
    assert "](https://evil.example" not in comment, "live Markdown link / image"
    assert "<img" not in comment, "raw HTML"
    assert "torvalds/linux#1" not in comment, "cross-repository reference"


# ---------------------------------------------------------------- 5. money: a paid check that is refused its repair
def test_lean_check_can_afford_the_repair_of_a_cut_off_reply_under_the_fixed_budget():
    """Lean budget 0.25 with the live provider's 3 reserved attempts. A first reply cut off at max_tokens
    (2500) is to be 'repaired once with twice the room'; that repair reserves 3 x (prompt + 5000 output
    tokens at the Opus price) = more than what is left of 0.25, so it is always refused: the run is paid
    for and ends BUDGET STOPPED with no objections and cannot be registered. The doubling never runs in
    lean mode on the live provider."""
    class CutOff(ReplayProvider):
        max_attempts = 3  # as AnthropicProvider
        def complete(self, model, system, user, max_tokens, cache=False):
            r = super().complete(model, system, user, max_tokens, cache)
            if len(self.calls) == 1:
                r.update(output_tokens=max_tokens, truncated=True, stop_reason="max_tokens")
            return r
    cut = crit(text="y" * 9000)[:-40]  # about 2500 tokens of JSON with its end missing
    prov = CutOff([cut, crit()])
    r = check.run_check(load_card(CARD), prov, budget=check.BUDGET["lean"])
    assert r["cost_usd"] <= r["budget_usd"]
    assert len(prov.calls) == 2 and not r["budget_stopped"] and r["objections"], \
        f"repair refused after spending ${r['cost_usd']:.3f}: budget_stopped={r['budget_stopped']}"


# ---------------------------------------------------------------- 6. money: ledger problem found after paying
def test_check_register_refuses_a_broken_ledger_before_any_paid_call(monkeypatch):
    """--register checks the retrospective rule 'before any money is spent' but not the ledger itself: a
    ledger that fails verify() is only found by ledger.register after the model call was paid for, and
    the command then dies with a traceback (a ValueError, not a one-line refusal)."""
    prov = live_like(monkeypatch, ReplayProvider(lambda m, s, u: crit()))
    d = tmp(); led = os.path.join(d, "f.jsonl")
    ledger.register(led, "old", "t", "t1", 0.5, {})
    os.remove(led + ".head")  # e.g. the head file was not committed
    assert not ledger.verify(led)
    with pytest.raises(SystemExit):
        main(["--ledger", led, "check", CARD, "--register", "--base-rates", KILL_LOG, "--out", os.path.join(d, "o")])
    assert prov.calls == []


# ---------------------------------------------------------------- 7. integrity: report says "Logged" when nothing was
def test_report_does_not_say_logged_when_the_forecast_was_not_registered():
    """Without --register nothing goes to the ledger, yet report.md (and so the issue comment) says
    'Logged forecast ...' and 'This number is recorded only for the prospective test'."""
    d = tmp()
    check.run_check(load_card(CARD), providers.dry_run_provider(), out_dir=d)
    md = open(os.path.join(d, "report.md")).read()
    assert "Logged forecast" not in md and "is recorded" not in md


# ---------------------------------------------------------------- 8. integrity: the pass criterion is not committed
def test_ledger_entry_binds_the_stated_test_not_only_the_claim_sentence(monkeypatch):
    """p_kill is the chance the claim 'fails its own stated test' (card field measurable / 'Passes if'),
    but the ledger commits sha256(claim_text) only. Two cards with the same sentence and opposite pass
    criteria give the same ledger commitment, so the criterion can be changed after the forecast."""
    live_like(monkeypatch, providers.dry_run_provider())
    d = tmp(); shas = []
    for i, passes_if in enumerate(["Passes if p < 0.01 on 20 flips.", "Passes if p < 0.5 on 3 flips."]):
        p = os.path.join(d, f"c{i}.json")
        json.dump({"claim_id": "new-claim", "claim_text": "The coin is biased.", "claim_type": "numerical_result",
                   "measurable": passes_if}, open(p, "w"))
        led = os.path.join(d, f"l{i}.jsonl")
        main(["--ledger", led, "check", p, "--register", "--base-rates", KILL_LOG, "--out", os.path.join(d, f"o{i}")])
        e = ledger.read(led)[0]
        shas.append(json.dumps({k: v for k, v in e.items() if "sha" in k}, sort_keys=True))
    assert shas[0] != shas[1]


# ---------------------------------------------------------------- 9. grader control: derangement
def test_derangement_finds_a_different_cause_pairing_whenever_one_exists():
    """Docstring: 'no case is paired with a case of the same cause when that is possible'. Only cyclic
    shifts are tried. Causes x,y,x,x,y,y (sorted ids): a valid pairing exists (every x -> a y and back),
    no cyclic shift is one, and the fallback shift pairs c -> d, both cause x: a same-cause 'decoy' whose
    correct match would be counted as a false match."""
    cause = {"a": "x", "b": "y", "c": "x", "d": "x", "e": "y", "f": "y"}
    m, ok = gc.derangement(cause, cause)
    assert sorted(m.values()) == sorted(cause) and all(k != v for k, v in m.items())  # still a derangement
    assert ok and all(cause[k] != cause[v] for k, v in m.items())


# ---------------------------------------------------------------- 10. grader control: corrected rate on mismatched cases
def test_corrected_rate_is_not_reported_from_mismatched_case_sets_after_a_budget_stop():
    """When the budget stops the control part-way, killer_in_top5 still covers every killed case but the
    false-match rate covers only the cases graded before the stop (the first cards in sort order).
    corrected_killer_in_top5 = hit - false-match is then a difference between two different sets of
    cases, reported as a number."""
    import tests.test_v010 as v
    d = tmp(); out, kl, notes, mp = v._calibration(d)
    s = gc.grader_control(out, notes, id_map=mp, base_rates_csv=kl, budget=0.015, out=os.path.join(d, "gc"),
                          provider_factory=lambda: ReplayProvider(lambda m, s_, u: v.grade_json(True, 1)))
    a = s["arms"]["single"]
    rows = list(csv.DictReader(open(os.path.join(d, "gc", "grader_control.csv"))))
    killed_all = {r["card_id"] for r in rows if r["run_outcome"] == "killed"}
    killed_graded = {r["card_id"] for r in rows if r["run_outcome"] == "killed" and r["control_hit"] != ""}
    assert s["budget_stopped"] and killed_graded < killed_all  # the setup: a partial control
    assert a["corrected_killer_in_top5"] is None, \
        f"corrected={a['corrected_killer_in_top5']} from hit over {len(killed_all)} killed cases and " \
        f"false-match over {a['cases_controlled']} case(s)"


# ---------------------------------------------------------------- suspected, shown but not counted as defects
def test_cost_cap_holds_when_text_is_denser_than_three_characters_per_token():
    """The cap rests on estimate_tokens = chars / 3. A provider that makes one attempt per call and a prompt
    at 1 token per character (symbols, digits) spends more than the cap."""
    class Dense(ReplayProvider):
        def complete(self, model, system, user, max_tokens, cache=False):
            r = super().complete(model, system, user, max_tokens, cache)
            r["input_tokens"] = len(system) + len(providers.as_text(user))
            return r
    card = ClaimCard("issue-1", "c", "numerical_result", "m", evidence=["#%&" * 333] * 30,
                     prior_work=["#%&" * 333] * 30, data_sources=["#%&" * 333] * 30)
    r = check.run_check(card, Dense(lambda m, s, u: crit()), budget=check.BUDGET["lean"])
    assert r["cost_usd"] <= r["budget_usd"]
