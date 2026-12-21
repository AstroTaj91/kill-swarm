"""`killswarm check` (protocol P3): an objection generator first.

Lean (default): one call on claude-opus-5-5, the "single" arm of calibration 1. Deep: the persona panel
(claude-haiku-5-5 critics, claude-opus-5-5 judge), for claims going public. The report lists the
objections first, each with its cause and the test that would settle it. p_kill is logged for the P1
prospective test only and is shown as an unvalidated number, never as a verdict.
"""
from . import panel

LEAN_MODEL = "claude-opus-5-5"
DEEP_CRITIC_MODEL = "claude-haiku-5-5"
DEEP_JUDGE_MODEL = "claude-opus-5-5"
# Hard caps in USD. v0.1.1 raised lean from 0.25 to 0.50 (P3-A1): the cap reserves the worst case of every
# attempt the live provider may make (3), and the one repair of a reply cut off at max_tokens (twice the
# output room, with the cut reply in its prompt) reserves about 0.37 on its own, so under 0.25 that repair
# was always refused after the first call had been paid for. A typical lean check still costs about 0.05.
BUDGET = {"lean": 0.50, "deep": 0.50}
ARM = {"lean": "single", "deep": "panel"}
MODE_OF_ARM = {v: k for k, v in ARM.items()}
FORECAST_CAVEAT = "calibration 1 found these forecasts no better than 50/50"

def mode(deep):
    return "deep" if deep else "lean"

def ledger_source(report):
    """Ledger source for a check forecast: check:lean:<model> or check:deep:<critic>+<judge>."""
    m = MODE_OF_ARM[report["arm"]]
    if m == "lean":
        return f"check:lean:{report['models']['judge']}"
    return f"check:deep:{report['models']['critic']}+{report['models']['judge']}"

def forecast_line(p_kill, registered=False):
    """The forecast line of report.md. It says "Registered" only when the forecast was actually written to
    the ledger (`--register`, after every refusal check passed); otherwise "not registered"."""
    shown = "none (no valid model output)" if p_kill is None else f"{p_kill:.2f}"
    lead = "Registered forecast (unvalidated)" if registered else "Forecast (unvalidated, not registered)"
    return f"{lead}: p_kill = {shown} — {FORECAST_CAVEAT}"

def forecast_note(registered=False):
    if registered:
        return ("This number is in the ledger only for the prospective test in PROTOCOL.md (P1); "
                "it is not a verdict.")
    return ("This number was not written to the ledger; with `--register` it would be logged only for the "
            "prospective test in PROTOCOL.md (P1). It is not a verdict.")

def run_check(card, provider, deep=False, budget=None, out_dir=None, base_pool=None, max_tokens=None,
              verify_citations=False):
    """One check. budget: USD hard cap (default BUDGET: 0.50 lean, 0.50 deep). Returns the panel report."""
    m = mode(deep)
    return panel.run_kill(card, provider, DEEP_CRITIC_MODEL, DEEP_JUDGE_MODEL if deep else LEAN_MODEL,
                          budget_usd=BUDGET[m] if budget is None else budget, out_dir=out_dir, arm=ARM[m],
                          verify_citations=verify_citations, base_pool=base_pool, max_tokens=max_tokens,
                          markdown=check_markdown)

def check_markdown(r):
    """report.md, top to bottom: header; ranked objections with cause and settling test (the product);
    the forecast with its caveat (marked registered only if it was written to the ledger); run notes; cost."""
    m = MODE_OF_ARM.get(r["arm"], r["arm"])
    models = (r["models"]["judge"] if m == "lean" else f"{r['models']['critic']} critics, {r['models']['judge']} judge")
    L = [panel.HEADER, "", f"# Kill Swarm check: {r['claim_id']} ({m}, {models})", "",
         "## Objections, most serious first"]
    for i, o in enumerate(r["objections"], 1):
        by = f", raised by {o['raised_by']} of {r['critics_valid']} critics" if m == "deep" else ""
        L += [f"{i}. {o['text']}",
              f"   - Cause: {o['cause']} (severity {o['severity']} of 5{by})",
              f"   - Test that would settle it: {o['test']}"]
        if o["citations"]:
            L.append("   - Citations (check them): " + "; ".join(o["citations"]))
    if not r["objections"]:
        L.append("No objection came with a concrete test.")
    if r["vague"]:
        L += ["", "### Raised without a concrete test (not ranked)"]
        L += [f"- [{o['cause']}] {o['text']}" for o in r["vague"]]
    reg = bool(r.get("registered"))
    L += ["", "---", "", forecast_line(r["p_kill"], reg), "", forecast_note(reg)]
    notes = []
    if r["budget_stopped"]:
        notes.append("BUDGET STOPPED: a call was refused by the cost cap; this check is incomplete and cannot be registered.")
    if r.get("judge_fallback"):
        notes.append("The judge's output was unusable; the critiques were merged mechanically.")
    if r.get("degraded"):
        notes.append(f"Degraded run: {r['degraded_reason']}.")
    notes += panel.model_notes(r)
    notes += [f"Dropped {d['critic']}: {'; '.join(d['errors'])}" for d in r["critics_dropped"]]
    notes += [f"Unverified citation: {c}" for c in r["unverified_citations"]]
    if notes:
        L += ["", "## Run notes"] + [f"- {n}" for n in notes]
    L += ["", "## Cost", panel.cost_line(r)]
    return "\n".join(L) + "\n"
