"""Shadow arm (protocol P4): a deterministic post-processor that turns a lean check's own ranked
objections into a second probability. No model calls, no network. It writes only to its own
hash-chained ledger (ledger/shadow.jsonl) and only ever reads the official ledger.
"""
import hashlib, json, math, os, random
from datetime import timedelta
from . import ledger

# Fixed by PROTOCOL.md P4 (8 Dec 2026). Not tuned on any outcome; a different rule is a new amendment.
SEVERITY_WEIGHT = 0.06   # p_obj = 1 - prod(1 - 0.06 * s_i)
W_OFFICIAL = 0.5         # p_shadow = 0.5 * p_kill + 0.5 * p_obj
W_OBJECTIONS = 0.5
CLIP_LOW, CLIP_HIGH = 0.05, 0.95
TOP_N = 5
SOURCE = "shadow:p4:objection-weighted"
MIN_CLAIMS = 20
MAX_FUTURE = timedelta(minutes=10)   # a non-replay entry may not be stamped further ahead than this
BOOTSTRAP_N, BOOTSTRAP_SEED = 10000, 20261208
P4_NOTE = ("P4: exploratory until 20 shadow-eligible resolved claims; never quote as skill before 20. "
           "The shadow arm replaces the official arm only by a new amendment, if better on the paired interval.")

class ShadowRefused(ValueError):
    """A shadow forecast or score was refused (message is one plain line)."""

def _now():
    """The clock for default entry times and the future bound (one place, so tests can fix it)."""
    return ledger._now()

def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

def shadow_p(report):
    """Return {"p_shadow", "p_obj", "p_kill", "n_objections"} for a lean-check report dict.
    Uses the first TOP_N objections in the report's own ranked order. Follows the P4 formula as written:
    with no objections the empty product is 1, so p_obj = 0 and p_shadow = 0.5 * p_kill (clipped).
    Refuses (raises) when p_kill is missing or the objections list is absent; never guesses."""
    if not isinstance(report, dict):
        raise ShadowRefused("report must be a dict (the report.json of a check)")
    p_kill = report.get("p_kill")
    if p_kill is None:
        raise ShadowRefused("report has no p_kill (no valid model output); refusing to guess")
    if not _num(p_kill) or not 0.0 <= p_kill <= 1.0:
        raise ShadowRefused(f"report p_kill must be a number between 0 and 1, got {p_kill!r}")
    objs = report.get("objections")
    if not isinstance(objs, list):
        raise ShadowRefused("report has no objections list; refusing to guess")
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

def _same_file(a, b):
    """True when two paths name the same file: equal after resolving links and '..', or the same inode."""
    if os.path.realpath(a) == os.path.realpath(b):
        return True
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False

def _t(value, what):
    try:
        return ledger.parse_time(value)
    except ValueError as e:
        raise ShadowRefused(f"{what}: {e}") from None

def _resolved(entries, claim_id):
    return any(e.get("kind") == "resolution" and e.get("claim_id") == claim_id for e in entries)

def _check_card(report_path, off):
    """The run's card.json (written beside report.json by the panel) must hash to the official card_sha256."""
    cp = os.path.join(os.path.dirname(os.path.abspath(report_path)), "card.json")
    if not os.path.exists(cp):
        raise ShadowRefused(f"no card.json beside {report_path}; cannot confirm the card is the one registered")
    want = off.get("card_sha256")
    if not isinstance(want, str):
        raise ShadowRefused("the official forecast has no card_sha256; cannot confirm the card is the one registered")
    try:
        with open(cp, "rb") as f:
            card = json.loads(f.read())
    except ValueError as e:
        raise ShadowRefused(f"cannot read {cp} as JSON ({e})") from None
    if not isinstance(card, dict) or ledger.card_sha256(card) != want:
        raise ShadowRefused(f"{cp} does not hash to the official card_sha256 for {off.get('claim_id')}; "
                            "the card changed after the forecast")

def record(report_path, shadow_ledger, official_ledger, replay=False, when=None):
    """Compute and append one shadow_forecast entry. Reads official_ledger, never writes it.
    Returns the entry. Raises ShadowRefused when P4 eligibility fails (unless replay)."""
    if _same_file(shadow_ledger, official_ledger):
        raise ShadowRefused(f"the shadow ledger {shadow_ledger} is the official ledger {official_ledger}; "
                            "shadow forecasts never go to the official ledger")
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
    when = when or _now()
    t_when = _t(when, "entry time")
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
        if report.get("registered") is not True:
            raise ShadowRefused(f"report for {claim_id} is not marked registered; only the run that was written "
                                "to the official ledger can be post-processed")
        _check_card(report_path, off)
        if t_when < _t(off.get("time"), "official forecast time"):
            raise ShadowRefused(f"entry time {when} is earlier than the official forecast ({off.get('time')})")
        if t_when > _t(_now(), "clock") + MAX_FUTURE:
            raise ShadowRefused(f"entry time {when} is more than 10 minutes in the future")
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
             "replay": bool(replay), "time": when}
    if off and not replay:
        entry["official_hash"] = off["hash"]
    ledger._check_when(existing, entry["time"], ordered=True)
    return ledger._append(shadow_ledger, entry)

def _brier(ps, ys):
    return sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ys)

def _pair(off, cid, e):
    """The official forecast a shadow entry is paired with, and how: by the entry's official_hash when it has
    one, else the latest prospective forecast for the claim at or before the shadow entry's time."""
    h = e.get("official_hash")
    if h is not None:
        f = next((x for x in off if x.get("hash") == h), None)
        if (f is None or f.get("kind") != "forecast" or f.get("claim_id") != cid
                or f.get("mode") != "prospective"):
            raise ShadowRefused(f"shadow entry for {cid} names official_hash {h!r}, which is not a prospective "
                                "forecast for that claim in the official ledger")
        return f, "official_hash"
    t = _t(e["time"], f"shadow entry time for {cid}")
    ok = [x for x in off if x.get("kind") == "forecast" and x.get("claim_id") == cid
          and x.get("mode") == "prospective" and _t(x.get("time"), f"official forecast time for {cid}") <= t]
    return (ok[-1] if ok else None), "at_or_before"

def shadow_score(official_ledger, shadow_ledger, n_boot=BOOTSTRAP_N, seed=BOOTSTRAP_SEED):
    """Brier of p_shadow and of the official p_kill on the claims that are resolved in the official ledger
    and have a non-replay shadow entry committed before the resolution. Replay entries are never scored.
    Each shadow entry is paired with the official prospective forecast it was built on (official_hash, or the
    latest one at or before its time). Both ledgers must verify. Malformed entries refuse the whole score.
    diff = Brier(shadow) - Brier(official); negative favours the shadow arm. Paired bootstrap 95% interval."""
    if _same_file(shadow_ledger, official_ledger):
        raise ShadowRefused("the shadow ledger is the official ledger; refusing")
    if not ledger.verify(shadow_ledger):
        raise ShadowRefused(f"the shadow ledger {shadow_ledger} fails verify()")
    if not ledger.verify(official_ledger):
        raise ShadowRefused(f"the official ledger {official_ledger} fails verify(); refusing to score against it")
    off = ledger.read(official_ledger)
    res = {}
    for e in off:
        if e.get("kind") == "resolution":
            if not isinstance(e.get("claim_id"), str) or not isinstance(e.get("killed"), bool):
                raise ShadowRefused("official ledger has a malformed resolution entry")
            _t(e.get("time"), f"resolution time for {e['claim_id']}")
            res[e["claim_id"]] = e
    sh = {}
    for e in ledger.read(shadow_ledger):
        if e.get("kind") != "shadow_forecast" or e.get("replay") is True:
            continue
        cid = e.get("claim_id")
        if (not isinstance(cid, str) or e.get("replay") is not False or not _num(e.get("p_shadow"))
                or not 0.0 <= e["p_shadow"] <= 1.0):
            raise ShadowRefused(f"malformed shadow entry in {shadow_ledger} (claim {cid!r}): needs claim_id, "
                                "replay, a p_shadow in [0, 1] and a time")
        _t(e.get("time"), f"shadow entry time for {cid}")
        sh.setdefault(cid, e)
    ps, po, ys, ids, how, skipped = [], [], [], [], {}, []
    for cid, e in sh.items():
        r = res.get(cid)
        if r is None:
            continue
        if ledger.parse_time(e["time"]) > ledger.parse_time(r["time"]):
            skipped.append({"claim": cid, "reason": "shadow entry committed after the resolution"})
            continue
        f, how_paired = _pair(off, cid, e)
        if f is None:
            skipped.append({"claim": cid, "reason": "no prospective official forecast at or before the shadow entry"})
            continue
        if not _num(f.get("p_kill")):
            raise ShadowRefused(f"official forecast for {cid} has no numeric p_kill")
        ids.append(cid); ps.append(e["p_shadow"]); po.append(f["p_kill"]); ys.append(1.0 if r["killed"] else 0.0)
        how[cid] = how_paired
    n = len(ids)
    out = {"n": n, "claims": ids, "note": P4_NOTE, "exploratory": n < MIN_CLAIMS,
           "official_source": "prospective forecasts of the official ledger, paired by official_hash "
                              "or the latest at or before the shadow entry's time",
           "pairing": how, "excluded": skipped}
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
