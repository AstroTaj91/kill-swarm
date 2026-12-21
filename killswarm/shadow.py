"""P5 model shadow arm (PROTOCOL.md): the lean check's one call, made on a newer model.

It is never an official forecast. It is written only to shadow_p5.jsonl (its own hash chain), next to the
official ledger, which is only read.
"""
import os, random
from datetime import timezone
from . import check, ledger, panel

MODEL = "claude-opus-5-6"
EFFORT = "medium"
MAX_TOKENS = 6000
BUDGET_USD = 0.50
SOURCE = f"p5:lean:{MODEL}:effort-{EFFORT}"
OFFICIAL_SOURCE = f"check:lean:{check.LEAN_MODEL}"
# `panel --arm single` (swarm-run.yml) sends the same request as the lean check; only this label differs.
OFFICIAL_SOURCES = (OFFICIAL_SOURCE, f"panel:single:{check.DEEP_CRITIC_MODEL}+{check.LEAN_MODEL}")
FILE_NAME = "shadow_p5.jsonl"
MIN_QUOTABLE = 20

def shadow_path(official_path):
    return os.path.join(os.path.dirname(official_path), FILE_NAME)

def _official(entries, claim_id, sha):
    """Official lean forecasts for this claim on exactly this card."""
    return [e for e in entries if e.get("kind") == "forecast" and e.get("claim_id") == claim_id
            and e.get("source") in OFFICIAL_SOURCES and e.get("mode") == "prospective" and e.get("card_sha256") == sha]

def check_eligible(official_path, path, card):
    """Refuse (SystemExit) unless a P5 forecast for this card may be registered. No model call is needed."""
    for p in (official_path, path):
        if not ledger.verify(p):
            raise SystemExit(f"not registered: the ledger {p} fails verify(); restore it from git first")
    entries = ledger.read(official_path)
    if any(e.get("kind") == "resolution" and e.get("claim_id") == card.claim_id for e in entries):
        raise SystemExit(f"not registered: {card.claim_id} is already resolved")
    if not _official(entries, card.claim_id, ledger.card_sha256(card.to_dict())):
        raise SystemExit(f"not registered: {card.claim_id} has no registered official forecast ({' or '.join(OFFICIAL_SOURCES)}) "
                         "with the same card_sha256")
    if any(e.get("claim_id") == card.claim_id for e in ledger.read(path)):
        raise SystemExit(f"not registered: {card.claim_id} already has a P5 entry (one per claim)")

def base_pool(official_path, card, pool):
    """The kill-log cases P5's track-record sentence may use: those resolved before the official forecast.
    pool: score.loo_pool rows, or None. Without an official forecast (only possible for an unregistered run)
    there is no cutoff, so no sentence is sent. Kill-log dates have no time of day (read as UTC days), so a
    case dated on the forecast's own day, or not dated, cannot be placed before or after it: refuse."""
    off = _official(ledger.read(official_path), card.claim_id, ledger.card_sha256(card.to_dict()))
    if not off or pool is None:
        return None
    day = ledger.parse_time(off[-1]["time"]).astimezone(timezone.utc).date()
    unclear = [r["case_id"] for r in pool if r["resolved"] is None or r["resolved"].date() == day]
    if unclear:
        raise SystemExit(f"model-shadow: refused before any model call: cannot establish whether these kill-log "
                         f"cases were resolved before the official forecast ({off[-1]['time']}): {', '.join(unclear)}")
    return [r for r in pool if r["resolved"].date() < day]

def markdown(r):
    state = "Registered in shadow_p5.jsonl." if r.get("registered") else "Not registered."
    return (f"P5 model shadow arm ({MODEL}). Not an official forecast; unvalidated. {state}\n\n"
            + panel.to_markdown(r))

def run(card, provider, out_dir=None, base_pool=None):
    """The official single arm's prompt and procedure (one call, at most one repair), on MODEL."""
    return panel.run_kill(card, provider, judge_model=MODEL, budget_usd=BUDGET_USD, out_dir=out_dir, arm="single",
                          base_pool=base_pool, max_tokens={"single": MAX_TOKENS}, markdown=markdown, effort=EFFORT)

def paired_score(official_path, path, n_boot=10000, seed=0):
    """Brier score of the P5 forecast and of the official lean forecast on the same resolved claims, and a
    paired bootstrap 95% interval of the difference (P5 minus official: below 0 favours the newer model).
    One evaluation point: only the first MIN_QUOTABLE paired claims by resolution time count, one pair per
    claim, so later claims never change the verdict."""
    for p in (official_path, path):
        if not ledger.verify(p):
            raise ValueError(f"ledger {p} fails verify()")
    entries = ledger.read(official_path)
    shadows = [s for s in ledger.read(path) if s.get("kind") == "forecast" and s.get("source") == SOURCE]
    pairs = []
    for r in entries:  # ledger order is resolution order: the ledger refuses an earlier time
        if r.get("kind") != "resolution" or r.get("void"):
            continue
        end = ledger.parse_time(r["time"])
        for s in shadows:
            if s.get("claim_id") != r["claim_id"] or ledger.parse_time(s["time"]) > end:
                continue
            off = [e for e in _official(entries, s["claim_id"], s.get("card_sha256"))
                   if ledger.parse_time(e["time"]) <= end]
            if off:
                y = 1.0 if r["killed"] else 0.0
                pairs.append(((s["p_kill"] - y) ** 2, (off[-1]["p_kill"] - y) ** 2))
                break
        if len(pairs) == MIN_QUOTABLE:
            break
    n = len(pairs)
    out = {"n": n, "quotable": n >= MIN_QUOTABLE,
           "note": "" if n >= MIN_QUOTABLE else f"not quotable: n<{MIN_QUOTABLE}"}
    if not n:
        return out
    diffs = [a - b for a, b in pairs]
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(n_boot))
    out.update(brier_shadow=sum(a for a, _ in pairs) / n, brier_official=sum(b for _, b in pairs) / n,
               brier_difference=sum(diffs) / n,
               difference_ci95=[means[int(0.025 * (n_boot - 1))], means[int(0.975 * (n_boot - 1))]])
    return out
