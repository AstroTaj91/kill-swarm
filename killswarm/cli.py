import argparse, json, math, os
from . import ledger, score as sc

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
    a.add_argument("card"); a.add_argument("--arm", choices=["panel", "single", "samples", "base"], default="panel")
    a.add_argument("--critic-model", default="claude-haiku-5-5"); a.add_argument("--judge-model", default="claude-opus-5-5")
    a.add_argument("--budget", type=float, default=1.0, help="hard cost cap in USD")
    a.add_argument("--out"); a.add_argument("--verify", action="store_true", help="check arXiv ids and DOIs over the network")
    a.add_argument("--register", action="store_true", help="append the forecast to the ledger")
    a.add_argument("--dry-run", action="store_true", help="canned responses, no API key, no network")
    a.add_argument("--base-rates", default="data/kill_log.csv")
    a = s.add_parser("calibrate", help="run every card x arm x repeat for P2; never writes to the ledger")
    a.add_argument("--cards", required=True); a.add_argument("--arms", default="base,single,samples,panel")
    a.add_argument("--repeats", type=int, default=3); a.add_argument("--budget", type=float, default=1.0, help="per-run cap, USD")
    a.add_argument("--total-budget", type=float, default=50.0, help="cap on all runs together, USD")
    a.add_argument("--out", default="runs/calib"); a.add_argument("--dry-run", action="store_true")
    a.add_argument("--critic-model", default="claude-haiku-5-5"); a.add_argument("--judge-model", default="claude-opus-5-5")
    a.add_argument("--base-rates", default="data/kill_log.csv")
    x = p.parse_args(argv)
    if x.cmd == "calibrate":
        return _calibrate(x)
    if x.cmd == "panel":
        return _panel(x)
    if x.cmd == "register":
        out = ledger.register(x.ledger, x.claim_id, x.text, x.type, x.p_kill, json.loads(x.causes), x.source, x.mode)
    elif x.cmd == "resolve":
        out = ledger.resolve(x.ledger, x.claim_id, x.killed == "yes", x.cause, x.evidence)
    elif x.cmd == "score":
        seed = x.seed if x.seed else ("data/kill_log.csv" if os.path.exists("data/kill_log.csv") else None)
        out = sc.score(x.ledger, x.source, x.mode, seed_csv=seed)
    elif x.cmd == "baserate":
        out = sc.base_rates([{"claim_type": r["claim_type"], "killed": r["killed"]} for r in sc.load_seed(x.csv)])
    else:
        out = {"intact": ledger.verify(x.ledger)}
    print(json.dumps(out, indent=1))

def _base_rate(path, card):
    """Kill rate shown to the critics, leave-one-out: never uses the claim's own row, and when
    that row has a resolved date, only cases resolved strictly before it."""
    if not os.path.exists(path):
        return None
    rates = sc.base_rates(_pool(path, card))
    return rates.get(card.claim_type, rates.get("_all"))

def _pool(path, card):
    """Leave-one-out rows for this card (see score.loo_pool); [] if the file is missing."""
    return sc.loo_pool(sc.load_seed(path), card.claim_id) if os.path.exists(path) else []

def _calibrate(x):
    from . import calibrate
    try:
        summary = calibrate.calibrate(x.cards, [a.strip() for a in x.arms.split(",") if a.strip()], x.repeats,
                                      x.budget, x.total_budget, x.out, x.dry_run, x.base_rates,
                                      x.critic_model, x.judge_model)
    except ValueError as e:
        raise SystemExit(str(e))
    print(json.dumps({k: summary[k] for k in ("runs_done", "runs_not_run", "total_cost_usd", "total_budget_stopped", "out")}))
    return summary

def _panel(x):
    from . import panel, providers
    from .schema import load_card
    if x.dry_run and x.register:
        raise SystemExit("--dry-run cannot be combined with --register: canned output is never written to the ledger")
    if not math.isfinite(x.budget) or x.budget <= 0:
        raise SystemExit("--budget must be a finite number greater than 0")
    card = load_card(x.card)
    base = _base_rate(x.base_rates, card)
    if x.arm == "base":
        prov = None  # no model calls
    else:
        prov = providers.dry_run_provider() if x.dry_run else providers.AnthropicProvider()
    out = x.out or os.path.join("runs", f"{card.claim_id}-{x.arm}")
    r = panel.run_kill(card, prov, x.critic_model, x.judge_model, base_rate=base, budget_usd=x.budget,
                       out_dir=out, arm=x.arm, verify_citations=x.verify, base_pool=_pool(x.base_rates, card))
    if x.register:
        if r["budget_stopped"]:
            raise SystemExit(f"not registered: the run was stopped by the budget cap, so it is not a full {x.arm} forecast "
                             f"(report saved in {out})")
        if r["p_kill"] is None:
            raise SystemExit("no forecast to register: no valid critic output")
        ledger.register(x.ledger, card.claim_id, card.claim_text, card.claim_type, r["p_kill"], r["cause_probs"],
                        source="base:leave-one-out" if x.arm == "base" else f"panel:{x.arm}:{x.critic_model}+{x.judge_model}")
    top = max(r["cause_probs"], key=r["cause_probs"].get) if r["cause_probs"] else None
    summary = {"claim_id": card.claim_id, "arm": x.arm, "p_kill": r["p_kill"], "top_cause": top,
               "n_objections": len(r["objections"]), "cost_usd": round(r["cost_usd"], 6),
               "budget_stopped": r["budget_stopped"], "registered": x.register, "out": out}
    print(json.dumps(summary))
    return summary

if __name__ == "__main__":
    main()
