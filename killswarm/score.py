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

KILLED_VALUES = {"yes": True, "true": True, "no": False, "false": False}

def parse_killed(v, where=""):
    """yes/no/true/false (any case, surrounding spaces ignored) -> bool; anything else is an error."""
    k = (v or "").strip().lower()
    if k not in KILLED_VALUES:
        raise ValueError(f"killed must be yes, no, true or false{where}, got {v!r}")
    return KILLED_VALUES[k]

def load_seed(path):
    """Retrospective cases from a kill_log CSV: dicts with case_id, claim_type, killed (bool)
    and resolved (aware datetime at 00:00 UTC, or None when the date is missing/unreadable).
    killed must read yes/no/true/false (case-insensitive); anything else raises ValueError."""
    out = []
    with open(path, newline="") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            resolved = None
            try:
                t = datetime.fromisoformat((r.get("resolved") or "").strip())
                resolved = t if t.tzinfo else t.replace(tzinfo=timezone.utc)
            except ValueError:
                pass
            out.append({"case_id": r.get("case_id", ""), "claim_type": r["claim_type"],
                        "killed": parse_killed(r.get("killed"), f" ({path} line {i})"), "resolved": resolved,
                        "cause": (r.get("cause") or "").strip() or None})
    return out

def loo_pool(rows, claim_id):
    """Leave-one-out pool for one claim: drops the claim's own row and every case not resolved
    strictly before it. If the claim has a row but its resolved date is missing or unreadable,
    nothing can be shown to be earlier, so the pool is empty (prior 0.5, uniform causes).
    A claim with no row at all (a prospective claim) gets every other case."""
    own = [r for r in rows if r["case_id"] == claim_id]
    rows = [r for r in rows if r["case_id"] != claim_id]
    if not own:
        return rows
    cutoff = own[0]["resolved"]
    if cutoff is None:
        return []
    return [r for r in rows if r["resolved"] is not None and r["resolved"] < cutoff]

def top_cause(cause_probs, tol=1e-9):
    """The single most likely cause, or None when there is none or the top is tied (a tie names no
    single cause, so it can never score a cause hit)."""
    if not cause_probs:
        return None
    best = max(cause_probs.values())
    tops = [c for c, v in cause_probs.items() if v >= best - tol]
    return tops[0] if len(tops) == 1 else None

def pool_counts(pool, claim_type):
    """Raw counts behind a base rate: (n, killed) for this claim type and overall."""
    same = [r for r in pool if r["claim_type"] == claim_type]
    return {"type_n": len(same), "type_k": sum(bool(r["killed"]) for r in same),
            "all_n": len(pool), "all_k": sum(bool(r["killed"]) for r in pool)}

def score(path, source=None, mode="prospective", prior=0.5, seed_csv=None):
    """Brier score of the latest forecast per claim from `source`, versus a running
    base rate built only from claims resolved earlier (no peeking). If seed_csv is given, the
    running base rate starts from its retrospective cases resolved before each forecast's
    resolution (cases with no resolved date are left out; the claim's own row is left out)."""
    entries = ledger.read(path)
    # Void resolutions (the card's own VOID rule applied) are neither kills nor survivals: never scored.
    res = {e["claim_id"]: e for e in entries if e["kind"] == "resolution" and not e.get("void")}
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
            top = top_cause(f["cause_probs"])
            cause_hits += int(top is not None and top == r["cause"])
        seen.append({"claim_type": f["claim_type"], "killed": r["killed"]})
    n = len(done)
    baseline = (f"running base rate seeded with {seed_csv} (only cases resolved before each resolution) "
                "plus earlier ledger resolutions" if seed_csv else
                "running base rate from earlier ledger resolutions only (no seed)")
    voided = sum(1 for e in entries if e["kind"] == "resolution" and e.get("void"))
    if n == 0:
        return {"n": 0, "voided": voided, "baseline": baseline}
    out = {"n": n, "brier": bs / n, "brier_base_rate": bs_base / n,
           "kills": kills, "top_cause_hits": cause_hits, "voided": voided, "baseline": baseline}
    out["skill_vs_base_rate"] = 1 - out["brier"] / out["brier_base_rate"] if bs_base else None
    return out
