"""Shadow arm (protocol P4): a deterministic post-processor that turns a lean check's own ranked
objections into a second probability. No model calls, no network. It writes only to its own
hash-chained ledger (ledger/shadow.jsonl) and only ever reads the official ledger.
"""
import hashlib, json, math, os, random
from . import ledger

# Fixed by PROTOCOL.md P4 (8 Dec 2026). Not tuned on any outcome; a different rule is a new amendment.
SEVERITY_WEIGHT = 0.06   # p_obj = 1 - prod(1 - 0.06 * s_i)
W_OFFICIAL = 0.5         # p_shadow = 0.5 * p_kill + 0.5 * p_obj
W_OBJECTIONS = 0.5
CLIP_LOW, CLIP_HIGH = 0.05, 0.95
TOP_N = 5
SOURCE = "shadow:p4:objection-weighted"
MIN_CLAIMS = 20
BOOTSTRAP_N, BOOTSTRAP_SEED = 10000, 20261208
P4_NOTE = ("P4: exploratory until 20 shadow-eligible resolved claims; never quote as skill before 20. "
           "The shadow arm replaces the official arm only by a new amendment, if better on the paired interval.")

class ShadowRefused(ValueError):
    """A shadow forecast or score was refused (message is one plain line)."""

def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

def shadow_p(report):
    """Return {"p_shadow", "p_obj", "p_kill", "n_objections"} for a lean-check report dict.
    Uses the first TOP_N objections in the report's own ranked order. Refuses (raises) when p_kill
    is missing or there are no objections; never guesses."""
    if not isinstance(report, dict):
        raise ShadowRefused("report must be a dict (the report.json of a check)")
    p_kill = report.get("p_kill")
    if p_kill is None:
        raise ShadowRefused("report has no p_kill (no valid model output); refusing to guess")
    if not _num(p_kill) or not 0.0 <= p_kill <= 1.0:
        raise ShadowRefused(f"report p_kill must be a number between 0 and 1, got {p_kill!r}")
    objs = report.get("objections")
    if not isinstance(objs, list) or not objs:
        raise ShadowRefused("report has no objections; refusing to guess")
    used = objs[:TOP_N]
    keep = 1.0
    for i, o in enumerate(used, 1):
        s = o.get("severity") if isinstance(o, dict) else None
        if isinstance(s, bool) or not isinstance(s, int) or not 1 <= s <= 5:
            raise ShadowRefused(f"objection {i} severity must be an integer 1 to 5, got {s!r}")
        keep *= 1.0 - SEVERITY_WEIGHT * s
    p_obj = 1.0 - keep
    p_shadow = min(CLIP_HIGH, max(CLIP_LOW, W_OFFICIAL * p_kill + W_OBJECTIONS * p_obj))
    return {"p_shadow": p_shadow, "p_obj": p_obj, "p_kill": p_kill, "n_objections": len(used)}

def _official_forecast(entries, claim_id):
    """The latest prospective forecast for the claim in the official ledger, or None."""
    found = [e for e in entries if e.get("kind") == "forecast" and e.get("claim_id") == claim_id
             and e.get("mode") == "prospective"]
    return found[-1] if found else None

def _resolved(entries, claim_id):
    return any(e.get("kind") == "resolution" and e.get("claim_id") == claim_id for e in entries)

def record(report_path, shadow_ledger, official_ledger, replay=False, when=None):
    """Compute and append one shadow_forecast entry. Reads official_ledger, never writes it.
    Returns the entry. Raises ShadowRefused when P4 eligibility fails (unless replay)."""
    with open(report_path, "rb") as f:
        raw = f.read()
    try:
        report = json.loads(raw)
    except ValueError as e:
        raise ShadowRefused(f"cannot read {report_path} as JSON ({e})") from None
    calc = shadow_p(report)
    claim_id = report.get("claim_id")
    if not isinstance(claim_id, str) or not claim_id:
        raise ShadowRefused("report has no claim_id")
    off_entries = ledger.read(official_ledger)
    off = _official_forecast(off_entries, claim_id)
    existing = ledger.read(shadow_ledger)
    if not replay:
        if not ledger.verify(official_ledger):
            raise ShadowRefused(f"the official ledger {official_ledger} fails verify(); cannot check eligibility")
        if off is None:
            raise ShadowRefused(f"{claim_id} has no registered official forecast in {official_ledger}; "
                                "a shadow forecast needs one (use --replay for a labelled replay)")
        if _resolved(off_entries, claim_id):
            raise ShadowRefused(f"{claim_id} is already resolved in {official_ledger}; a shadow forecast must "
                                "come before the outcome (use --replay for a labelled replay)")
        if abs(float(off["p_kill"]) - calc["p_kill"]) > 1e-9:
            raise ShadowRefused(f"report p_kill {calc['p_kill']} does not match the official forecast "
                                f"{off['p_kill']} for {claim_id}; this is not the report of that forecast run")
        if any(e.get("kind") == "shadow_forecast" and e.get("claim_id") == claim_id and not e.get("replay")
               for e in existing):
            raise ShadowRefused(f"{claim_id} already has a shadow forecast in {shadow_ledger}; one per claim")
    entry = {"kind": "shadow_forecast", "claim_id": claim_id,
             "card_sha256": off.get("card_sha256") if off else None,
             "official_p_kill": off["p_kill"] if (off and not replay) else calc["p_kill"],
             "p_obj": calc["p_obj"], "p_shadow": calc["p_shadow"],
             "n_objections": calc["n_objections"],
             "cause_probs": off["cause_probs"] if off else report.get("cause_probs"),
             "source": SOURCE, "report_sha256": hashlib.sha256(raw).hexdigest(),
             "replay": bool(replay), "time": when or ledger._now()}
    ledger._check_when(existing, entry["time"], ordered=True)
    return ledger._append(shadow_ledger, entry)

def _brier(ps, ys):
    return sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ys)

def shadow_score(official_ledger, shadow_ledger, n_boot=BOOTSTRAP_N, seed=BOOTSTRAP_SEED):
    """Brier of p_shadow and of the official p_kill on the claims that are resolved in the official ledger
    and have a non-replay shadow entry committed before the resolution. Replay entries are never scored.
    diff = Brier(shadow) - Brier(official); negative favours the shadow arm. Paired bootstrap 95% interval."""
    if not ledger.verify(shadow_ledger):
        raise ShadowRefused(f"the shadow ledger {shadow_ledger} fails verify()")
    off = ledger.read(official_ledger)
    res = {e["claim_id"]: e for e in off if e.get("kind") == "resolution"}
    sh = {}
    for e in ledger.read(shadow_ledger):
        if e.get("kind") == "shadow_forecast" and not e.get("replay") and e["claim_id"] not in sh:
            sh[e["claim_id"]] = e
    ps, po, ys, ids = [], [], [], []
    for cid, e in sh.items():
        r, f = res.get(cid), _official_forecast(off, cid)
        if r is None or f is None:
            continue
        try:
            if ledger.parse_time(e["time"]) > ledger.parse_time(r["time"]):
                continue
        except ValueError:
            continue
        ids.append(cid); ps.append(e["p_shadow"]); po.append(f["p_kill"]); ys.append(1.0 if r["killed"] else 0.0)
    n = len(ids)
    out = {"n": n, "claims": ids, "note": P4_NOTE, "exploratory": n < MIN_CLAIMS}
    if n == 0:
        return out
    b_s, b_o = _brier(ps, ys), _brier(po, ys)
    d = [(a - y) ** 2 - (b - y) ** 2 for a, b, y in zip(ps, po, ys)]
    rng = random.Random(seed)
    means = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    lo, hi = means[int(0.025 * n_boot)], means[min(n_boot - 1, int(0.975 * n_boot))]
    out.update({"brier_shadow": b_s, "brier_official": b_o, "brier_diff_shadow_minus_official": b_s - b_o,
                "diff_ci95": [lo, hi], "bootstrap": {"resamples": n_boot, "seed": seed}})
    return out
