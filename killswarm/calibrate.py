"""P2 calibration runner: every card x arm x repeat, saved under <out>/<card_id>/<arm>-r<k>/.
Never writes to the ledger. Outcomes come from the kill log CSV (killed, cause).

Cards may carry neutral ids (C01, C02, ...) mapped to kill-log case ids by an id map CSV
(card_id,case_id): the mapping is used for outcomes and the leave-one-out pool only; prompts only
ever see the card.

Rows are appended to summary.csv and grades.csv (and saved as row.json in the run folder) as each
run finishes, so an interrupted calibration keeps what it paid for; --resume continues it."""
import csv, hashlib, json, math, os, re, statistics, time
from . import __version__, ledger, panel, providers, score as sc
from .personas import PERSONAS
from .schema import SAFE_ID, load_card

# P2 and amendment P2-A1: more failed runs than this (stopped by the budget, or ending with no
# forecast for any other reason) and the arm is reported incomplete.
MAX_FAILED_PER_ARM = 2
MAX_STOPPED_PER_ARM = MAX_FAILED_PER_ARM  # name used up to v0.0.4
COLUMNS = ["card_id", "case_id", "arm", "repeat", "p_kill", "top_cause", "n_objections", "cost_usd",
           "runtime_min", "budget_stopped", "failed", "failure", "complete", "n_valid_critics", "judge_fallback",
           "degraded", "degraded_reason", "killer_in_top5", "grade_cost_usd"]
GRADE_COLUMNS = ["card_id", "case_id", "arm", "repeat", "true_cause", "grader_basis", "status", "hit",
                 "matched_index", "matched_cause", "matched_objection", "reason", "grader_model", "grade_cost_usd",
                 "taj_agrees"]
CALL_SECONDS = 20       # --estimate: rough wall time per model call
MAX_NOTE_CHARS = 400    # outcome notes are one line
HALF_BRIER = 0.25       # Brier score of the constant 0.5 forecast (arm half) on every case, killed or held
PROTOCOL_MD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "PROTOCOL.md")
_AMENDMENT = re.compile(r"^#{2,6}\s+Amendment\s+(P\d+-A\d+)\b", re.M)

def protocol_amendments(path=PROTOCOL_MD):
    """Amendment ids (e.g. P2-A1) in the order their headings appear in PROTOCOL.md; None if it is missing."""
    if not path or not os.path.isfile(path):
        return None
    with open(path) as f:
        return list(dict.fromkeys(_AMENDMENT.findall(f.read())))

def protocol_label(path=PROTOCOL_MD):
    """The protocol line in summary.json, listing every amendment heading appended to PROTOCOL.md."""
    ids = protocol_amendments(path)
    if ids is None:
        which = "amendments unknown: PROTOCOL.md not found"
    else:
        which = ("amendments " + ", ".join(ids)) if ids else "no amendments"
    return f"P2 with {which} (exploratory, n = number of cases; nothing here is a significance claim)"

# ---------------------------------------------------------------- killer in top 5 (P2 measure 3)

GRADER_SYSTEM = (
    "ROLE: GRADER. A research claim was killed (withdrawn, corrected or shown not new). You are told the claim "
    "as it was logged, the real cause category of its death with a one-line description, when available a "
    "one-line note on what specifically killed it, and a numbered list of up to five objections that were "
    "raised before the outcome was known. Decide whether any objection names that real cause: its substance "
    "must point at this failure. When a note is given, the objection must point at the failure the note "
    "describes, not merely at the same category. Judge the text, not only its cause label: a matching label on "
    "text about something else is not a hit; text that describes this failure under another label is a hit.\n\n"
    "Return ONLY one JSON object, no prose, no code fences, with exactly this shape:\n"
    '{"hit": <true or false>, "matched_index": <number of the best matching objection, or null when hit is false>, '
    '"reason": "<one sentence>"}')

def grader_prompt(true_cause, objections, claim=None, note=None):
    """What the grader sees: the claim as logged in the kill log, the true cause and its description,
    the case's one-line outcome note when one was given, and the top 5 objections (text and cause only).
    Never the arm, the claim id or the card."""
    lines = []
    if claim:
        lines.append(f"CLAIM AS LOGGED: {claim}")
    lines.append(f"REAL CAUSE OF DEATH: {true_cause}: {ledger.CAUSE_DESCRIPTIONS[true_cause]}")
    if note:
        lines.append(f"WHAT ACTUALLY KILLED IT: {note}")
    lines += ["", "OBJECTIONS"]
    lines += [f"{i}. [{o['cause']}] {o['text']}" for i, o in enumerate(objections, 1)]
    return "\n".join(lines)

def validate_grade(obj, n):
    """(clean grade or None, errors). matched_index is 1-based; it must be an objection number when
    hit is true and null when hit is false."""
    errors = []
    if not isinstance(obj, dict):
        return None, ["top level must be a JSON object"]
    extra = sorted(set(obj) - {"hit", "matched_index", "reason"})
    if extra:
        errors.append(f"unknown fields: {extra}")
    hit, idx, reason = obj.get("hit"), obj.get("matched_index"), obj.get("reason")
    if not isinstance(hit, bool):
        errors.append("hit must be true or false")
    elif hit and (isinstance(idx, bool) or not isinstance(idx, int) or not 1 <= idx <= n):
        errors.append(f"matched_index must be an integer from 1 to {n} when hit is true")
    elif not hit and idx is not None:
        errors.append("matched_index must be null when hit is false")
    if not isinstance(reason, str) or not reason.strip():
        errors.append("reason must be a non-empty string")
    if errors:
        return None, errors
    return {"hit": hit, "matched_index": idx, "reason": reason.strip()}, []

def grade_killer_in_top5(report, true_cause, provider, model="claude-opus-5-5", budget=1.0, claim=None, note=None,
                         max_tokens=None, tag="grader"):
    """P2 measure 3. One grader call (plus at most one repair) on the report's top 5 ranked objections.

    budget: a USD cap for this grading alone, or a panel._Run to charge (the same hard cap rules: worst
    case x the provider's max_attempts is reserved before each call). When a _Run is given, provider must
    be its provider. claim: the claim as logged in the kill log; note: the case's one-line outcome note
    (amendment P2-A3); both optional. Returns {"hit": bool, "matched_index": int | None (1-based),
    "reason": str}, or None when the call was refused by the budget or the output was still invalid after
    one repair (see the _Run's log). No objections: a miss, with no call. max_tokens: the grader's output
    room (default panel.MAX_TOKENS["grader"]); tag: the label of its calls in the _Run's log."""
    if true_cause not in ledger.CAUSES:
        raise ValueError(f"true_cause must be one of {ledger.CAUSES}")
    if isinstance(budget, panel._Run):
        if provider is not None and provider is not budget.provider:
            raise ValueError("provider must be the provider of the budget being charged")
        run = budget
    else:
        if isinstance(budget, bool) or not isinstance(budget, (int, float)) or not math.isfinite(budget) or budget <= 0:
            raise ValueError("budget must be a finite number greater than 0, or a panel._Run")
        run = panel._Run(provider, budget)
    objs = report["objections"][:5]
    if not objs:
        return {"hit": False, "matched_index": None, "reason": "no ranked objections"}
    grade, _ = run.validated("grader", model, GRADER_SYSTEM, grader_prompt(true_cause, objs, claim, note), tag,
                             lambda o: validate_grade(o, len(objs)),
                             max_tokens=max_tokens or panel.MAX_TOKENS["grader"])
    return grade

# ---------------------------------------------------------------- inputs

def _mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None

_top = sc.top_cause  # a tie at the top is no single top cause, and scores a miss

def _sha256(path):
    if not path:
        return None
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def load_id_map(path):
    """CSV with columns card_id,case_id -> {card_id: case_id}. Both columns must be unique."""
    if not os.path.isfile(path):
        raise ValueError(f"id map not found: {path}")
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        if not rd.fieldnames or not {"card_id", "case_id"} <= set(rd.fieldnames):
            raise ValueError(f"id map {path} needs the columns card_id,case_id")
        out, cases = {}, set()
        for i, r in enumerate(rd, start=2):
            cid, case = (r["card_id"] or "").strip(), (r["case_id"] or "").strip()
            if not SAFE_ID.fullmatch(cid) or not case:
                raise ValueError(f"id map {path} line {i}: bad card_id {cid!r} or empty case_id")
            if cid in out:
                raise ValueError(f"id map {path}: card_id {cid} appears twice")
            if case in cases:
                raise ValueError(f"id map {path}: case_id {case} is mapped twice")
            out[cid] = case; cases.add(case)
    return out

def load_outcome_notes(path, outcomes):
    """CSV with columns case_id,note -> {case_id: note}. Amendment P2-A3: one line per killed case,
    written before any run, shown to the grader only (never to critics or the judge). Every case_id
    must be a killed case in the kill log, at most once, with a non-empty one-line note."""
    if not os.path.isfile(path):
        raise ValueError(f"outcome notes not found: {path}")
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        if not rd.fieldnames or not {"case_id", "note"} <= set(rd.fieldnames):
            raise ValueError(f"outcome notes {path} need the columns case_id,note")
        notes = {}
        for i, r in enumerate(rd, start=2):
            case, note = (r["case_id"] or "").strip(), (r["note"] or "").strip()
            where = f"outcome notes {path} line {i}"
            if case not in outcomes:
                raise ValueError(f"{where}: {case!r} is not a case_id in the kill log")
            if not outcomes[case]["killed"]:
                raise ValueError(f"{where}: case {case} was not killed; notes are for killed cases only")
            if case in notes:
                raise ValueError(f"outcome notes {path}: case_id {case} appears twice")
            if not note or "\n" in note or "\r" in note or len(note) > MAX_NOTE_CHARS:
                raise ValueError(f"{where}: the note must be one non-empty line of at most {MAX_NOTE_CHARS} characters")
            notes[case] = note
    return notes

def _load_cards(cards_dir):
    if not os.path.isdir(cards_dir):
        raise ValueError(f"cards folder not found: {cards_dir}")
    cards, seen = [], {}
    for f in sorted(f for f in os.listdir(cards_dir) if f.endswith(".json")):
        c = load_card(os.path.join(cards_dir, f))
        if c.claim_id in seen:
            raise ValueError(f"duplicate claim_id {c.claim_id} in {seen[c.claim_id]} and {f}")
        seen[c.claim_id] = f
        cards.append(c)
    return cards

def _failure(r):
    errs = [f"{d['critic']}: {'; '.join(d['errors'])}" for d in r["critics_dropped"]]
    return "no valid critic output" + (" (" + " | ".join(errs) + ")" if errs else "")

def _prepare(cards_dir, arms, repeats, budget, total_budget, base_rates_csv, id_map, outcome_notes, allow_partial):
    """Validate every input before anything is run or estimated."""
    for name, v in (("--budget", budget), ("--total-budget", total_budget)):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            raise ValueError(f"{name} must be a finite number greater than 0")
    if isinstance(repeats, bool) or not isinstance(repeats, int) or repeats < 1:
        raise ValueError("--repeats must be a whole number of at least 1")
    bad = [a for a in arms if a not in panel.ARMS]
    if bad or not arms or len(set(arms)) != len(arms):
        raise ValueError(f"--arms must be a comma list without repeats from {panel.ARMS}")
    if not os.path.exists(base_rates_csv):
        raise ValueError(f"outcomes file not found: {base_rates_csv}")
    seed = sc.load_seed(base_rates_csv)
    outcomes = {}
    for r in seed:
        if r["case_id"] in outcomes:
            raise ValueError(f"case_id {r['case_id']} appears twice in {base_rates_csv}")
        outcomes[r["case_id"]] = r
    with open(base_rates_csv, newline="") as f:  # the claim as logged, for the grader only
        claims = {(r.get("case_id") or ""): (r.get("claim") or "").strip() for r in csv.DictReader(f)}
    mapping = load_id_map(id_map) if id_map else None
    all_cards = _load_cards(cards_dir)
    cards, skipped = [], []
    for c in all_cards:
        if mapping is not None:
            if c.claim_id not in mapping:
                raise ValueError(f"card {c.claim_id} has no mapping in {id_map}")
            case = mapping[c.claim_id]
            if case not in outcomes:
                raise ValueError(f"card {c.claim_id} maps to {case}, which is not a case_id in {base_rates_csv}")
        elif c.claim_id in outcomes:
            case = c.claim_id
        else:
            skipped.append(c.claim_id); continue
        o = outcomes[case]
        if o["claim_type"] != c.claim_type:
            raise ValueError(f"card {c.claim_id} has claim_type {c.claim_type!r} but case {case} is "
                             f"{o['claim_type']!r} in {base_rates_csv}")
        if o["killed"] and o["cause"] not in ledger.CAUSES:
            raise ValueError(f"case {case} is killed but its cause {o['cause']!r} is not one of {ledger.CAUSES}")
        cards.append((c, case))
    if mapping is not None and len(all_cards) != len(mapping) and not allow_partial:
        raise ValueError(f"{len(all_cards)} cards in {cards_dir} but {len(mapping)} rows in {id_map} "
                         f"(unused: {', '.join(sorted(set(mapping) - {c.claim_id for c in all_cards}))}); "
                         "use --allow-partial to run a subset")
    if not cards:
        raise ValueError(f"no cards in {cards_dir} match a case_id in {base_rates_csv}")
    notes = load_outcome_notes(outcome_notes, outcomes) if outcome_notes else None
    if notes is not None:
        lacking = sorted({case for _, case in cards if outcomes[case]["killed"] and case not in notes})
        if lacking:
            raise ValueError(f"outcome notes {outcome_notes} have no note for killed case(s): {', '.join(lacking)}")
    return {"seed": seed, "outcomes": outcomes, "claims": claims, "mapping": mapping, "cards": cards,
            "skipped": skipped, "notes": notes,
            "pools": {case: sc.loo_pool(seed, case) for _, case in cards},  # leave-one-out by CASE id
            "case_of": {c.claim_id: case for c, case in cards}}

# ---------------------------------------------------------------- estimate (no calls)

def _call_cost(model, in_tok, out_tok, repair):
    """(nominal USD, worst USD with one repair) for one validated call, one attempt each. The repair
    prompt repeats the input plus the whole previous reply, and may get twice the output room."""
    first = providers.cost(model, in_tok, out_tok)
    rep_out = min(2 * out_tok, panel.MAX_REPAIR_TOKENS)
    return first, first + (providers.cost(model, in_tok + out_tok + 200, rep_out) if repair else 0.0)

def estimate_plan(P, arms, repeats, budget, total_budget, critic_model, judge_model, grade, grader_model, max_tokens=None):
    """Planned calls, worst-case cost and rough minutes, without any call. Upper bounds: every reply at
    max_tokens, the judge reading 8 full-length critiques, one repair per call; each run capped at the
    per-run budget and everything at the total budget, as the runner enforces."""
    tok = providers.estimate_tokens
    mt = panel.check_max_tokens(max_tokens)
    n = len(PERSONAS)
    by_arm, calls, calls_max, nominal_usd, worst_capped, worst_uncapped = {}, 0, 0, 0.0, 0.0, 0.0
    for arm in arms:
        a = {"runs": 0, "calls": 0, "calls_max": 0, "worst_case_usd_uncapped": 0.0, "worst_case_usd": 0.0}
        for card, case in P["cards"]:
            user = panel.user_prompt(card, sc.pool_counts(P["pools"][case], card.claim_type))
            c_n = c_max = 0; usd = worst = 0.0
            if arm == "single":
                usd, worst = _call_cost(judge_model, tok(panel.NEUTRAL_SYSTEM) + tok(user), mt["single"], True)
                c_n, c_max = 1, 2
            elif arm not in panel.NO_CALL_ARMS:
                cm = panel.ARM_CRITIC_MODEL.get(arm, critic_model)
                systems = ([panel.persona_system(p) for p in PERSONAS] if arm in panel.PERSONA_ARMS
                           else [panel.NEUTRAL_SYSTEM] * n)
                for system in systems:
                    u, w = _call_cost(cm, tok(system) + tok(user), mt["critic"], True)
                    usd += u; worst += w
                u, w = _call_cost(judge_model, tok(panel.JUDGE_SYSTEM) + tok(user) + n * mt["critic"], mt["judge"], True)
                usd += u; worst += w
                c_n, c_max = n + 1, 2 * (n + 1)
            if grade and arm not in panel.NO_CALL_ARMS and P["outcomes"][case]["killed"]:
                note = (P["notes"] or {}).get(case, "")
                g_in = tok(GRADER_SYSTEM) + tok(P["claims"].get(case, "")) + tok(note) + 5 * 1000 + 100
                u, w = _call_cost(grader_model, g_in, mt["grader"], True)
                usd += u; worst += w; c_n += 1; c_max += 2
            a["runs"] += repeats; a["calls"] += c_n * repeats; a["calls_max"] += c_max * repeats
            a["worst_case_usd_uncapped"] += worst * repeats
            a["worst_case_usd"] += min(worst, budget) * repeats
            nominal_usd += usd * repeats
        calls += a["calls"]; calls_max += a["calls_max"]
        worst_uncapped += a["worst_case_usd_uncapped"]; worst_capped += a["worst_case_usd"]
        a["worst_case_usd_uncapped"] = round(a["worst_case_usd_uncapped"], 4)
        a["worst_case_usd"] = round(a["worst_case_usd"], 4)
        by_arm[arm] = a
    return {"estimate": True, "cards": len(P["cards"]), "arms": list(arms), "repeats": repeats,
            "runs_planned": sum(a["runs"] for a in by_arm.values()), "calls_planned": calls,
            "calls_max_with_repairs": calls_max,
            "cost_usd_if_every_reply_hits_max_tokens_no_repairs": round(nominal_usd, 4),
            "worst_case_usd_uncapped": round(worst_uncapped, 4),
            "worst_case_usd": round(min(worst_capped, total_budget), 4),
            "per_run_budget_usd": budget, "total_budget_usd": total_budget,
            "rough_minutes": round(calls * CALL_SECONDS / 60, 1),
            "rough_minutes_max": round(calls_max * CALL_SECONDS / 60, 1),
            "grading": bool(grade), "by_arm": by_arm,
            "max_tokens": mt,
            "assumptions": (f"{CALL_SECONDS} s per call, sequential; every reply at max_tokens (critic {mt['critic']}, "
                            f"single {mt['single']}, judge {mt['judge']}, grader {mt['grader']}), uncached prices; the "
                            "judge reads 8 full critiques; at most one repair per call; worst_case_usd "
                            "caps each run at the per-run budget and the sum at the total budget (the runner's hard caps); "
                            "retries of failed attempts are inside those caps")}

# ---------------------------------------------------------------- runner

def _config(P, arms, repeats, budget, total_budget, dry_run, critic_model, judge_model, grade, grader_model,
            base_rates_csv, id_map, outcome_notes, max_tokens=None):
    """What must match for --resume to continue a calibration."""
    return {"killswarm": __version__, "cards": [[c.claim_id, case] for c, case in P["cards"]], "arms": list(arms),
            "repeats": repeats, "budget": budget, "total_budget": total_budget, "dry_run": bool(dry_run),
            "critic_model": critic_model, "judge_model": judge_model, "grade": bool(grade),
            "grader_model": grader_model if grade else None,
            "card_sha256": {c.claim_id: hashlib.sha256(json.dumps(c.to_dict(), sort_keys=True).encode()).hexdigest()
                            for c, _ in P["cards"]},
            "base_rates_sha256": _sha256(base_rates_csv), "id_map_sha256": _sha256(id_map),
            "outcome_notes_sha256": _sha256(outcome_notes), "max_tokens": panel.check_max_tokens(max_tokens)}

def _start_out(out, config, resume):
    path = os.path.join(out, "run_config.json")
    if resume:
        if not os.path.isfile(path):
            raise ValueError(f"--resume: {out} has no run_config.json to resume")
        with open(path) as f:
            old = json.load(f)
        diff = sorted(k for k in set(old) | set(config) if old.get(k) != config.get(k))
        if diff:
            raise ValueError(f"--resume: settings differ from the saved calibration in {out}: {', '.join(diff)}")
        return
    if os.path.exists(path) or os.path.exists(os.path.join(out, "summary.csv")):
        raise ValueError(f"{out} already holds a calibration; use --resume to continue it, or choose a new --out")
    os.makedirs(out, exist_ok=True)
    with open(path, "w") as f:
        json.dump(config, f, indent=1)

def _append(path, columns, row):
    with open(path, "a", newline="") as f:
        csv.DictWriter(f, fieldnames=columns, restval="").writerow(row)
        f.flush()
        os.fsync(f.fileno())

def _write_header(path, columns, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, restval=""); w.writeheader(); w.writerows(rows)

def _row(card, case, arm, k, r, runtime_min, model_arm):
    failed = not r["budget_stopped"] and r["p_kill"] is None
    return {"card_id": card.claim_id, "case_id": case, "arm": arm, "repeat": k, "p_kill": r["p_kill"],
            "top_cause": _top(r["cause_probs"]), "n_objections": len(r["objections"]),
            "cost_usd": round(r["cost_usd"], 6), "runtime_min": None if runtime_min is None else round(runtime_min, 4),
            "budget_stopped": r["budget_stopped"], "failed": failed, "failure": _failure(r) if failed else "",
            "complete": r["complete"], "n_valid_critics": r["critics_valid"] if model_arm else None,
            "judge_fallback": bool(r.get("judge_fallback")), "degraded": bool(r.get("degraded")),
            "degraded_reason": r.get("degraded_reason") or "", "killer_in_top5": None, "grade_cost_usd": 0.0}

def calibrate(cards_dir, arms, repeats, budget, total_budget, out, dry_run=False,
              base_rates_csv="data/kill_log.csv", critic_model="claude-haiku-5-5",
              judge_model="claude-opus-5-5", provider_factory=None, id_map=None, grade=None,
              grader_model="claude-opus-5-5", grader_factory=None, outcome_notes=None, resume=False,
              allow_partial=False, estimate=False, max_tokens=None):
    """grade: killer-in-top-5 grading of killed cases (None = on for live runs, off for dry runs).
    In a dry run grading needs a replay grader (grader_factory returning a ReplayProvider; the CLI
    uses the built-in canned one); a live grader uses the run provider unless grader_factory is given.

    outcome_notes: CSV case_id,note (P2-A3), shown to the grader only. resume: skip every run whose
    report.json exists in <out> and carry its saved cost forward (settings must match run_config.json).
    allow_partial: run even when the id map has rows for cards that are not in the folder.
    estimate: return planned calls, worst-case cost and rough minutes; nothing is run or written.
    max_tokens: per-role overrides of panel.MAX_TOKENS (critic, single, judge, grader).

    An authentication, permission or not-found API error (wrong key or model id) stops the whole
    calibration at once: RuntimeError, with every finished run already saved."""
    P = _prepare(cards_dir, arms, repeats, budget, total_budget, base_rates_csv, id_map, outcome_notes, allow_partial)
    outcomes, cards, notes, case_of, pools = P["outcomes"], P["cards"], P["notes"], P["case_of"], P["pools"]
    mt = panel.check_max_tokens(max_tokens)
    model_arms = [a for a in arms if a not in panel.NO_CALL_ARMS]
    grade = (not dry_run) if grade is None else bool(grade)
    grade = grade and bool(model_arms)
    if estimate:
        return estimate_plan(P, arms, repeats, budget, total_budget, critic_model, judge_model, grade, grader_model, mt)
    basis = ("note" if notes is not None else "category") if grade else None

    prov = None
    def provider():
        nonlocal prov
        if prov is None or dry_run:  # dry-run: fresh canned provider per run
            prov = (provider_factory or (providers.dry_run_provider if dry_run else providers.AnthropicProvider))()
        return prov
    def grader():
        if grader_factory:
            g = grader_factory()
        else:
            g = providers.dry_run_provider() if dry_run else provider()
        if dry_run and not isinstance(g, providers.ReplayProvider):
            raise ValueError("in a dry run the grader must be a replay grader (no real calls)")
        return g
    if model_arms and not dry_run:
        provider()  # fail now (missing package or key), before any run
    if grade and grader_factory:
        grader()  # same for a separate grader

    _start_out(out, _config(P, arms, repeats, budget, total_budget, dry_run, critic_model, judge_model, grade,
                            grader_model, base_rates_csv, id_map, outcome_notes, mt), resume)
    sum_csv, grades_csv = os.path.join(out, "summary.csv"), os.path.join(out, "grades.csv")
    plan = [(c, case, a, k) for c, case in cards for a in arms for k in range(1, repeats + 1)]
    run_dir = lambda c, a, k: os.path.join(out, c.claim_id, f"{a}-r{k}")

    rows, grades, spent, total_stop, not_run = [], [], 0.0, False, 0
    pending_grades = []  # resumed runs whose report exists but whose grading never finished
    if resume:
        for card, case, arm, k in plan:
            d = run_dir(card, arm, k)
            if not os.path.isfile(os.path.join(d, "report.json")):
                continue
            if os.path.isfile(os.path.join(d, "row.json")):
                with open(os.path.join(d, "row.json")) as f:
                    saved = json.load(f)
                rows.append(saved["row"])
                if saved.get("grade"):
                    grades.append(saved["grade"])
            else:  # interrupted after the panel run, before its row was saved: rebuild it, grade it below
                with open(os.path.join(d, "report.json")) as f:
                    r = json.load(f)
                pending_grades.append((card, case, arm, k, r, _row(card, case, arm, k, r, None, arm not in panel.NO_CALL_ARMS)))
        spent = sum(r["cost_usd"] + r["grade_cost_usd"] for r in rows) + sum(p[5]["cost_usd"] for p in pending_grades)
        total_stop = spent >= total_budget
    _write_header(sum_csv, COLUMNS, rows)
    if grade:
        _write_header(grades_csv, GRADE_COLUMNS, grades)
    done = {(r["card_id"], r["arm"], r["repeat"]) for r in rows} | {(p[0].claim_id, p[2], p[3]) for p in pending_grades}

    def grade_run(card, case, arm, k, r, row):
        """Killer-in-top-5 for one finished run, charged to the same per-run and total caps."""
        nonlocal spent, total_stop
        o = outcomes[case]
        if not (grade and arm not in panel.NO_CALL_ARMS and o["killed"] and r["complete"] and r["p_kill"] is not None):
            return None
        g_row = {"card_id": card.claim_id, "case_id": case, "arm": arm, "repeat": k, "true_cause": o["cause"],
                 "grader_basis": basis, "grader_model": grader_model, "taj_agrees": ""}
        claim, note = P["claims"].get(case) or None, (notes or {}).get(case)
        run_left, total_left = budget - r["cost_usd"], total_budget - spent
        if not r["objections"]:
            g = grade_killer_in_top5(r, o["cause"], None, grader_model, budget)  # no call is made
            g_row.update(status="no ranked objections (miss, no call)", grade_cost_usd=0.0)
        elif min(run_left, total_left) <= 0:
            g = None
            g_row.update(status="not graded: no budget left", grade_cost_usd=0.0)
            total_stop = total_stop or total_left < run_left
        else:
            gp = grader()
            grun = panel._Run(gp, min(run_left, total_left))
            try:
                g = grade_killer_in_top5(r, o["cause"], gp, grader_model, grun, claim=claim, note=note,
                                         max_tokens=mt["grader"])
            finally:  # prompts and raw replies, for checking every match by hand
                spent += grun.spent
                with open(os.path.join(run_dir(card, arm, k), "grader_calls.jsonl"), "w") as f:
                    for rec in grun.log:
                        f.write(json.dumps(rec) + "\n")
            row["grade_cost_usd"] = round(grun.spent, 6)
            if grun.stopped and total_left < run_left:
                total_stop = True
            status = ("graded" if g else "not graded: stopped by the budget" if grun.stopped
                      else "not graded: grader output invalid after one repair")
            g_row.update(status=status, grade_cost_usd=round(grun.spent, 6))
        if g:
            row["killer_in_top5"] = g["hit"]
            m = r["objections"][g["matched_index"] - 1] if g["matched_index"] else None
            g_row.update(hit=g["hit"], matched_index=g["matched_index"], reason=g["reason"],
                         matched_cause=m["cause"] if m else "", matched_objection=m["text"] if m else "")
        return g_row

    def finish(card, arm, k, row, g_row):
        with open(os.path.join(run_dir(card, arm, k), "row.json"), "w") as f:
            json.dump({"row": row, "grade": g_row}, f, indent=1)
        _append(sum_csv, COLUMNS, row)
        if g_row:
            grades.append(g_row)
            _append(grades_csv, GRADE_COLUMNS, g_row)

    aborted = None
    try:
        for card, case, arm, k, r, row in pending_grades:
            g_row = grade_run(card, case, arm, k, r, row)
            rows.append(row)
            finish(card, arm, k, row, g_row)
        for card, case, arm, k in plan:
            if (card.claim_id, arm, k) in done:
                continue
            model_arm = arm not in panel.NO_CALL_ARMS
            remaining = total_budget - spent
            if model_arm and (total_stop or remaining <= 0):
                total_stop = True
                not_run += 1
                continue
            cap = min(budget, remaining) if model_arm else budget
            t0 = time.monotonic()
            r = panel.run_kill(card, provider() if model_arm else None, critic_model, judge_model, budget_usd=cap,
                               out_dir=run_dir(card, arm, k), arm=arm, base_pool=pools[case], max_tokens=mt)
            spent += r["cost_usd"]
            if r["budget_stopped"] and remaining < budget:  # the total cap was the binding one
                total_stop = True
            row = _row(card, case, arm, k, r, (time.monotonic() - t0) / 60, model_arm)
            g_row = grade_run(card, case, arm, k, r, row)
            rows.append(row)  # after grading: an aborted grading leaves the run to --resume, in no output file
            finish(card, arm, k, row, g_row)
    except providers.FatalProviderError as e:
        aborted = " ".join(f"HTTP {e.status}: {e}".split())  # one line
    summary = _summarise(rows, outcomes, case_of, arms, plan, total_budget, budget, spent, total_stop, not_run, dry_run)
    if grade:
        summary["killer_in_top5"] = (
            f"graded by {grader_model}, which sees the claim as logged, the true cause and its description"
            + (", and the case's one-line outcome note" if basis == "note" else
               " (grader_basis 'category': no outcome notes were given, so a hit means the objection names the "
               "right kind of failure for this claim, not necessarily the specific failure that killed it)")
            + ", and the top 5 objections (never the arm, claim id or card); prompts and replies are in each run's "
            "grader_calls.jsonl; Taj checks every match in grades.csv"
            + (" -- DRY RUN: canned replay grades, meaningless" if dry_run else ""))
    else:
        summary["killer_in_top5"] = "not computed (grading off: --no-grade, a dry run without a replay grader, or no model arm)"
    summary["grader_basis"] = basis
    summary["outcome_notes"] = outcome_notes
    summary["outcome_notes_sha256"] = _sha256(outcome_notes)
    summary["cards_without_outcome"] = P["skipped"]
    summary["id_map"] = id_map
    summary["id_map_unused"] = sorted(set(P["mapping"]) - set(case_of)) if P["mapping"] else []
    summary["resumed"] = bool(resume)
    summary["aborted"] = aborted
    summary["out"] = out
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    if aborted:
        raise RuntimeError(f"aborted, the API refused the key or model ({aborted}); finished runs are saved in {out}; "
                           "fix the key or model id and rerun with --resume")
    return summary

def _summarise(rows, outcomes, case_of, arms, plan, total_budget, budget, spent, total_stop, not_run, dry_run):
    """Per arm: mean over repeats per case, then over cases. Cases are keyed by card id."""
    outcome = lambda cid: outcomes[case_of[cid]]
    scored = lambda r: r["complete"] and r["p_kill"] is not None
    def per_case(arm):
        per = {}
        for r in rows:
            if r["arm"] == arm and scored(r):
                per.setdefault(r["card_id"], []).append(r)
        return per
    brier_of = lambda rs, o: _mean((r["p_kill"] - (1.0 if o["killed"] else 0.0)) ** 2 for r in rs)
    base_b = ({cid: brier_of(rs, outcome(cid)) for cid, rs in per_case("base").items()} if "base" in arms else {})
    planned_cases = list(dict.fromkeys(c.claim_id for c, _, _, _ in plan))
    arms_out = {}
    for arm in arms:
        mine = [r for r in rows if r["arm"] == arm]
        stopped = sum(r["budget_stopped"] for r in mine)
        failed_other = sum(r["failed"] for r in mine)
        # P2-A3: scored runs whose judge fell back or whose panel was degraded count toward the same rule
        flawed = [r for r in mine if scored(r) and (r.get("judge_fallback") or r.get("degraded"))]
        n_not_run = sum(1 for _, _, a, _ in plan if a == arm) - len(mine)
        per = per_case(arm)
        b = {cid: brier_of(rs, outcome(cid)) for cid, rs in per.items()}
        missing = [cid for cid in planned_cases if cid not in per]
        reasons = []
        n_bad = stopped + failed_other + len(flawed)
        if n_bad > MAX_FAILED_PER_ARM:
            reasons.append(f"{n_bad} runs failed or flawed ({stopped} stopped by the budget, {failed_other} failed "
                           f"for other reasons, {len(flawed)} scored with a judge fallback or a degraded panel); "
                           f"more than {MAX_FAILED_PER_ARM}")
        if n_not_run:
            reasons.append(f"{n_not_run} planned runs not made (total budget reached, or the calibration was aborted)")
        if missing:
            reasons.append("no scored run for case(s) " + ", ".join(missing))
        out = {"runs": len(mine), "runs_stopped_by_budget": stopped, "runs_failed_other": failed_other,
               "runs_failed": stopped + failed_other, "runs_not_run": n_not_run,
               "failures": [f"{r['card_id']} r{r['repeat']}: {r['failure']}" for r in mine if r["failed"]],
               "runs_judge_fallback": sum(bool(r.get("judge_fallback")) for r in mine),
               "runs_degraded": sum(bool(r.get("degraded")) for r in mine),
               "runs_scored_flawed": len(flawed),
               "flawed": [f"{r['card_id']} r{r['repeat']}: "
                          + "; ".join(x for x in ("judge fallback (mechanical merge)" if r.get("judge_fallback") else "",
                                                  r.get("degraded_reason") or "") if x) for r in flawed],
               "mean_valid_critics": _mean(r["n_valid_critics"] for r in mine if r.get("n_valid_critics") is not None),
               "runs_scored": sum(len(v) for v in per.values()),
               "n_cases_planned": len(planned_cases), "n_cases": len(b), "cases_scored": len(b),
               "cases_missing": missing, "incomplete": bool(reasons),
               "incomplete_reason": "; ".join(reasons) or None,
               "cost_usd": round(sum(r["cost_usd"] for r in mine), 6),
               "grade_cost_usd": round(sum(r["grade_cost_usd"] for r in mine), 6),
               "mean_cost_usd_per_run": _mean(r["cost_usd"] for r in mine),
               "mean_runtime_min": _mean(r["runtime_min"] for r in mine if r["runtime_min"] is not None),
               "total_runtime_min": round(sum(r["runtime_min"] or 0 for r in mine), 4),
               "brier": _mean(b.values())}
        if arm == "base":
            out["n_cases_common_with_base"] = len(b)
            out["skill_vs_base"] = 0.0 if b else None
        elif base_b:
            common = [c for c in b if c in base_b]  # skill only on cases scored by both this arm and base
            bb = _mean(base_b[c] for c in common)
            out["n_cases_common_with_base"] = len(common)
            out["brier_same_cases_as_base"] = _mean(b[c] for c in common)
            out["brier_base_same_cases"] = bb
            out["skill_vs_base"] = (1 - out["brier_same_cases_as_base"] / bb) if common and bb else None
        # the coin flip: half's Brier is 0.25 on every case, so this needs no half run and uses all scored cases
        out["brier_half"] = HALF_BRIER if b else None
        out["skill_vs_half"] = (1 - out["brier"] / HALF_BRIER) if b else None
        killed = {cid: rs for cid, rs in per.items() if outcome(cid)["killed"]}
        out["cause_hit_rate_killed"] = _mean(
            _mean(float(r["top_cause"] is not None and r["top_cause"] == outcome(cid)["cause"]) for r in rs)
            for cid, rs in killed.items())
        out["killed_cases_scored"] = len(killed)
        graded = {cid: [r for r in rs if r["killer_in_top5"] is not None] for cid, rs in killed.items()}
        graded = {cid: rs for cid, rs in graded.items() if rs}
        out["killer_in_top5"] = (None if arm in panel.NO_CALL_ARMS else
                                 _mean(_mean(float(r["killer_in_top5"]) for r in rs) for rs in graded.values()))
        out["killed_cases_graded"] = len(graded)
        out["killed_runs_not_graded"] = sum(1 for rs in killed.values() for r in rs if r["killer_in_top5"] is None)
        held = {cid: rs for cid, rs in per.items() if not outcome(cid)["killed"]}
        out["held_cases_scored"] = len(held)
        out["false_kills_cases_mean_p_above_0.5"] = sum(_mean(r["p_kill"] for r in rs) > 0.5 for rs in held.values())
        out["false_kill_runs_p_above_0.5"] = sum(r["p_kill"] > 0.5 for rs in held.values() for r in rs)
        # P2-A3: spread across repeats only where a case has at least 2 scored repeats (one run has no spread)
        multi = [rs for rs in per.values() if len(rs) >= 2]
        out["mean_p_kill"] = _mean(r["p_kill"] for rs in per.values() for r in rs)
        out["n_cases_for_stability"] = len(multi)
        out["mean_sd_across_repeats"] = _mean(statistics.pstdev([r["p_kill"] for r in rs]) for rs in multi)
        out["mean_range_across_repeats"] = _mean(max(r["p_kill"] for r in rs) - min(r["p_kill"] for r in rs)
                                                 for rs in multi)
        arms_out[arm] = out
    return {"protocol": protocol_label(),
            "dry_run": dry_run, "arms": arms_out, "runs_done": len(rows), "runs_not_run": not_run,
            "per_run_budget_usd": budget, "total_budget_usd": total_budget,
            "total_cost_usd": round(spent, 6), "total_budget_stopped": total_stop,
            "note": ("DRY RUN: canned responses, scores are meaningless" if dry_run else None)}
