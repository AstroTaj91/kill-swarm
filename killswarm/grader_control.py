"""Grader control: how often does the killer-in-top-5 grader call a match against the WRONG outcome?

For every killed-case run already graded in a calibration folder, its top 5 objections are graded again
against a different killed case's cause and outcome note (a fixed derangement of the killed cases, chosen
so that no case is paired with a case of the same cause when that is possible). For every held-case run,
they are graded against one killed case's cause and note, picked by a fixed hash of the run (repeatable,
no random state). The grader still sees the run's own claim as logged, so the objections stay on topic and
only the outcome is wrong. Any "hit" here is a false match.

Per arm: false-match rate (all controlled runs, and killed-case and held-case runs apart), and a corrected
killer-in-top-5 = the hit rate minus the false-match rate, BOTH over the same killed-case runs (those whose
control was graded; v0.1.1). It is null, with a reason in corrected_note, when the control was stopped by
the budget or any killed-case run lacks a graded control. Rates are means over cases of the mean over that
case's runs, as in calibrate's summary.
Never writes to the ledger. Every call is charged to one hard cap (default 1.00 USD).
"""
import csv, hashlib, json, os, re
from . import calibrate, panel, providers, score as sc

RUN_DIR = re.compile(r"^(?P<arm>[a-z_]+)-r(?P<k>\d+)$")
COLUMNS = ["card_id", "case_id", "arm", "repeat", "run_outcome", "decoy_case", "decoy_cause", "original_hit",
           "status", "control_hit", "matched_index", "matched_objection", "reason", "cost_usd"]

def derangement(killed, cause_of):
    """{case: decoy case} over the sorted killed cases. Returns (map, all causes differ). Needs at least 2
    killed cases. Never pairs a case with itself, and finds a pairing in which every case gets a case of a
    different cause whenever one exists, deterministically:
    1. the first cyclic shift of the sorted cases that does it (the rule before v0.1.1, kept so earlier
       pairings do not change);
    2. else, when no cause holds more than half the cases (exactly when such a pairing exists, by Hall's
       theorem), the cases grouped by cause (largest group first, then cause, then id) and shifted by the
       largest group's size: each group is contiguous and no bigger than the shift, so nobody lands in
       their own group;
    3. else (no such pairing exists) a shift of 1: every case still gets another case, and the summary
       says the causes do not all differ."""
    ids = sorted(killed)
    n = len(ids)
    if n < 2:
        raise ValueError("grader control needs at least 2 killed cases with outcome notes")
    for shift in range(1, n):
        m = {ids[i]: ids[(i + shift) % n] for i in range(n)}
        if all(cause_of[a] != cause_of[b] for a, b in m.items()):
            return m, True
    size = {}
    for c in ids:
        size[cause_of[c]] = size.get(cause_of[c], 0) + 1
    big = max(size.values())
    if 2 * big <= n:
        order = sorted(ids, key=lambda c: (-size[cause_of[c]], str(cause_of[c]), c))
        m = {order[i]: order[(i + big) % n] for i in range(n)}
        assert all(a != b and cause_of[a] != cause_of[b] for a, b in m.items())
        return m, True
    return {ids[i]: ids[(i + 1) % n] for i in range(n)}, False

def held_decoy(card_id, arm, k, killed):
    """The killed case a held-case run is graded against: a fixed hash of (card, arm, repeat)."""
    ids = sorted(killed)
    h = int(hashlib.sha256(f"{card_id}|{arm}|{k}".encode()).hexdigest(), 16)
    return ids[h % len(ids)]

def _mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None

def _case_mean(rows, key):
    per = {}
    for r in rows:
        if r.get(key) is not None:
            per.setdefault(r["card_id"], []).append(float(r[key]))
    return _mean(_mean(v) for v in per.values()), len(per)

def find_runs(runs_dir):
    """(card_id, arm, repeat, run folder) for every <card>/<arm>-r<k>/report.json, sorted."""
    out = []
    for card in sorted(os.listdir(runs_dir)):
        cdir = os.path.join(runs_dir, card)
        if not os.path.isdir(cdir):
            continue
        for sub in sorted(os.listdir(cdir)):
            m = RUN_DIR.match(sub)
            if m and os.path.isfile(os.path.join(cdir, sub, "report.json")):
                out.append((card, m["arm"], int(m["k"]), os.path.join(cdir, sub)))
    return out

def grader_control(runs_dir, outcome_notes, id_map=None, base_rates_csv="data/kill_log.csv", budget=1.0,
                   dry_run=False, grader_model="claude-opus-5-5", provider_factory=None, out=None, max_tokens=None):
    if not os.path.isdir(runs_dir):
        raise ValueError(f"runs folder not found: {runs_dir}")
    if isinstance(budget, bool) or not isinstance(budget, (int, float)) or not 0 < budget < float("inf"):
        raise ValueError("--budget must be a finite number greater than 0")
    mt = panel.check_max_tokens(max_tokens)
    seed = sc.load_seed(base_rates_csv)
    outcomes = {r["case_id"]: r for r in seed}
    with open(base_rates_csv, newline="") as f:
        claims = {(r.get("case_id") or ""): (r.get("claim") or "").strip() for r in csv.DictReader(f)}
    notes = calibrate.load_outcome_notes(outcome_notes, outcomes)
    mapping = calibrate.load_id_map(id_map) if id_map else None
    killed = [c for c in notes if outcomes[c]["killed"]]
    cause_of = {c: outcomes[c]["cause"] for c in killed}
    dmap, all_differ = derangement(killed, cause_of)

    out = out or os.path.join(runs_dir, "grader_control")
    if os.path.exists(os.path.join(out, "grader_control.json")):
        raise ValueError(f"{out} already holds a grader control; choose a new --out")
    os.makedirs(out, exist_ok=True)
    prov = (provider_factory or (providers.dry_run_provider if dry_run else providers.AnthropicProvider))()
    if dry_run and not isinstance(prov, providers.ReplayProvider):
        raise ValueError("in a dry run the grader must be a replay grader (no real calls)")
    run = panel._Run(prov, budget)

    rows, skipped, aborted = [], [], None
    try:
        for card_id, arm, k, d in find_runs(runs_dir):
            if arm not in panel.ARMS or arm in panel.NO_CALL_ARMS:
                continue
            case = mapping.get(card_id) if mapping is not None else card_id
            if case not in outcomes:
                skipped.append(f"{card_id}/{arm}-r{k}: no case in the kill log"); continue
            with open(os.path.join(d, "report.json")) as f:
                report = json.load(f)
            if not report.get("complete") or report.get("p_kill") is None:
                skipped.append(f"{card_id}/{arm}-r{k}: run incomplete or without a forecast"); continue
            o = outcomes[case]
            original = None
            if o["killed"]:
                rj = os.path.join(d, "row.json")
                if os.path.isfile(rj):
                    with open(rj) as f:
                        original = json.load(f)["row"].get("killer_in_top5")
                if original is None:
                    skipped.append(f"{card_id}/{arm}-r{k}: killed case not graded in the calibration"); continue
                if case not in dmap:
                    skipped.append(f"{card_id}/{arm}-r{k}: no outcome note for {case}"); continue
                decoy = dmap[case]
            else:
                decoy = held_decoy(card_id, arm, k, killed)
            row = {"card_id": card_id, "case_id": case, "arm": arm, "repeat": k,
                   "run_outcome": "killed" if o["killed"] else "held", "decoy_case": decoy,
                   "decoy_cause": cause_of[decoy], "original_hit": original, "control_hit": None,
                   "matched_index": None, "matched_objection": "", "reason": ""}
            before = run.spent
            if not report["objections"]:
                g, status = {"hit": False, "matched_index": None, "reason": "no ranked objections"}, "no ranked objections (miss, no call)"
            elif run.stopped:
                g, status = None, "not graded: stopped by the budget"
            else:
                g = calibrate.grade_killer_in_top5(report, cause_of[decoy], prov, grader_model, run,
                                                   claim=claims.get(case) or None, note=notes[decoy],
                                                   max_tokens=mt["grader"], tag=f"{card_id}/{arm}-r{k}")
                status = ("graded" if g else "not graded: stopped by the budget" if run.stopped
                          else "not graded: grader output invalid after one repair")
            row.update(status=status, cost_usd=round(run.spent - before, 6))
            if g:
                m = report["objections"][g["matched_index"] - 1] if g["matched_index"] else None
                row.update(control_hit=g["hit"], matched_index=g["matched_index"], reason=g["reason"],
                           matched_objection=m["text"] if m else "")
            rows.append(row)
    except providers.FatalProviderError as e:
        aborted = " ".join(f"HTTP {e.status}: {e}".split())

    arms = {}
    for arm in dict.fromkeys(r["arm"] for r in rows):
        mine = [r for r in rows if r["arm"] == arm]
        killed_rows = [r for r in mine if r["run_outcome"] == "killed"]
        # the same killed runs on both sides of the correction: those whose control was graded
        paired = [r for r in killed_rows if r["control_hit"] is not None and r["original_hit"] is not None]
        hit, n_hit = _case_mean(killed_rows, "original_hit")
        fm, n_fm = _case_mean(mine, "control_hit")
        fmk, n_fmk = _case_mean(paired, "control_hit")
        hitp, _ = _case_mean(paired, "original_hit")
        fmh, _ = _case_mean([r for r in mine if r["run_outcome"] == "held"], "control_hit")
        missing = len(killed_rows) - len(paired)
        if run.stopped:
            corrected, why = None, ("not reported: the control was stopped by the budget before every run was "
                                    "graded, so the hit rate and the false-match rate would rest on different cases")
        elif missing:
            corrected, why = None, (f"not reported: {missing} killed-case run(s) have no graded control, so the hit "
                                    "rate and the false-match rate would rest on different cases")
        elif hitp is None or fmk is None:
            corrected, why = None, "not reported: no killed-case run was controlled"
        else:
            corrected, why = hitp - fmk, None
        arms[arm] = {"killer_in_top5": hit, "killed_cases": n_hit, "false_match_rate": fm, "cases_controlled": n_fm,
                     "false_match_rate_killed_runs": fmk, "false_match_rate_held_runs": fmh,
                     "killer_in_top5_controlled_runs": hitp, "killed_cases_controlled": n_fmk,
                     "corrected_killer_in_top5": corrected, "corrected_note": why,
                     "corrected_basis": "killer_in_top5_controlled_runs - false_match_rate_killed_runs, both over "
                                        "the same killed-case runs (those with a graded control)",
                     "controls": len(mine), "controls_graded": sum(r["control_hit"] is not None for r in mine),
                     "false_matches": sum(bool(r["control_hit"]) for r in mine),
                     "controls_not_graded": sum(r["control_hit"] is None for r in mine)}
    summary = {"runs": runs_dir, "arms": arms, "derangement": dmap, "derangement_all_causes_differ": all_differ,
               "held_decoy_rule": "sha256 of 'card|arm|repeat' modulo the sorted killed cases",
               "grader_model": grader_model, "grader_sees": "the run's own claim as logged, a DIFFERENT killed "
               "case's cause and outcome note, and the run's top 5 objections",
               "cost_usd": round(run.spent, 6), "budget_usd": budget, "budget_stopped": run.stopped,
               "skipped": skipped, "aborted": aborted, "dry_run": bool(dry_run),
               "note": ("DRY RUN: canned replay grades, meaningless" if dry_run else None), "out": out}
    with open(os.path.join(out, "grader_control.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, restval=""); w.writeheader(); w.writerows(rows)
    with open(os.path.join(out, "grader_control_calls.jsonl"), "w") as f:
        for rec in run.log:
            f.write(json.dumps(rec) + "\n")
    with open(os.path.join(out, "grader_control.json"), "w") as f:
        json.dump(summary, f, indent=1)
    if aborted:
        raise RuntimeError(f"aborted, the API refused the key or model ({aborted}); partial results in {out}")
    return summary
