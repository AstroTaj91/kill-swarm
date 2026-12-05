"""Score forecasts: Brier score, and skill against the base rate alone."""
import csv, os
from datetime import datetime, timezone
from . import ledger

def base_rates(rows, alpha=1.0):
    """Laplace-smoothed kill rate per claim type, and overall, from resolved cases.

    rows: iterable of dicts with claim_type and killed (bool).
    """
    counts = {}
    for r in rows:
        for key in (r["claim_type"], "_all"):
            k, n = counts.get(key, (0, 0))
            counts[key] = (k + int(r["killed"]), n + 1)
    return {key: (k + alpha) / (n + 2 * alpha) for key, (k, n) in counts.items()}

def load_seed(path):
    """Retrospective cases from a kill_log CSV: dicts with case_id, claim_type, killed (bool)
    and resolved (aware datetime at 00:00 UTC, or None when the date is missing/unreadable)."""
    out = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            resolved = None
            try:
                t = datetime.fromisoformat((r.get("resolved") or "").strip())
                resolved = t if t.tzinfo else t.replace(tzinfo=timezone.utc)
            except ValueError:
                pass
            out.append({"case_id": r.get("case_id", ""), "claim_type": r["claim_type"],
                        "killed": r["killed"] == "yes", "resolved": resolved,
                        "cause": (r.get("cause") or "").strip() or None})
    return out

def loo_pool(rows, claim_id):
    """Leave-one-out pool for one claim: drops the claim's own row and, when that row has a
    resolved date, every case not resolved strictly before it."""
    own = [r for r in rows if r["case_id"] == claim_id]
    rows = [r for r in rows if r["case_id"] != claim_id]
    cutoff = own[0]["resolved"] if own else None
    if cutoff is not None:
        rows = [r for r in rows if r["resolved"] is not None and r["resolved"] < cutoff]
    return rows

def score(path, source=None, mode="prospective", prior=0.5, seed_csv=None):
    """Brier score of the latest forecast per claim from `source`, versus a running
    base rate built only from claims resolved earlier (no peeking). If seed_csv is given, the
    running base rate starts from its retrospective cases resolved before each forecast's
    resolution (cases with no resolved date are left out; the claim's own row is left out)."""
    entries = ledger.read(path)
    res = {e["claim_id"]: e for e in entries if e["kind"] == "resolution"}
    seed = load_seed(seed_csv) if seed_csv else []
    latest = {}
    for e in entries:
        if (e["kind"] == "forecast" and e["mode"] == mode
                and (source is None or e["source"] == source)
                and e["claim_id"] in res):
            try:  # compare as real instants, not strings
                ok = ledger.parse_time(e["time"]) <= ledger.parse_time(res[e["claim_id"]]["time"])
            except ValueError:
                ok = False
            if ok:
                latest[e["claim_id"]] = e
    rtime = lambda e: ledger.parse_time(res[e["claim_id"]]["time"])
    done = sorted(latest.values(), key=rtime)
    seen, bs, bs_base, cause_hits, kills = [], 0.0, 0.0, 0, 0
    for f in done:
        r = res[f["claim_id"]]
        y = 1.0 if r["killed"] else 0.0
        pool = seen + [c for c in seed if c["resolved"] is not None and c["resolved"] < rtime(f)
                       and c["case_id"] != f["claim_id"]]
        rates = base_rates(pool) if pool else {}
        p_base = rates.get(f["claim_type"], rates.get("_all", prior))
        bs += (f["p_kill"] - y) ** 2
        bs_base += (p_base - y) ** 2
        if r["killed"]:
            kills += 1
            top = max(f["cause_probs"], key=f["cause_probs"].get) if f["cause_probs"] else None
            cause_hits += int(top == r["cause"])
        seen.append({"claim_type": f["claim_type"], "killed": r["killed"]})
    n = len(done)
    baseline = (f"running base rate seeded with {seed_csv} (only cases resolved before each resolution) "
                "plus earlier ledger resolutions" if seed_csv else
                "running base rate from earlier ledger resolutions only (no seed)")
    if n == 0:
        return {"n": 0, "baseline": baseline}
    out = {"n": n, "brier": bs / n, "brier_base_rate": bs_base / n,
           "kills": kills, "top_cause_hits": cause_hits, "baseline": baseline}
    out["skill_vs_base_rate"] = 1 - out["brier"] / out["brier_base_rate"] if bs_base else None
    return out
