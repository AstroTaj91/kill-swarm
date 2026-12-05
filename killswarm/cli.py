import argparse, csv, json, math, os
from . import ledger, panel, score as sc

DEFAULT_KILL_LOG = "data/kill_log.csv"

def main(argv=None):
    p = argparse.ArgumentParser(prog="killswarm")
    p.add_argument("--ledger", default="ledger/forecasts.jsonl")
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("register"); a.add_argument("claim_id"); a.add_argument("--text", required=True)
    a.add_argument("--type", required=True); a.add_argument("--p-kill", type=float, required=True)
    a.add_argument("--causes", default="{}", help='JSON, e.g. {"prior_art":0.6,"other":0.4}')
    a.add_argument("--source", default="human"); a.add_argument("--mode", default="prospective")
    a = s.add_parser("resolve"); a.add_argument("claim_id"); a.add_argument("--killed", choices=["yes", "no"], required=True)
    a.add_argument("--cause"); a.add_argument("--evidence", default="")
    a = s.add_parser("score"); a.add_argument("--source"); a.add_argument("--mode", default="prospective")
    a.add_argument("--seed", default=None, help="retrospective CSV that seeds the base rate (default data/kill_log.csv if it exists)")
    a = s.add_parser("baserate"); a.add_argument("csv")
    s.add_parser("verify")
    a = s.add_parser("panel", help="run the AI critic panel on a claim card")
    a.add_argument("card"); a.add_argument("--arm", choices=list(panel.ARMS), default="panel")
    a.add_argument("--critic-model", default="claude-haiku-5-5"); a.add_argument("--judge-model", default="claude-opus-5-5")
    a.add_argument("--budget", type=float, default=1.0, help="hard cost cap in USD")
    a.add_argument("--out"); a.add_argument("--verify", action="store_true", help="check arXiv ids and DOIs over the network")
    a.add_argument("--register", action="store_true", help="append the forecast to the ledger")
    a.add_argument("--dry-run", action="store_true", help="canned responses, no API key, no network")
    a.add_argument("--base-rates", default=DEFAULT_KILL_LOG)
    a = s.add_parser("calibrate", help="run every card x arm x repeat for P2; never writes to the ledger")
    a.add_argument("--cards", required=True); a.add_argument("--arms", default="base,single,samples,panel,panel_sonnet")
    a.add_argument("--repeats", type=int, default=3); a.add_argument("--budget", type=float, default=1.0, help="per-run cap, USD")
    a.add_argument("--total-budget", type=float, default=50.0, help="cap on all runs together, USD")
    a.add_argument("--out", default="runs/calib"); a.add_argument("--dry-run", action="store_true")
    a.add_argument("--critic-model", default="claude-haiku-5-5"); a.add_argument("--judge-model", default="claude-opus-5-5")
    a.add_argument("--base-rates", default=DEFAULT_KILL_LOG)
    a.add_argument("--id-map", help="CSV card_id,case_id: neutral card ids (e.g. C01) -> kill-log case ids")
    a.add_argument("--grade", action=argparse.BooleanOptionalAction, default=None,
                   help="grade killer-in-top-5 with a grader model (default: on for live runs, off for --dry-run)")
    a.add_argument("--grader-model", default="claude-opus-5-5")
    a.add_argument("--outcome-notes", help="CSV case_id,note: one line per killed case, shown to the grader only (P2-A3)")
    a.add_argument("--resume", action="store_true",
                   help="continue the calibration in --out: skip runs whose report.json exists, carry their cost forward")
    a.add_argument("--allow-partial", action="store_true",
                   help="run even if the id map has rows for cards that are not in --cards")
    a.add_argument("--estimate", action="store_true",
                   help="print planned calls, worst-case cost and rough minutes; run nothing")
    x = p.parse_args(argv)
    if x.cmd == "calibrate":
        return _calibrate(x)
    if x.cmd == "panel":
        return _panel(x)
    if x.cmd == "register":
        if x.mode == "prospective":
            _refuse_retrospective(x.claim_id, [DEFAULT_KILL_LOG])
        out = ledger.register(x.ledger, x.claim_id, x.text, x.type, x.p_kill, json.loads(x.causes), x.source, x.mode)
    elif x.cmd == "resolve":
        out = ledger.resolve(x.ledger, x.claim_id, x.killed == "yes", x.cause, x.evidence)
    elif x.cmd == "score":
        seed = x.seed if x.seed else (DEFAULT_KILL_LOG if os.path.exists(DEFAULT_KILL_LOG) else None)
        out = sc.score(x.ledger, x.source, x.mode, seed_csv=seed)
    elif x.cmd == "baserate":
        out = sc.base_rates([{"claim_type": r["claim_type"], "killed": r["killed"]} for r in sc.load_seed(x.csv)])
    else:
        out = {"intact": ledger.verify(x.ledger)}
    print(json.dumps(out, indent=1))

def _pool(path, claim_id):
    """Leave-one-out rows for this claim (see score.loo_pool); None if the file is missing."""
    return sc.loo_pool(sc.load_seed(path), claim_id) if os.path.exists(path) else None

def _refuse_retrospective(claim_id, paths):
    """P1: retrospective kill-log cases seed base rates only; they are never registered as forecasts."""
    for path in dict.fromkeys(paths):
        if path and os.path.exists(path):
            with open(path, newline="") as f:
                if any((r.get("case_id") or "").strip() == claim_id for r in csv.DictReader(f)):
                    raise SystemExit(f"not registered: {claim_id} is a resolved retrospective case in {path}; "
                                     "those cases seed base rates only and are never prospective forecasts")

def _calibrate(x):
    from . import calibrate
    try:
        summary = calibrate.calibrate(x.cards, [a.strip() for a in x.arms.split(",") if a.strip()], x.repeats,
                                      x.budget, x.total_budget, x.out, x.dry_run, x.base_rates,
                                      x.critic_model, x.judge_model, id_map=x.id_map, grade=x.grade,
                                      grader_model=x.grader_model, outcome_notes=x.outcome_notes, resume=x.resume,
                                      allow_partial=x.allow_partial, estimate=x.estimate)
    except (ValueError, RuntimeError, OSError) as e:  # clean one-line error, no traceback
        raise SystemExit(f"calibrate: {e}")
    if x.estimate:
        print(json.dumps(summary, indent=1))
        return summary
    print(json.dumps({k: summary[k] for k in ("runs_done", "runs_not_run", "total_cost_usd", "total_budget_stopped",
                                              "grader_basis", "out")}))
    return summary

def _panel(x):
    from . import providers
    from .schema import load_card
    if x.dry_run and x.register:
        raise SystemExit("--dry-run cannot be combined with --register: canned output is never written to the ledger")
    if not math.isfinite(x.budget) or x.budget <= 0:
        raise SystemExit("--budget must be a finite number greater than 0")
    try:
        card = load_card(x.card)
    except (ValueError, OSError) as e:
        raise SystemExit(f"panel: {e}")
    if x.register:  # checked before any money is spent
        _refuse_retrospective(card.claim_id, [x.base_rates, DEFAULT_KILL_LOG])
    if x.arm == "base":
        prov = None  # no model calls
    else:
        try:
            prov = providers.dry_run_provider() if x.dry_run else providers.AnthropicProvider()
        except RuntimeError as e:  # missing package or key: one line, no traceback
            raise SystemExit(f"panel: {e}")
    out = x.out or os.path.join("runs", f"{card.claim_id}-{x.arm}")
    try:
        r = panel.run_kill(card, prov, x.critic_model, x.judge_model, budget_usd=x.budget,
                           out_dir=out, arm=x.arm, verify_citations=x.verify, base_pool=_pool(x.base_rates, card.claim_id))
    except providers.FatalProviderError as e:  # wrong key or model id: one line, no traceback
        raise SystemExit(f"panel: aborted, the API refused the key or model (HTTP {e.status}: {' '.join(str(e).split())})")
    if x.register:
        if r["budget_stopped"]:
            raise SystemExit(f"not registered: the run was stopped by the budget cap, so it is not a full {x.arm} forecast "
                             f"(report saved in {out})")
        if r["p_kill"] is None:
            raise SystemExit("no forecast to register: no valid critic output")
        ledger.register(x.ledger, card.claim_id, card.claim_text, card.claim_type, r["p_kill"], r["cause_probs"],
                        source=("base:leave-one-out" if x.arm == "base" else
                                f"panel:{x.arm}:{r['models']['critic'] or x.critic_model}+{r['models']['judge']}"))
    top = sc.top_cause(r["cause_probs"])
    summary = {"claim_id": card.claim_id, "arm": x.arm, "p_kill": r["p_kill"], "top_cause": top,
               "n_objections": len(r["objections"]), "cost_usd": round(r["cost_usd"], 6),
               "budget_stopped": r["budget_stopped"], "registered": x.register, "out": out}
    print(json.dumps(summary))
    return summary

def entry():
    """Console script. main() returns its result (for tests and library use); a console script must not
    hand that to sys.exit, which would print it and exit with status 1, failing CI steps that succeeded."""
    main()
    return 0

if __name__ == "__main__":
    main()
