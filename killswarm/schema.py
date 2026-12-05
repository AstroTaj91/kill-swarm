"""Claim cards and critic outputs: small plain validators, JSON only."""
import json, re
from dataclasses import dataclass, field, asdict
from . import ledger

CAUSES = ledger.CAUSES
MIN_TEST_CHARS = 15
SAFE_ID = re.compile(r"[A-Za-z0-9._-]+")

@dataclass
class ClaimCard:
    claim_id: str
    claim_text: str
    claim_type: str
    measurable: str = ""
    evidence: list = field(default_factory=list)
    prior_work: list = field(default_factory=list)
    data_sources: list = field(default_factory=list)
    method: str = ""  # optional: how the claim was (or will be) checked; shown to critics and judge

    def to_dict(self):
        """The card as critics see it. An empty method is left out, so cards written before the
        field existed give exactly the same prompt as before."""
        d = asdict(self)
        if not d["method"]:
            del d["method"]
        return d

def load_card(path):
    with open(path) as f:
        d = json.load(f)
    missing = [k for k in ("claim_id", "claim_text", "claim_type") if not d.get(k)]
    if missing:
        raise ValueError(f"claim card missing: {missing}")
    known = set(ClaimCard.__dataclass_fields__)
    extra = set(d) - known
    if extra:
        raise ValueError(f"claim card has unknown fields: {sorted(extra)}")
    for k in ("evidence", "prior_work", "data_sources"):
        if not isinstance(d.get(k, []), list) or not all(isinstance(s, str) for s in d.get(k, [])):
            raise ValueError(f"claim card field {k} must be a list of strings")
    for k in ("measurable", "method"):
        if not isinstance(d.get(k, ""), str):
            raise ValueError(f"claim card field {k} must be a string")
    cid = d["claim_id"]
    if not isinstance(cid, str) or not SAFE_ID.fullmatch(cid) or set(cid) <= {"."}:
        raise ValueError("claim_id may only contain letters, digits, dot, dash and underscore (and not be only dots)")
    return ClaimCard(**d)

def is_vague(test):
    return not isinstance(test, str) or len(test.strip()) < MIN_TEST_CHARS

def validate_critique(obj):
    """Return (critique, errors). critique is a clean dict, or None if errors.

    Accepts an extra integer `raised_by` on objections (used by the judge).
    cause_probs are renormalised if the sum is within 0.05 of 1; missing causes are 0.
    """
    errors = []
    if not isinstance(obj, dict):
        return None, ["top level must be a JSON object"]
    p = obj.get("p_kill")
    if isinstance(p, bool) or not isinstance(p, (int, float)) or not 0 <= p <= 1:
        errors.append("p_kill must be a number between 0 and 1")
    cp = obj.get("cause_probs")
    clean_cp = None
    if not isinstance(cp, dict):
        errors.append("cause_probs must be an object over the fixed cause list")
    else:
        bad = sorted(set(cp) - set(CAUSES))
        vals_ok = all(isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 for v in cp.values())
        if bad:
            errors.append(f"unknown causes in cause_probs: {bad}")
        if not vals_ok:
            errors.append("cause_probs values must be numbers >= 0")
        if not bad and vals_ok:
            total = sum(cp.values())
            if abs(total - 1.0) > 0.05:
                errors.append(f"cause_probs must sum to 1 (got {total:.3f})")
            else:
                clean_cp = {c: cp.get(c, 0.0) / total for c in CAUSES}
    objs = obj.get("objections")
    clean_objs = []
    if not isinstance(objs, list):
        errors.append("objections must be a list")
    else:
        for i, o in enumerate(objs):
            if not isinstance(o, dict):
                errors.append(f"objection {i} must be an object"); continue
            e0 = len(errors)
            if not isinstance(o.get("text"), str) or not o["text"].strip():
                errors.append(f"objection {i}: text must be a non-empty string")
            if o.get("cause") not in CAUSES:
                errors.append(f"objection {i}: cause must be one of {CAUSES}")
            sev = o.get("severity")
            if isinstance(sev, bool) or not isinstance(sev, int) or not 1 <= sev <= 5:
                errors.append(f"objection {i}: severity must be an integer 1 to 5")
            cites = o.get("citations", [])
            if not isinstance(cites, list) or not all(isinstance(c, str) for c in cites):
                errors.append(f"objection {i}: citations must be a list of strings")
            rb = o.get("raised_by", 1)
            if isinstance(rb, bool) or not isinstance(rb, int) or rb < 1:
                errors.append(f"objection {i}: raised_by must be an integer >= 1")
            test = o.get("test", "")
            if not isinstance(test, str):
                errors.append(f"objection {i}: test must be a string")
            if len(errors) == e0:
                clean_objs.append({"text": o["text"].strip(), "cause": o["cause"], "severity": sev,
                                   "test": test.strip(), "citations": list(cites), "raised_by": rb,
                                   "vague": is_vague(test)})
    if errors:
        return None, errors
    return {"p_kill": float(p), "cause_probs": clean_cp, "objections": clean_objs}, []
