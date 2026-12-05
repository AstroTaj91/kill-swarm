"""P2 calibration runner: every card x arm x repeat, saved under <out>/<card_id>/<arm>-r<k>/.
Never writes to the ledger. Outcomes come from the kill log CSV (killed, cause).

Cards may carry neutral ids (C01, C02, ...) mapped to kill-log case ids by an id map CSV
(card_id,case_id): the mapping is used for outcomes and the leave-one-out pool only; prompts only
ever see the card."""
import csv, json, math, os, statistics, time
from . import ledger, panel, providers, score as sc
from .schema import SAFE_ID, load_card

# P2 and amendment P2-A1: more failed runs than this (stopped by the budget, or ending with no
# forecast for any other reason) and the arm is reported incomplete.
MAX_FAILED_PER_ARM = 2
MAX_STOPPED_PER_ARM = MAX_FAILED_PER_ARM  # name used up to v0.0.4
COLUMNS = ["card_id", "case_id", "arm", "repeat", "p_kill", "top_cause", "n_objections", "cost_usd",
           "runtime_min", "budget_stopped", "failed", "failure", "complete", "killer_in_top5", "grade_cost_usd"]
GRADE_COLUMNS = ["card_id", "case_id", "arm", "repeat", "true_cause", "status", "hit", "matched_index",
                 "matched_cause", "matched_objection", "reason", "grader_model", "grade_cost_usd", "taj_agrees"]

# ---------------------------------------------------------------- killer in top 5 (P2 measure 3)

GRADER_SYSTEM = (
    "ROLE: GRADER. A research claim was killed (withdrawn, corrected or shown not new). You are told the real "
    "cause category of its death, with a one-line description, and a numbered list of up to five objections "
    "that were raised before the outcome was known. Decide whether any objection names that real cause: its "
    "substance must point at this kind of failure. Judge the text, not only its cause label: a matching label on "
    "text about something else is not a hit; text that describes this failure under another label is a hit.\n\n"
    "Return ONLY one JSON object, no prose, no code fences, with exactly this shape:\n"
    '{"hit": <true or false>, "matched_index": <number of the best matching objection, or null when hit is false>, '
    '"reason": "<one sentence>"}')

def grader_prompt(true_cause, objections):
    """What the grader sees: the true cause and its description, and the top 5 objections (text and
    cause only). Never the arm, the claim id or the card."""
    lines = [f"REAL CAUSE OF DEATH: {true_cause}: {ledger.CAUSE_DESCRIPTIONS[true_cause]}", "", "OBJECTIONS"]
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

def grade_killer_in_top5(report, true_cause, provider, model="claude-opus-5-5", budget=1.0):
    """P2 measure 3. One grader call (plus at most one repair) on the report's top 5 ranked objections.

    budget: a USD cap for this grading alone, or a panel._Run to charge (the same hard cap rules: worst
    case x the provider's max_attempts is reserved before each call). When a _Run is given, provider must
    be its provider. Returns {"hit": bool, "matched_index": int | None (1-based), "reason": str}, or None
    when the call was refused by the budget or the output was still invalid after one repair (see the
    _Run's log). No objections: a miss, with no call."""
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
    grade, _ = run.validated("grader", model, GRADER_SYSTEM, grader_prompt(true_cause, objs), "grader",
                             lambda o: validate_grade(o, len(objs)), max_tokens=1000)
    return grade

# ---------------------------------------------------------------- inputs

def _mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None

_top = sc.top_cause  # a tie at the top is no single top cause, and scores a miss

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

# ---------------------------------------------------------------- runner

def calibrate(cards_dir, arms, repeats, budget, total_budget, out, dry_run=False,
              base_rates_csv="data/kill_log.csv", critic_model="claude-haiku-5-5",
              judge_model="claude-opus-5-5", provider_factory=None, id_map=None, grade=None,
              grader_model="claude-opus-5-5", grader_factory=None):
    """grade: killer-in-top-5 grading of killed cases (None = on for live runs, off for dry runs).
    In a dry run grading needs a replay grader (grader_factory returning a ReplayProvider; the CLI
    uses the built-in canned one); a live grader uses the run provider unless grader_factory is given."""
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
    mapping = load_id_map(id_map) if id_map else None
    cards, skipped = [], []
    for c in _load_cards(cards_dir):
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
    if not cards:
        raise ValueError(f"no cards in {cards_dir} match a case_id in {base_rates_csv}")
    pools = {case: sc.loo_pool(seed, case) for _, case in cards}  # leave-one-out by CASE id, never card id
    case_of = {c.claim_id: case for c, case in cards}
    model_arms = [a for a in arms if a != "base"]
    grade = (not dry_run) if grade is None else bool(grade)
    grade = grade and bool(model_arms)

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

    rows, grades, spent, total_stop, not_run = [], [], 0.0, False, 0
    plan = [(c, case, a, k) for c, case in cards for a in arms for k in range(1, repeats + 1)]
    for card, case, arm, k in plan:
        model_arm = arm != "base"
        remaining = total_budget - spent
        if model_arm and (total_stop or remaining <= 0):
            total_stop = True
            not_run += 1
            continue
        cap = min(budget, remaining) if model_arm else budget
        t0 = time.monotonic()
        r = panel.run_kill(card, provider() if model_arm else None, critic_model, judge_model, budget_usd=cap,
                           out_dir=os.path.join(out, card.claim_id, f"{arm}-r{k}"), arm=arm, base_pool=pools[case])
        runtime_min = (time.monotonic() - t0) / 60
        spent += r["cost_usd"]
        if r["budget_stopped"] and remaining < budget:  # the total cap was the binding one
            total_stop = True
        failed = not r["budget_stopped"] and r["p_kill"] is None
        row = {"card_id": card.claim_id, "case_id": case, "arm": arm, "repeat": k, "p_kill": r["p_kill"],
               "top_cause": _top(r["cause_probs"]), "n_objections": len(r["objections"]),
               "cost_usd": round(r["cost_usd"], 6), "runtime_min": round(runtime_min, 4),
               "budget_stopped": r["budget_stopped"], "failed": failed, "failure": _failure(r) if failed else "",
               "complete": r["complete"], "killer_in_top5": None, "grade_cost_usd": 0.0}
        o = outcomes[case]
        if grade and model_arm and o["killed"] and r["complete"] and r["p_kill"] is not None:
            g_row = {"card_id": card.claim_id, "case_id": case, "arm": arm, "repeat": k, "true_cause": o["cause"],
                     "grader_model": grader_model, "taj_agrees": ""}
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
                grun = panel._Run(gp, min(run_left, total_left))  # charged to the same per-run and total caps
                g = grade_killer_in_top5(r, o["cause"], gp, grader_model, grun)
                spent += grun.spent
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
            grades.append(g_row)
        rows.append(row)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS); w.writeheader(); w.writerows(rows)
    if grade:
        with open(os.path.join(out, "grades.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=GRADE_COLUMNS, restval=""); w.writeheader(); w.writerows(grades)

    summary = _summarise(rows, outcomes, case_of, arms, plan, total_budget, budget, spent, total_stop, not_run, dry_run)
    summary["killer_in_top5"] = (
        (f"graded by {grader_model}, which sees only the true cause, its description and the top 5 objections "
         "(never the arm, claim id or card); Taj checks every match in grades.csv"
         + (" -- DRY RUN: canned replay grades, meaningless" if dry_run else ""))
        if grade else "not computed (grading off: --no-grade, a dry run without a replay grader, or no model arm)")
    summary["cards_without_outcome"] = skipped
    summary["id_map"] = id_map
    summary["id_map_unused"] = sorted(set(mapping) - set(case_of)) if mapping else []
    summary["out"] = out
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    return summary

def _summarise(rows, outcomes, case_of, arms, plan, total_budget, budget, spent, total_stop, not_run, dry_run):
    """Per arm: mean over repeats per case, then over cases. Cases are keyed by card id."""
    outcome = lambda cid: outcomes[case_of[cid]]
    def per_case(arm):
        per = {}
        for r in rows:
            if r["arm"] == arm and r["complete"] and r["p_kill"] is not None:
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
        n_not_run = sum(1 for _, _, a, _ in plan if a == arm) - len(mine)
        per = per_case(arm)
        b = {cid: brier_of(rs, outcome(cid)) for cid, rs in per.items()}
        missing = [cid for cid in planned_cases if cid not in per]
        reasons = []
        if stopped + failed_other > MAX_FAILED_PER_ARM:
            reasons.append(f"{stopped + failed_other} runs failed ({stopped} stopped by the budget, {failed_other} "
                           f"for other reasons); more than {MAX_FAILED_PER_ARM}")
        if n_not_run:
            reasons.append("total budget reached before all runs were made")
        if missing:
            reasons.append("no scored run for case(s) " + ", ".join(missing))
        out = {"runs": len(mine), "runs_stopped_by_budget": stopped, "runs_failed_other": failed_other,
               "runs_failed": stopped + failed_other, "runs_not_run": n_not_run,
               "failures": [f"{r['card_id']} r{r['repeat']}: {r['failure']}" for r in mine if r["failed"]],
               "runs_scored": sum(len(v) for v in per.values()),
               "n_cases_planned": len(planned_cases), "n_cases": len(b), "cases_scored": len(b),
               "cases_missing": missing, "incomplete": bool(reasons),
               "incomplete_reason": "; ".join(reasons) or None,
               "cost_usd": round(sum(r["cost_usd"] for r in mine), 6),
               "grade_cost_usd": round(sum(r["grade_cost_usd"] for r in mine), 6),
               "mean_cost_usd_per_run": _mean(r["cost_usd"] for r in mine),
               "mean_runtime_min": _mean(r["runtime_min"] for r in mine),
               "total_runtime_min": round(sum(r["runtime_min"] for r in mine), 4),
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
        killed = {cid: rs for cid, rs in per.items() if outcome(cid)["killed"]}
        out["cause_hit_rate_killed"] = _mean(
            _mean(float(r["top_cause"] is not None and r["top_cause"] == outcome(cid)["cause"]) for r in rs)
            for cid, rs in killed.items())
        out["killed_cases_scored"] = len(killed)
        graded = {cid: [r for r in rs if r["killer_in_top5"] is not None] for cid, rs in killed.items()}
        graded = {cid: rs for cid, rs in graded.items() if rs}
        out["killer_in_top5"] = (None if arm == "base" else
                                 _mean(_mean(float(r["killer_in_top5"]) for r in rs) for rs in graded.values()))
        out["killed_cases_graded"] = len(graded)
        out["killed_runs_not_graded"] = sum(1 for rs in killed.values() for r in rs if r["killer_in_top5"] is None)
        held = {cid: rs for cid, rs in per.items() if not outcome(cid)["killed"]}
        out["held_cases_scored"] = len(held)
        out["false_kills_cases_mean_p_above_0.5"] = sum(_mean(r["p_kill"] for r in rs) > 0.5 for rs in held.values())
        out["false_kill_runs_p_above_0.5"] = sum(r["p_kill"] > 0.5 for rs in held.values() for r in rs)
        sds = [statistics.pstdev([r["p_kill"] for r in rs]) for rs in per.values()]
        rng = [max(r["p_kill"] for r in rs) - min(r["p_kill"] for r in rs) for rs in per.values()]
        out["mean_p_kill"] = _mean(r["p_kill"] for rs in per.values() for r in rs)
        out["mean_sd_across_repeats"] = _mean(sds)
        out["mean_range_across_repeats"] = _mean(rng)
        arms_out[arm] = out
    return {"protocol": "P2 with amendment P2-A1 (exploratory, n = number of cases; nothing here is a significance claim)",
            "dry_run": dry_run, "arms": arms_out, "runs_done": len(rows), "runs_not_run": not_run,
            "per_run_budget_usd": budget, "total_budget_usd": total_budget,
            "total_cost_usd": round(spent, 6), "total_budget_stopped": total_stop,
            "note": ("DRY RUN: canned responses, scores are meaningless" if dry_run else None)}
