import argparse, csv, json, math, os
from . import ledger, panel, score as sc

DEFAULT_KILL_LOG = "data/kill_log.csv"
# The calibration id map (neutral card ids such as C01 -> kill-log case ids). Every card it lists is a
# resolved retrospective case, so none is ever registered as a prospective forecast.
DEFAULT_ID_MAP = os.path.join("cards", "calib", "id_map.csv")
ID_MAP_NAME = "id_map.csv"  # a folder holding this file is a calibration cards folder

def main(argv=None):
    p = argparse.ArgumentParser(prog="killswarm")
    p.add_argument("--ledger", default="ledger/forecasts.jsonl")
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("register"); a.add_argument("claim_id"); a.add_argument("--text", required=True)
    a.add_argument("--type", required=True); a.add_argument("--p-kill", type=float, required=True)
    a.add_argument("--causes", default="{}", help='JSON, e.g. {"prior_art":0.6,"other":0.4}')
    a.add_argument("--source", default="human"); a.add_argument("--mode", default="prospective")
    a = s.add_parser("resolve"); a.add_argument("claim_id"); a.add_argument("--killed", choices=["yes", "no", "void"], required=True,
                                                    help="void: the card's own VOID rule applied (not scored; needs --evidence)")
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
    a.add_argument("--id-map", help="extra calibration id map (card_id,case_id); its cards are never registered")
    a.add_argument("--max-tokens", default="", help="per-role output room, e.g. critic=1500,judge=2500")
    a = s.add_parser("check", help="objections first (P3): lean = one Opus call; --deep = persona panel")
    a.add_argument("card")
    a.add_argument("--deep", action="store_true", help="persona panel (Haiku critics + Opus judge), for claims going public")
    a.add_argument("--register", action="store_true",
                   help="log p_kill in the ledger as a prospective forecast (for the P1 test; not a verdict)")
    a.add_argument("--budget", type=float, default=None, help="hard cost cap in USD (default 0.50 lean, 0.50 deep)")
    a.add_argument("--out"); a.add_argument("--dry-run", action="store_true", help="canned responses, no API key, no network")
    a.add_argument("--verify", action="store_true", help="check arXiv ids and DOIs over the network")
    a.add_argument("--base-rates", default=DEFAULT_KILL_LOG)
    a.add_argument("--id-map", help="extra calibration id map (card_id,case_id); its cards are never registered")
    a.add_argument("--max-tokens", default="", help="per-role output room, e.g. single=2500")
    a = s.add_parser("model-shadow", help="P5 shadow arm: one lean call on claude-opus-5-6; never an official forecast")
    a.add_argument("card")
    a.add_argument("--register", action="store_true", help="log p_kill in shadow_p5.jsonl, next to the ledger")
    a.add_argument("--dry-run", action="store_true", help="canned responses, no API key, no network")
    a.add_argument("--out"); a.add_argument("--base-rates", default=DEFAULT_KILL_LOG)
    s.add_parser("model-shadow-score", help="P5 paired Brier: claude-opus-5-6 against the official lean forecast")
    a = s.add_parser("grader-control", help="false-match rate of the killer-in-top-5 grader on a finished calibration")
    a.add_argument("--runs", required=True, help="calibration folder (e.g. runs/calib)")
    a.add_argument("--id-map"); a.add_argument("--outcome-notes", required=True)
    a.add_argument("--base-rates", default=DEFAULT_KILL_LOG); a.add_argument("--grader-model", default="claude-opus-5-5")
    a.add_argument("--budget", type=float, default=1.0, help="hard cost cap for the whole control, USD")
    a.add_argument("--out", help="default <runs>/grader_control"); a.add_argument("--dry-run", action="store_true")
    a.add_argument("--max-tokens", default="", help="e.g. grader=600")
    a = s.add_parser("calibrate", help="run every card x arm x repeat for P2; never writes to the ledger")
    a.add_argument("--cards", required=True); a.add_argument("--arms", default="half,base,single,samples,panel,panel_sonnet")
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
    a.add_argument("--max-tokens", default="", help="per-role output room, e.g. critic=1500,judge=2500,grader=600")
    x = p.parse_args(argv)
    if x.cmd == "calibrate":
        return _calibrate(x)
    if x.cmd == "panel":
        return _panel(x)
    if x.cmd == "check":
        return _check(x)
    if x.cmd == "model-shadow":
        return _model_shadow(x)
    if x.cmd == "model-shadow-score":
        from . import shadow
        try:
            out = shadow.paired_score(x.ledger, shadow.shadow_path(x.ledger))
        except ValueError as e:
            raise SystemExit(f"model-shadow-score: {e}")
        print(json.dumps(out, indent=1))
        return out
    if x.cmd == "grader-control":
        return _grader_control(x)
    if x.cmd == "register":
        if x.mode == "prospective":
            _refuse_retrospective(x.claim_id, [DEFAULT_KILL_LOG], [DEFAULT_ID_MAP])
        out = ledger.register(x.ledger, x.claim_id, x.text, x.type, x.p_kill, json.loads(x.causes), x.source, x.mode)
    elif x.cmd == "resolve":
        out = ledger.resolve(x.ledger, x.claim_id, x.killed == "yes", x.cause, x.evidence, void=x.killed == "void")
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

_NEVER = "those cases seed base rates only and are never prospective forecasts"

def _csv_rows(path):
    try:
        with open(path, newline="") as f:
            return list(csv.DictReader(f))
    except (OSError, csv.Error, UnicodeDecodeError) as e:
        raise SystemExit(f"not registered: cannot read {path} to check the retrospective rule ({e})")

def _refuse_retrospective(claim_id, paths, id_maps=(), card_path=None):
    """P1: retrospective kill-log cases seed base rates only; they are never registered as forecasts.
    Refuses (SystemExit, one line, before any paid call) when:
    - claim_id is a case_id in any kill log in paths;
    - claim_id is a card_id (or a case_id) in any id map: the id maps given, plus an id_map.csv next to
      the card (calibration cards carry neutral ids such as C01 for resolved kill-log cases);
    - the card file sits in a calibration cards folder (a folder holding id_map.csv), whatever its id."""
    for path in dict.fromkeys(paths):
        if path and os.path.exists(path):
            if any((r.get("case_id") or "").strip() == claim_id for r in _csv_rows(path)):
                raise SystemExit(f"not registered: {claim_id} is a resolved retrospective case in {path}; {_NEVER}")
    maps = list(id_maps)
    folder_map = None
    if card_path:
        folder_map = os.path.join(os.path.dirname(os.path.abspath(card_path)), ID_MAP_NAME)
        maps.append(folder_map)
    for m in dict.fromkeys(p for p in maps if p):
        if not os.path.exists(m):
            continue
        for r in _csv_rows(m):
            card_id, case_id = (r.get("card_id") or "").strip(), (r.get("case_id") or "").strip()
            if claim_id in (card_id, case_id):
                raise SystemExit(f"not registered: {claim_id} is listed in the calibration id map {m} (case "
                                 f"{case_id or 'unknown'}), a resolved retrospective case; {_NEVER}")
    if folder_map and os.path.exists(folder_map):
        raise SystemExit(f"not registered: {card_path} is in a calibration cards folder ({folder_map}); its cards "
                         f"are resolved retrospective cases under neutral ids; {_NEVER}")

def _preflight_register(x, card, card_path):
    """Every refusal that does not need the model's output, checked before any money is spent: the
    retrospective rule, then the ledger itself (it must pass verify() and not already hold an outcome for
    this claim)."""
    _refuse_retrospective(card.claim_id, [x.base_rates, DEFAULT_KILL_LOG],
                          [getattr(x, "id_map", None), DEFAULT_ID_MAP], card_path)
    if not ledger.verify(x.ledger):
        raise SystemExit(f"not registered: the ledger {x.ledger} fails verify() (edited, truncated or missing its "
                         ".head file); restore it from git first. Nothing was run and nothing was spent.")
    if any(e.get("kind") == "resolution" and e.get("claim_id") == card.claim_id for e in ledger.read(x.ledger)):
        raise SystemExit(f"not registered: {card.claim_id} is already resolved in {x.ledger}; a forecast must come "
                         "before the outcome. Nothing was run and nothing was spent.")

def _refuse_incomplete(r, what, out):
    """Refuse to register a run that is not a full forecast of its kind (after the run, before the ledger)."""
    if r.get("refusals"):
        raise SystemExit(f"not registered: the model refused a call, so it is not a full {what} forecast "
                         f"(report saved in {out})")
    if r.get("served_mismatches"):
        raise SystemExit(f"not registered: a different model served the run than the one requested, so it is not a "
                         f"{what} forecast (report saved in {out})")
    if r["budget_stopped"]:
        raise SystemExit(f"not registered: the run was stopped by the budget cap, so it is not a full {what} "
                         f"forecast (report saved in {out})")
    if r.get("degraded") or r.get("judge_fallback"):
        why = r.get("degraded_reason") or "the judge's output was unusable, so the critiques were merged mechanically"
        raise SystemExit(f"not registered: degraded run ({why}), so it is not a full {what} forecast "
                         f"(report saved in {out})")
    if r["p_kill"] is None:
        raise SystemExit(f"not registered: no valid model output, so there is no forecast (report saved in {out})")

def _register(x, card, r, source, out, markdown=None):
    """Write the forecast (committing the whole card's hash), then mark the saved report as registered."""
    try:
        ledger.register(x.ledger, card.claim_id, card.claim_text, card.claim_type, r["p_kill"], r["cause_probs"],
                        source=source, card=card.to_dict())
    except ValueError as e:
        raise SystemExit(f"not registered: {' '.join(str(e).split())} (report saved in {out})")
    r["registered"] = True
    panel.rewrite_report(out, r, markdown)

def _max_tokens(x, cmd):
    try:
        return panel.parse_max_tokens(x.max_tokens)
    except ValueError as e:
        raise SystemExit(f"{cmd}: {e}")

def _calibrate(x):
    from . import calibrate
    mt = _max_tokens(x, "calibrate")
    try:
        summary = calibrate.calibrate(x.cards, [a.strip() for a in x.arms.split(",") if a.strip()], x.repeats,
                                      x.budget, x.total_budget, x.out, x.dry_run, x.base_rates,
                                      x.critic_model, x.judge_model, id_map=x.id_map, grade=x.grade,
                                      grader_model=x.grader_model, outcome_notes=x.outcome_notes, resume=x.resume,
                                      allow_partial=x.allow_partial, estimate=x.estimate, max_tokens=mt)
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
        _preflight_register(x, card, x.card)
    mt = _max_tokens(x, "panel")
    if x.arm in panel.NO_CALL_ARMS:
        prov = None  # no model calls
    else:
        try:
            prov = providers.dry_run_provider() if x.dry_run else providers.AnthropicProvider()
        except RuntimeError as e:  # missing package or key: one line, no traceback
            raise SystemExit(f"panel: {e}")
    out = x.out or os.path.join("runs", f"{card.claim_id}-{x.arm}")
    try:
        r = panel.run_kill(card, prov, x.critic_model, x.judge_model, budget_usd=x.budget,
                           out_dir=out, arm=x.arm, verify_citations=x.verify, base_pool=_pool(x.base_rates, card.claim_id),
                           max_tokens=mt)
    except providers.FatalProviderError as e:  # wrong key or model id: one line, no traceback
        raise SystemExit(f"panel: aborted, the API refused the key or model (HTTP {e.status}: {' '.join(str(e).split())})")
    if x.register:
        _refuse_incomplete(r, x.arm, out)
        _register(x, card, r, ("base:leave-one-out" if x.arm == "base" else "base:constant-0.5" if x.arm == "half" else
                               f"panel:{x.arm}:{r['models']['critic'] or x.critic_model}+{r['models']['judge']}"), out)
    top = sc.top_cause(r["cause_probs"])
    summary = {"claim_id": card.claim_id, "arm": x.arm, "p_kill": r["p_kill"], "top_cause": top,
               "n_objections": len(r["objections"]), "cost_usd": round(r["cost_usd"], 6),
               "budget_stopped": r["budget_stopped"], "registered": x.register, "out": out}
    print(json.dumps(summary))
    return summary

def _check(x):
    """P3 production use: objections first; p_kill is logged (with --register) only for the P1 test."""
    from . import check, providers
    from .schema import load_card
    if x.dry_run and x.register:
        raise SystemExit("--dry-run cannot be combined with --register: canned output is never written to the ledger")
    mode = check.mode(x.deep)
    budget = check.BUDGET[mode] if x.budget is None else x.budget
    if not math.isfinite(budget) or budget <= 0:
        raise SystemExit("--budget must be a finite number greater than 0")
    mt = _max_tokens(x, "check")
    try:
        card = load_card(x.card)
    except (ValueError, OSError) as e:
        raise SystemExit(f"check: {e}")
    if x.register:  # checked before any money is spent
        _preflight_register(x, card, x.card)
    try:
        prov = providers.dry_run_provider() if x.dry_run else providers.AnthropicProvider()
    except RuntimeError as e:  # missing package or key: one line, no traceback
        raise SystemExit(f"check: {e}")
    out = x.out or os.path.join("runs", f"{card.claim_id}-check-{mode}")
    try:
        r = check.run_check(card, prov, deep=x.deep, budget=budget, out_dir=out,
                            base_pool=_pool(x.base_rates, card.claim_id), max_tokens=mt, verify_citations=x.verify)
    except providers.FatalProviderError as e:
        raise SystemExit(f"check: aborted, the API refused the key or model (HTTP {e.status}: {' '.join(str(e).split())})")
    if x.register:
        _refuse_incomplete(r, mode, out)
        _register(x, card, r, check.ledger_source(r), out, markdown=check.check_markdown)
    summary = {"claim_id": card.claim_id, "check": mode, "n_objections": len(r["objections"]),
               "p_kill_logged_unvalidated": r["p_kill"], "cost_usd": round(r["cost_usd"], 6),
               "budget_usd": budget, "budget_stopped": r["budget_stopped"], "registered": x.register,
               "source": check.ledger_source(r) if x.register else None,
               "report": os.path.join(out, "report.md"), "out": out}
    print(json.dumps(summary))
    return summary

def _model_shadow(x):
    """P5: one lean call on the shadow model. Writes only to shadow_p5.jsonl."""
    from . import providers, shadow
    from .schema import load_card
    if x.dry_run and x.register:
        raise SystemExit("--dry-run cannot be combined with --register: canned output is never written to the ledger")
    try:
        card = load_card(x.card)
    except (ValueError, OSError) as e:
        raise SystemExit(f"model-shadow: {e}")
    path = shadow.shadow_path(x.ledger)
    if x.register:  # checked before any money is spent
        _preflight_register(x, card, x.card)
        shadow.check_eligible(x.ledger, path, card)
    try:
        prov = providers.dry_run_provider() if x.dry_run else providers.AnthropicProvider()
    except RuntimeError as e:
        raise SystemExit(f"model-shadow: {e}")
    out = x.out or os.path.join("runs", f"{card.claim_id}-model-shadow")
    pool = shadow.base_pool(x.ledger, card, _pool(x.base_rates, card.claim_id))  # before any money is spent
    try:
        r = shadow.run(card, prov, out_dir=out, base_pool=pool)
    except providers.FatalProviderError as e:
        raise SystemExit(f"model-shadow: aborted, the API refused the key or model (HTTP {e.status}: {' '.join(str(e).split())})")
    if x.register:
        _refuse_incomplete(r, "P5 shadow", out)
        if r["truncated_calls"]:
            raise SystemExit(f"not registered: a reply was cut off at the length limit (report saved in {out})")
        if any(not c["served"] for c in r["model_calls"]):
            raise SystemExit(f"not registered: the served model is unknown (report saved in {out})")
        shadow.check_eligible(x.ledger, path, card)  # the claim may have been resolved during the call
        _register(argparse.Namespace(ledger=path), card, r, shadow.SOURCE, out, markdown=shadow.markdown)
    summary = {"claim_id": card.claim_id, "arm": "p5_model_shadow", "model": shadow.MODEL,
               "p_kill_shadow_unvalidated": r["p_kill"], "cost_usd": round(r["cost_usd"], 6),
               "budget_stopped": r["budget_stopped"], "registered": x.register, "out": out}
    print(json.dumps(summary))
    return summary

def _grader_control(x):
    from . import grader_control
    mt = _max_tokens(x, "grader-control")
    try:
        s = grader_control.grader_control(x.runs, x.outcome_notes, id_map=x.id_map, base_rates_csv=x.base_rates,
                                          budget=x.budget, dry_run=x.dry_run, grader_model=x.grader_model,
                                          out=x.out, max_tokens=mt)
    except (ValueError, RuntimeError, OSError) as e:
        raise SystemExit(f"grader-control: {e}")
    print(json.dumps({"arms": s["arms"], "cost_usd": s["cost_usd"], "budget_stopped": s["budget_stopped"],
                      "out": s["out"]}, indent=1))
    return s

def entry():
    """Console script. main() returns its result (for tests and library use); a console script must not
    hand that to sys.exit, which would print it and exit with status 1, failing CI steps that succeeded."""
    main()
    return 0

if __name__ == "__main__":
    main()
