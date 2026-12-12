"""Append-only, hash-chained forecast ledger (JSON Lines).

A forecast says, before the outcome is known: the probability a claim dies (p_kill)
and, if it dies, the probability of each cause. Entries are chained by SHA-256 so a
later edit is detectable; the public timestamp is the git commit that adds the line.
"""
import hashlib, json, math, os
from datetime import datetime, timezone

CAUSES = ["statistics", "identifiability", "error_calibration", "prior_art",
          "routine_unpublished", "our_error", "determinism", "other"]

# One plain line per cause, shown with the same wording to critics, the judge (panel.SCHEMA_TEXT) and the
# killer-in-top-5 grader (calibrate.grade_killer_in_top5).
CAUSE_DESCRIPTIONS = {
    "statistics": "The evidence does not survive a proper statistical test: too few data, too many tries, or no effect beyond chance.",
    "identifiability": "The data cannot tell the claimed explanation apart from rival explanations that fit equally well.",
    "error_calibration": "The uncertainties or error bars were wrong, so the apparent signal came from mis-estimated errors.",
    "prior_art": "The result was already published or already known to people in the field.",
    "routine_unpublished": "Professionals already do this as routine practice without publishing it, so it is not a new discovery.",
    "our_error": "A mistake by the claimants themselves, such as a bug, a wrong input or a misread result.",
    "determinism": "The result changes with random seeds, starting points, software versions, settings or run order, so it does not hold as stated.",
    "other": "Any other reason the claim was withdrawn, corrected or shown not to be new.",
}
assert set(CAUSE_DESCRIPTIONS) == set(CAUSES)

def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def _hash(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()

def parse_time(s):
    """ISO 8601 string with a UTC offset -> aware datetime. Raises ValueError otherwise."""
    if not isinstance(s, str):
        raise ValueError(f"time must be an ISO 8601 string, got {s!r}")
    try:
        t = datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(f"time is not ISO 8601: {s!r}") from None
    if t.tzinfo is None or t.utcoffset() is None:
        raise ValueError(f"time needs a UTC offset (e.g. +00:00): {s!r}")
    return t

def _head_path(path):
    return path + ".head"

def read(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]

def verify(path):
    """True if every entry's hash and back-link are intact AND the head file matches.

    The head file (`<ledger>.head`: entry count + last hash) is rewritten on every append,
    so deleting entries from the end is caught as long as the head file is left alone.
    Anyone who can edit both files can still rewrite history; the git history is the
    real public timestamp. Never raises: any malformed content gives False.
    """
    try:
        entries = []
        if os.path.exists(path):
            with open(path) as f:
                entries = [json.loads(line) for line in f if line.strip()]
        prev = "0" * 64
        for e in entries:
            if not isinstance(e, dict) or not isinstance(e.get("prev"), str) or not isinstance(e.get("hash"), str):
                return False
            body = {k: v for k, v in e.items() if k != "hash"}
            if e["prev"] != prev or _hash(body) != e["hash"]:
                return False
            prev = e["hash"]
        hp = _head_path(path)
        if not os.path.exists(hp):
            return not entries  # a non-empty ledger with no head file cannot be checked
        with open(hp) as f:
            head = json.load(f)
        return head == {"count": len(entries), "last_hash": prev}
    except Exception:
        return False

def _append(path, entry):
    # Refuse to write to a ledger that fails verify(): otherwise the head file rewritten below would
    # make a removed or edited tail look intact again (truncation laundered by the next append).
    if not verify(path):
        raise ValueError(f"ledger {path} fails verify() (edited, truncated or missing its .head file); "
                         "refusing to append. Restore it from git before writing.")
    entries = read(path)
    entry["prev"] = entries[-1]["hash"] if entries else "0" * 64
    entry["hash"] = _hash(entry)
    with open(path, "a") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")
    tmp = _head_path(path) + ".tmp"
    with open(tmp, "w") as f:
        json.dump({"count": len(entries) + 1, "last_hash": entry["hash"]}, f)
    os.replace(tmp, _head_path(path))
    return entry

def _check_when(entries, when, ordered):
    t = parse_time(when)
    if ordered and entries:
        try:
            last = parse_time(entries[-1]["time"])
        except (KeyError, ValueError):
            last = None
        if last is not None and t < last:
            raise ValueError(f"time {when} is earlier than the previous entry ({entries[-1]['time']})")

def canonical_json(obj):
    """The canonical JSON text of a card: sorted keys, no spaces, UTF-8 (non-ASCII kept as is)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def card_sha256(card):
    """sha256 of the canonical JSON of a card dict (see canonical_json)."""
    return hashlib.sha256(canonical_json(card).encode("utf-8")).hexdigest()

def register(path, claim_id, claim_text, claim_type, p_kill, cause_probs,
             source="human", mode="prospective", when=None, card=None):
    """Append a forecast. card: the whole claim card as a dict (e.g. ClaimCard.to_dict()); when given, its
    sha256 (card_sha256) is committed beside claim_sha256, so the stated test ("Passes if"), evidence and
    method cannot be changed after the forecast without the change showing."""
    if not 0.0 <= p_kill <= 1.0:
        raise ValueError("p_kill must be between 0 and 1")
    bad = set(cause_probs) - set(CAUSES)
    if bad:
        raise ValueError(f"unknown causes: {sorted(bad)}")
    for k, v in cause_probs.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not 0.0 <= v <= 1.0:
            raise ValueError(f"cause_probs[{k!r}] must be a finite number between 0 and 1")
    if cause_probs and abs(sum(cause_probs.values()) - 1.0) > 1e-6:
        raise ValueError("cause_probs must sum to 1")
    entries = read(path)
    if any(e["kind"] == "resolution" and e["claim_id"] == claim_id for e in entries):
        raise ValueError("claim already resolved; a forecast must come before the outcome")
    if card is not None and not isinstance(card, dict):
        raise ValueError("card must be a dict (the claim card as JSON)")
    when = when or _now()
    _check_when(entries, when, ordered=True)
    entry = {"kind": "forecast", "claim_id": claim_id, "claim_type": claim_type,
             "claim_sha256": hashlib.sha256(claim_text.encode()).hexdigest(),
             "p_kill": p_kill, "cause_probs": cause_probs, "source": source,
             "mode": mode, "time": when}
    if card is not None:
        entry["card_sha256"] = card_sha256(card)
    return _append(path, entry)

def resolve(path, claim_id, killed, cause=None, evidence="", when=None, void=False):
    """Record an outcome. void=True closes a claim whose own card says it is VOID (for example the data
    failed the card's usability rule): neither killed nor survived. A void resolution blocks later
    forecasts like any resolution, and scoring leaves it out (score.score)."""
    if void:
        if killed:
            raise ValueError("a void resolution cannot also be killed")
        if cause is not None:
            raise ValueError("a void resolution takes no cause")
        if not str(evidence).strip():
            raise ValueError("a void resolution needs evidence (which VOID rule of the card applied, and why)")
    if killed and cause not in CAUSES:
        raise ValueError(f"cause must be one of {CAUSES}")
    entries = read(path)
    if any(e["kind"] == "resolution" and e["claim_id"] == claim_id for e in entries):
        raise ValueError("claim already resolved")
    when = when or _now()
    # Same rule as register: not before the previous entry, and not before the latest forecast
    # for this claim (an outcome cannot precede the forecast it resolves). Compared as datetimes.
    _check_when(entries, when, ordered=True)
    t = parse_time(when)
    for e in entries:
        if e.get("kind") == "forecast" and e.get("claim_id") == claim_id:
            try:
                ft = parse_time(e["time"])
            except (KeyError, ValueError):
                continue
            if t < ft:
                raise ValueError(f"time {when} is earlier than the forecast for {claim_id} ({e['time']})")
    entry = {"kind": "resolution", "claim_id": claim_id, "killed": bool(killed),
             "cause": cause if killed else None, "evidence": evidence, "time": when}
    if void:
        entry["void"] = True
    return _append(path, entry)
