"""P2 calibration runner: every card x arm x repeat, saved under <out>/<case_id>/<arm>-r<k>/.
Never writes to the ledger. Outcomes come from the kill log CSV (killed, cause)."""
import csv, json, math, os, statistics
from . import panel, providers, score as sc
from .cli import _base_rate, _pool
from .schema import load_card

MAX_STOPPED_PER_ARM = 2  # P2: more stopped runs than this and the arm is reported incomplete
COLUMNS = ["case_id", "arm", "repeat", "p_kill", "top_cause", "n_objections", "cost_usd", "budget_stopped", "complete"]

def grade_killer_in_top5(objections, logged_cause, evidence):
    """TODO: P2 measure 3 (killer in top 5). Needs a separate grader model (claude-opus-5-5) that sees
    the outcome and the objections but not the arm; Taj checks every match. Not built yet."""
    raise NotImplementedError("killer-in-top-5 needs a grader model; not implemented")

def _mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None

def _top(cp):
    return max(cp, key=cp.get) if cp else None

def calibrate(cards_dir, arms, repeats, budget, total_budget, out, dry_run=False,
              base_rates_csv="data/kill_log.csv", critic_model="claude-haiku-5-5",
              judge_model="claude-opus-5-5", provider_factory=None):
    for name, v in (("--budget", budget), ("--total-budget", total_budget)):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            raise ValueError(f"{name} must be a finite number greater than 0")
    if not isinstance(repeats, int) or repeats < 1:
        raise ValueError("--repeats must be a whole number of at least 1")
    bad = [a for a in arms if a not in panel.ARMS]
    if bad or not arms:
        raise ValueError(f"--arms must be a comma list from {panel.ARMS}")
    if not os.path.exists(base_rates_csv):
        raise ValueError(f"outcomes file not found: {base_rates_csv}")
    outcomes = {r["case_id"]: r for r in sc.load_seed(base_rates_csv)}
    files = sorted(f for f in os.listdir(cards_dir) if f.endswith(".json"))
    cards, skipped = [], []
    for f in files:
        c = load_card(os.path.join(cards_dir, f))
        if c.claim_id in outcomes:
            cards.append(c)
        else:
            skipped.append(c.claim_id)
    if not cards:
        raise ValueError(f"no cards in {cards_dir} match a case_id in {base_rates_csv}")

    prov = None
    def provider():
        nonlocal prov
        if prov is None or dry_run:  # dry-run: fresh canned provider per run
            prov = (provider_factory or (providers.dry_run_provider if dry_run else providers.AnthropicProvider))()
        return prov

    rows, spent, total_stop, not_run = [], 0.0, False, 0
    plan = [(c, a, k) for c in cards for a in arms for k in range(1, repeats + 1)]
    for i, (card, arm, k) in enumerate(plan):
        remaining = total_budget - spent
        if arm != "base" and remaining <= 0:
            total_stop = True
        if total_stop and arm != "base":
            not_run += 1
            continue
        cap = min(budget, remaining) if arm != "base" else budget
        r = panel.run_kill(card, None if arm == "base" else provider(), critic_model, judge_model,
                           base_rate=_base_rate(base_rates_csv, card), budget_usd=cap,
                           out_dir=os.path.join(out, card.claim_id, f"{arm}-r{k}"), arm=arm,
                           base_pool=_pool(base_rates_csv, card))
        spent += r["cost_usd"]
        if r["budget_stopped"] and remaining < budget:  # the total cap was the binding one
            total_stop = True
        rows.append({"case_id": card.claim_id, "arm": arm, "repeat": k, "p_kill": r["p_kill"],
                     "top_cause": _top(r["cause_probs"]) if r["cause_probs"] else None,
                     "n_objections": len(r["objections"]), "cost_usd": round(r["cost_usd"], 6),
                     "budget_stopped": r["budget_stopped"], "complete": r["complete"]})
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS); w.writeheader(); w.writerows(rows)

    summary = _summarise(rows, outcomes, arms, plan, total_budget, budget, spent, total_stop, not_run, dry_run)
    summary["cards_without_outcome"] = skipped
    summary["out"] = out
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    return summary

def _summarise(rows, outcomes, arms, plan, total_budget, budget, spent, total_stop, not_run, dry_run):
    def case_means(arm, fn):
        """fn(run_row, outcome) -> number; mean over repeats per case, then over cases (cases with scoreable runs only)."""
        per = {}
        for r in rows:
            if r["arm"] == arm and r["complete"] and r["p_kill"] is not None:
                per.setdefault(r["case_id"], []).append(r)
        return {cid: _mean(fn(r, outcomes[cid]) for r in rs) for cid, rs in per.items()}, per

    brier = lambda r, o: (r["p_kill"] - (1.0 if o["killed"] else 0.0)) ** 2
    base_b, _ = case_means("base", brier) if "base" in arms else ({}, {})
    arms_out = {}
    for arm in arms:
        mine = [r for r in rows if r["arm"] == arm]
        stopped = sum(r["budget_stopped"] for r in mine)
        n_not_run = sum(1 for c, a, k in plan if a == arm) - len(mine)
        b, per = case_means(arm, brier)
        out = {"runs": len(mine), "runs_stopped_by_budget": stopped, "runs_not_run": n_not_run,
               "runs_scored": sum(len(v) for v in per.values()), "cases_scored": len(b),
               "incomplete": stopped > MAX_STOPPED_PER_ARM or n_not_run > 0,
               "incomplete_reason": ("more than %d runs stopped by the budget" % MAX_STOPPED_PER_ARM if stopped > MAX_STOPPED_PER_ARM
                                     else "total budget reached before all runs were made" if n_not_run else None),
               "cost_usd": round(sum(r["cost_usd"] for r in mine), 6),
               "brier": _mean(b.values())}
        if arm != "base" and base_b and b:
            common = [c for c in b if c in base_b]
            bb = _mean(base_b[c] for c in common)
            out["brier_base_same_cases"] = bb
            out["skill_vs_base"] = (1 - _mean(b[c] for c in common) / bb) if common and bb else None
        elif arm == "base":
            out["skill_vs_base"] = 0.0 if b else None
        killed_runs = {}
        for cid, rs in per.items():
            if outcomes[cid]["killed"]:
                killed_runs[cid] = _mean(float(r["top_cause"] == outcomes[cid]["cause"]) for r in rs)
        out["cause_hit_rate_killed"] = _mean(killed_runs.values())
        out["killed_cases_scored"] = len(killed_runs)
        held = {cid: rs for cid, rs in per.items() if not outcomes[cid]["killed"]}
        out["held_cases_scored"] = len(held)
        out["false_kills_cases_mean_p_above_0.5"] = sum(_mean(r["p_kill"] for r in rs) > 0.5 for rs in held.values())
        out["false_kill_runs_p_above_0.5"] = sum(r["p_kill"] > 0.5 for rs in held.values() for r in rs)
        sds = [statistics.pstdev([r["p_kill"] for r in rs]) for rs in per.values()]
        rng = [max(r["p_kill"] for r in rs) - min(r["p_kill"] for r in rs) for rs in per.values()]
        out["mean_p_kill"] = _mean(r["p_kill"] for rs in per.values() for r in rs)
        out["mean_sd_across_repeats"] = _mean(sds)
        out["mean_range_across_repeats"] = _mean(rng)
        arms_out[arm] = out
    return {"protocol": "P2 (exploratory, n = number of cases; nothing here is a significance claim)",
            "dry_run": dry_run, "arms": arms_out, "runs_done": len(rows), "runs_not_run": not_run,
            "per_run_budget_usd": budget, "total_budget_usd": total_budget,
            "total_cost_usd": round(spent, 6), "total_budget_stopped": total_stop,
            "killer_in_top5": "not computed (grade_killer_in_top5 is a TODO: needs the grader model)",
            "note": ("DRY RUN: canned responses, scores are meaningless" if dry_run else None)}
