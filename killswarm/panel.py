"""AI critic panel: independent persona critics, one judge, hard cost cap.

Every report is simulated critique, not expert opinion.
"""
import json, math, os, statistics
from . import ledger, providers, verify
from .personas import PERSONAS
from .schema import validate_critique

HEADER = "Simulated critique, not expert opinion."
ARMS = ("panel", "single", "samples", "base", "panel_sonnet")
# Arms whose critic model is part of the arm's definition (overrides critic_model / --critic-model).
ARM_CRITIC_MODEL = {"panel_sonnet": "claude-sonnet-5-5"}
PERSONA_ARMS = ("panel", "panel_sonnet")
# Amendment P2-A3: a multi-critic run with fewer valid critics than this share of the planned critics
# (6 of 8), or with no judge call, is "degraded": still scored, but reported and counted toward the
# incomplete rule.
MIN_VALID_CRITIC_SHARE = 6 / 8
# A reply cut off at max_tokens is repaired once with twice the max_tokens, up to this ceiling.
MAX_REPAIR_TOKENS = 16000

def _cause_lines():
    """The same one-line definitions the killer-in-top-5 grader is given (ledger.CAUSE_DESCRIPTIONS)."""
    return "\n".join(f"- {c}: {ledger.CAUSE_DESCRIPTIONS[c]}" for c in ledger.CAUSES)

SCHEMA_TEXT = f"""Return ONLY one JSON object, no prose, no code fences, with exactly this shape:
{{"p_kill": <number 0 to 1: probability this claim, as written, will be withdrawn (including failing its own stated test), corrected or shown not new>,
 "cause_probs": {{<one key per cause, values sum to 1>}},
 "objections": [{{"text": "<the objection>", "cause": "<one cause>", "severity": <integer 1 to 5>,
                 "test": "<concrete test that would settle it>", "citations": ["<arXiv id, DOI or full reference>"]}}]}}
The fixed cause list is: {", ".join(ledger.CAUSES)}. What each cause means:
{_cause_lines()}
Every objection must include a concrete test that would settle it (what to run, on what data, what result would count). Do not invent citations; leave citations empty if unsure."""

def persona_system(p):
    return (f"ROLE: CRITIC. You are the {p['name']}. {p['stance']}\nChecklist:\n"
            + "\n".join(f"- {c}" for c in p["checklist"])
            + "\nYou review alone and never see other critics.\n\n" + SCHEMA_TEXT)

NEUTRAL_SYSTEM = ("ROLE: NEUTRAL REVIEWER. You are a careful, neutral reviewer. Try to find how this claim could be wrong, "
                  "not new, or not checkable, and say how likely it is to be killed.\n\n" + SCHEMA_TEXT)

JUDGE_SYSTEM = ("ROLE: JUDGE. You are given anonymous critiques of one claim. Merge duplicate objections, rank the rest by "
                "importance, and give one calibrated forecast. In each merged objection set raised_by to the number of critics "
                "who raised it. Do not add objections nobody raised.\n\n" + SCHEMA_TEXT
                + '\nEach objection may also carry "raised_by": <integer>.')

def _claims(n):
    return f"{n} earlier claim{'' if n == 1 else 's'}"

def _killed(k):
    return f"{k} {'was' if k == 1 else 'were'} killed"

def base_rate_sentence(counts):
    """The exact pool behind the base rate, as raw counts; never a smoothed rate.
    counts: score.pool_counts(...) -> type_n, type_k, all_n, all_k."""
    if counts["type_n"]:
        return f"Of {_claims(counts['type_n'])} of this type, {_killed(counts['type_k'])}."
    if counts["all_n"]:
        return f"No earlier claims of this type; of {_claims(counts['all_n'])} overall, {_killed(counts['all_k'])}."
    return "No earlier claims of this type; no earlier claims overall."

def user_prompt(card, base_counts=None):
    """The card, plus (when base_counts is given) one honest sentence on the earlier claims behind the prior."""
    s = "CLAIM CARD\n" + json.dumps(card.to_dict(), indent=1)
    if base_counts is not None:
        s += (f"\n\nTrack record in this program: {base_rate_sentence(base_counts)} "
              "Treat this as a prior, not a verdict.")
    return s

def parse_json(text):
    """First JSON object in text, tolerant of code fences and chatter; None if none."""
    t = text.strip()
    dec = json.JSONDecoder()
    pos = t.find("{")
    while pos != -1:
        try:
            obj, _ = dec.raw_decode(t[pos:])
            if isinstance(obj, dict):
                return obj
        except ValueError:
            pass
        pos = t.find("{", pos + 1)
    return None

class _Run:
    """Tracks calls, tokens, cost and the budget stop."""
    def __init__(self, provider, budget):
        self.provider, self.budget = provider, budget
        self.log, self.spent, self.stopped = [], 0.0, False
        self.last_truncated = False  # the last call's reply was cut off at max_tokens
        self.tin = self.tout = 0

    def attempts(self):
        """Most attempts one call can make (each may be billed): the provider's max_attempts."""
        return max(1, int(getattr(self.provider, "max_attempts", 1)))

    def call(self, role, model, system, user, max_tokens=4000, tag=""):
        worst = providers.worst_case_cost(model, system, user, max_tokens)
        # hard cap: refuse unless every attempt this call may make fits, each at the worst case
        if self.spent + worst * self.attempts() > self.budget:
            self.stopped = True
            return None
        rec = {"role": role, "tag": tag, "model": model, "system": system, "user": user}
        self.last_truncated = False
        try:
            r = self.provider.complete(model, system, user, max_tokens)
        except Exception as e:
            rec["error"] = f"{type(e).__name__}: {e}"
            # failed attempts may still have been billed: charge the worst case for each
            self.spent += worst * getattr(e, "failed_attempts", 1)
            self.stopped = self.stopped or self.spent > self.budget
            self.log.append(rec)
            if isinstance(e, providers.FatalProviderError):
                raise  # wrong key or model id: every later call fails too, so the caller must stop
            return None
        c = providers.cost(model, r["input_tokens"], r["output_tokens"])
        c += worst * r.get("failed_attempts", 0)
        rec["failed_attempts"] = r.get("failed_attempts", 0)
        self.spent += c;
        self.stopped = self.stopped or self.spent > self.budget
        self.tin += r["input_tokens"]; self.tout += r["output_tokens"]
        rec.update(text=r["text"], input_tokens=r["input_tokens"], output_tokens=r["output_tokens"], cost_usd=c)
        if r.get("truncated") or r.get("stop_reason") == "max_tokens":
            rec["truncated"] = self.last_truncated = True
        self.log.append(rec)
        return r["text"]

    def validated(self, role, model, system, user, tag, validator, max_tokens=4000):
        """One call, validate, ONE repair call on failure. validator(obj) -> (clean or None, errors).
        Returns (clean or None, errors)."""
        text = self.call(role, model, system, user, max_tokens=max_tokens, tag=tag)
        if text is None:
            return None, ["no response (budget stop or call error)"]
        truncated = self.last_truncated
        obj = parse_json(text)
        clean, errs = (None, ["no JSON object found"]) if obj is None else validator(obj)
        if clean:
            return clean, []
        if truncated:  # cut off at max_tokens: the repair gets twice the room, once (the cap check still applies)
            errs = ["the reply was cut off at the length limit; give a complete, shorter JSON object"] + errs
            max_tokens = max(max_tokens, min(2 * max_tokens, MAX_REPAIR_TOKENS))
        fix = (user + "\n\nYour previous reply was:\n" + text + "\n\nIt failed validation:\n"
               + "\n".join(f"- {e}" for e in errs) + "\nReturn ONLY the corrected JSON object.")
        text2 = self.call(role + "_repair", model, system, fix, max_tokens=max_tokens, tag=tag)
        if text2 is None:
            return None, errs + ["repair not attempted (budget stop or call error)"]
        obj = parse_json(text2)
        clean, errs2 = (None, ["no JSON object found after repair"]) if obj is None else validator(obj)
        return (clean, []) if clean else (None, errs2)

    def critique(self, role, model, system, user, tag):
        return self.validated(role, model, system, user, tag, validate_critique)

def base_arm_forecast(card, pool):
    """P2 base arm. pool: leave-one-out rows (score.loo_pool), so only cases resolved before the
    claim's own resolution. p_kill = Laplace-smoothed kill rate for the claim type (else overall,
    else 0.5); causes = Laplace-smoothed distribution of causes of earlier killed cases (uniform if none)."""
    from . import score
    rates = score.base_rates(pool)
    p = rates.get(card.claim_type, rates.get("_all", 0.5))
    causes = [r["cause"] for r in pool if r["killed"] and r.get("cause") in ledger.CAUSES]
    k = len(ledger.CAUSES)
    cp = {c: (causes.count(c) + 1) / (len(causes) + k) for c in ledger.CAUSES}
    return {"p_kill": p, "cause_probs": cp, "objections": []}

def mechanical_merge(critiques):
    ps = [c["p_kill"] for c in critiques]
    cp = {k: sum(c["cause_probs"][k] for c in critiques) / len(critiques) for k in ledger.CAUSES}
    tot = sum(cp.values())
    objs = [dict(o, raised_by=1) for c in critiques for o in c["objections"]]
    return {"p_kill": statistics.median(ps), "cause_probs": {k: v / tot for k, v in cp.items()},
            "objections": objs}

def _norm(s):
    return " ".join(s.lower().split())

def constrain_judge(final, critiques):
    """Enforce, in code, what the judge prompt only asks for. Edits `final` in place.

    - raised_by must be 1..number of valid critics, else it is set to 1.
    - a citation string is dropped unless every arXiv id / DOI in it was given by a critic; a string
      with no identifier is kept only if a critic gave the same string.
    - an objection whose cause no critic stated with a concrete test stays vague.
    """
    n = len(critiques)
    concrete = {o["cause"] for c in critiques for o in c["objections"] if not o["vague"]}
    given = {_norm(x) for c in critiques for o in c["objections"] for x in o["citations"]}
    given_ids = {i for c in critiques for o in c["objections"] for i in verify.extract_ids(o["citations"])}
    for o in final["objections"]:
        if not 1 <= o["raised_by"] <= n:
            o["raised_by"] = 1
        keep = []
        for x in o["citations"]:
            ids = set(verify.extract_ids([x]))
            if (ids <= given_ids) if ids else (_norm(x) in given):
                keep.append(x)
        o["citations"] = keep
        if not o["vague"] and o["cause"] not in concrete:
            o["vague"] = True
    return final

def _judge_prompt(card, critiques, base_counts):
    parts = [user_prompt(card, base_counts)]
    for i, c in enumerate(critiques):
        parts.append(f"CRITIC {chr(65 + i)}\n" + json.dumps(
            {"p_kill": c["p_kill"], "cause_probs": c["cause_probs"],
             "objections": [{k: o[k] for k in ("text", "cause", "severity", "test", "citations")}
                            for o in c["objections"]]}, indent=1))
    return "\n\n".join(parts)

def run_kill(card, provider, critic_model="claude-haiku-5-5", judge_model="claude-opus-5-5",
             personas=None, budget_usd=1.0, out_dir=None, arm="panel",
             verify_citations=False, fetch=None, base_pool=None):
    """One run of one arm on one card. base_pool: leave-one-out rows (score.loo_pool) behind the
    prior; the critics are told their raw counts, and the base arm forecasts from them. None means
    no track record is available (no sentence in the prompt; base arm falls back to 0.5)."""
    from . import score
    if arm not in ARMS:
        raise ValueError(f"arm must be one of {ARMS}")
    if (isinstance(budget_usd, bool) or not isinstance(budget_usd, (int, float))
            or not math.isfinite(budget_usd) or budget_usd <= 0):
        raise ValueError("budget_usd must be a finite number greater than 0")
    personas = personas or PERSONAS
    critic_model = ARM_CRITIC_MODEL.get(arm, critic_model)
    run = _Run(provider, budget_usd)
    counts = score.pool_counts(base_pool, card.claim_type) if base_pool is not None else None
    user = user_prompt(card, counts)
    critiques, dropped, final, fell_back = [], [], None, False
    judge_status, planned = "not_applicable", 0  # judge_status: not_applicable, ok, fallback, skipped

    if arm == "base":  # no model calls: leave-one-out base rate and cause history (P2)
        final = base_arm_forecast(card, base_pool or [])
    elif arm == "single":
        final, errs = run.critique("single", judge_model, NEUTRAL_SYSTEM, user, "single")
        if final is None:
            dropped.append({"critic": "single", "errors": errs})
        else:
            critiques = [final]
    else:
        if arm in PERSONA_ARMS:
            jobs = [(p["id"], persona_system(p)) for p in personas]
        else:
            jobs = [(f"sample_{i + 1}", NEUTRAL_SYSTEM) for i in range(len(personas))]
        planned, judge_status = len(jobs), "skipped"
        for tag, system in jobs:  # sequential; each job is independent, so this could run in parallel
            c, errs = run.critique("critic", critic_model, system, user, tag)
            if c:
                critiques.append(c)
            else:
                dropped.append({"critic": tag, "errors": errs})
            if run.stopped:
                break
        if len(critiques) == 1 and not run.stopped:
            final = critiques[0]
        elif critiques:
            jc = None
            if not run.stopped:
                jc, _ = run.critique("judge", judge_model, JUDGE_SYSTEM,
                                     _judge_prompt(card, critiques, counts), "judge")
            judge_called = any(r["role"].startswith("judge") for r in run.log)
            if jc:
                final, judge_status = constrain_judge(jc, critiques), "ok"
            else:
                final = mechanical_merge(critiques)
                # fallback: the judge was called and gave nothing usable; skipped: it was never called
                fell_back = judge_called
                judge_status = "fallback" if judge_called else "skipped"

    # P2-A3: a multi-critic run is degraded when fewer than 6 of 8 critics (same share for other
    # panel sizes) gave valid output, or when the judge never ran
    degraded_why = []
    if planned:
        need = math.ceil(planned * MIN_VALID_CRITIC_SHARE)
        if len(critiques) < need:
            degraded_why.append(f"{len(critiques)} of {planned} critics valid (fewer than {need})")
        if judge_status == "skipped":
            degraded_why.append("judge not called")
    degraded = bool(degraded_why)
    objs = sorted(final["objections"], key=lambda o: (-o["severity"], -o["raised_by"])) if final else []
    ranked = [o for o in objs if not o["vague"]]
    vague = [o for o in objs if o["vague"]]
    cites = [c for o in ranked for c in o["citations"]]
    unverified = []
    for c in cites:
        if not verify.extract_ids([c]):
            unverified.append(f"{c}: no identifier")
    report = {
        "header": HEADER, "claim_id": card.claim_id, "arm": arm,
        "models": ({"critic": None, "judge": None} if arm == "base" else
                   {"critic": None if arm == "single" else critic_model, "judge": judge_model}),
        "p_kill": final["p_kill"] if final else None,
        "cause_probs": final["cause_probs"] if final else None,
        "objections": ranked, "vague": vague,
        "critics_valid": len(critiques), "critics_dropped": dropped,
        "critics_planned": planned, "judge_status": judge_status, "judge_fallback": fell_back,
        "degraded": degraded, "degraded_reason": "; ".join(degraded_why) or None,
        "calls": len([r for r in run.log if "error" not in r]),
        "input_tokens": run.tin, "output_tokens": run.tout, "cost_usd": run.spent,
        "budget_usd": budget_usd, "budget_stopped": run.stopped,
        "complete": not run.stopped,
        "unverified_citations": unverified,
    }
    if verify_citations:
        res = verify.check(verify.extract_ids(cites), fetch)
        report["citation_check"] = res
        report["unverified_citations"] += [f"{i}: not found" for i in res["unverified"]]
    if out_dir:
        _save(out_dir, card, run, report)
    return report

def _save(out_dir, card, run, report):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "card.json"), "w") as f:
        json.dump(card.to_dict(), f, indent=1)
    with open(os.path.join(out_dir, "calls.jsonl"), "w") as f:
        for r in run.log:
            f.write(json.dumps(r) + "\n")
    with open(os.path.join(out_dir, "report.json"), "w") as f:
        json.dump(report, f, indent=1)
    with open(os.path.join(out_dir, "report.md"), "w") as f:
        f.write(to_markdown(report))

def to_markdown(r):
    L = [r["header"], "", f"# {r['claim_id']} ({r['arm']})", "", "## Forecast"]
    if r["p_kill"] is None:
        L.append("No forecast: no valid critic output.")
    else:
        L.append(f"- p_kill: {r['p_kill']:.2f}")
        top = sorted(r["cause_probs"].items(), key=lambda kv: -kv[1])
        L.append("- causes: " + ", ".join(f"{k} {v:.2f}" for k, v in top if v > 0))
    if r["budget_stopped"]:
        L.append("- BUDGET STOPPED: a call was refused by the cost cap; the run is incomplete and must not be registered as a full forecast.")
    if r["judge_fallback"]:
        L.append("- Judge output unusable; used a mechanical merge (median p_kill, mean causes).")
    elif r.get("judge_status") == "skipped" and r["p_kill"] is not None:
        L.append("- Judge not called" + (" (one valid critic: its forecast is used as is)." if r["critics_valid"] == 1
                                          else "; used a mechanical merge (median p_kill, mean causes)."))
    if r.get("degraded"):
        L.append(f"- DEGRADED RUN: {r['degraded_reason']}.")
    L += ["", "## Objections, ranked"]
    for i, o in enumerate(r["objections"], 1):
        L += [f"{i}. [{o['cause']}, severity {o['severity']}, raised by {o['raised_by']}] {o['text']}",
              f"   - Test: {o['test']}"]
        if o["citations"]:
            L.append("   - Citations: " + "; ".join(o["citations"]))
    if not r["objections"]:
        L.append("None with a concrete test.")
    L += ["", "## Vague objections (no concrete test, not ranked)"]
    L += [f"- [{o['cause']}] {o['text']}" for o in r["vague"]] or ["None."]
    if r["unverified_citations"]:
        L += ["", "## Unverified citations"] + [f"- {c}" for c in r["unverified_citations"]]
    if r["critics_dropped"]:
        L += ["", "## Dropped critics"] + [f"- {d['critic']}: {'; '.join(d['errors'])}" for d in r["critics_dropped"]]
    L += ["", "## Cost",
          f"- calls {r['calls']}, tokens in {r['input_tokens']} out {r['output_tokens']}, "
          f"cost ${r['cost_usd']:.4f} of ${r['budget_usd']:.2f} cap"]
    return "\n".join(L) + "\n"
