# Protocol (pre-registration)

Rules are committed here before the data they govern. Amendments are appended, never edited.

## P1. Ledger rules (5 Dec 2026)
- A forecast must be committed before its claim is tested. The commit time is the timestamp.
- Each forecast gives p_kill and cause probabilities over the fixed list in `killswarm/ledger.py`.
- "Killed" means: the claim as written on the claim card is withdrawn, corrected or reclassified
  as not new, by our own pre-registered test, an independent check, or documented expert feedback.
- Retrospective cases (`data/kill_log.csv`) seed base rates only.
- Primary question: do prospective forecasts beat the running base rate (Brier skill > 0)?
- Stop rule: evaluate at 20 resolved prospective claims. If skill is not above 0
  (bootstrap 95% interval), drop forecasting and keep the tool. Results before 20 are exploratory.


### P1-A1 (5 Dec 2026): late entries
Written before the runs it governs. Seven claim cards were written on 5 Dec (cards/p1). The due-diligence and novelty checks for five of them started before any forecast was logged: p1-m5-pairvetting-novelty (check finished, result known to the operator), and p1-m3-491p-activity, p1-m3-comet-astrometry, p1-m3-unlabelled-comets and p1-m3-99p-activity (checks running). These five are **late entries**: they are run with `killswarm check` and never `--register`, their outputs go to `runs/p1-late/<card>/` with a LATE.txt marker, and they are excluded from P1's 20 prospective claims and from every skill score. They may be read as objection lists only. The two clean cards (p1-m5-dpac-pairorbit, p1-m8-audit-novelty) were registered as prospective forecasts at 07:20 and 07:21 UTC, before their tests began.

## P2. Calibration of the AI panel (written 5 Dec 2026, before any panel run)

**Question.** On 11 resolved claims from the OPERATION ZEUS program (7 killed, 4 held; `data/kill_log.csv`), how well does each arm forecast the kill and its cause? All results are exploratory (n = 11).

**Why these cases are fair.** Every outcome happened 1 to 4 December 2026. The models used have a training cutoff of June 2026, so they cannot know the outcomes. The remaining leak route is the claim card itself, handled below.

**Claim cards.** One card per case in `cards/calib/<case_id>.json`, written as the claim stood before its outcome: the claim, its measurable, the evidence and prior work known at that time. Banned on cards: any word or number that reveals the outcome or its cause (e.g. "killed", "turned out", "already known", the later test result). Each card is leak-checked by a separate agent and by Taj before the runs; a card that fails is rewritten and re-checked.

**Arms.**
| Arm | What runs | Models |
|---|---|---|
| base | Leave-one-out base rate for the claim type, from cases resolved before this one; cause = most common cause so far | none |
| single | One neutral reviewer call | claude-opus-5-5 |
| samples | 8 neutral calls + judge | claude-haiku-5-5 + claude-opus-5-5 judge |
| panel | 8 persona critics + judge | claude-haiku-5-5 + claude-opus-5-5 judge |

Each model arm runs 3 times per case (33 runs per arm, 99 in all). Base rates shown to model arms follow the same leave-one-out rule.

**Budget.** At most 1.00 USD per run and 50.00 USD in total. A run stopped by the budget is reported and excluded from that arm's scores; if more than 2 runs of one arm are stopped, or the total budget prevents any of its runs from being made, that arm is reported as incomplete.

**Measures (all per arm, mean over the 3 repeats).**
1. Brier score of p_kill against the outcome, and skill versus the base arm.
2. Cause hit: in killed cases, the top cause equals the logged cause.
3. Killer in top 5: in killed cases, one of the top 5 objections names the real cause of death. Judged by a separate grader (claude-opus-5-5) that sees the outcome and the objections but not the arm; Taj checks every match.
4. False kills: held cases given p_kill above 0.5.
5. Stability: the spread of p_kill across the 3 repeats.
6. Cost and minutes per run.

**Decision rules.**
- The panel is kept as the default only if it beats samples on Brier and on killer-in-top-5. Otherwise the cheaper arm becomes the default and the result is reported as is.
- If no model arm beats the base arm on Brier, forecasting is reported as not useful on this set, and the tool is kept for its objections and tests.
- With n = 11 nothing here is claimed as significant. The confirmatory test is P1's 20 prospective claims.

**Changes after this point** are appended as amendments, dated, before the data they govern.


## Amendment P2-A1 (5 Dec 2026, before any live run)

Adds arm panel_sonnet (critics claude-sonnet-5-5, judge claude-opus-5-5) with the same rules; cards use neutral ids C01–C11 mapped by cards/calib/id_map.csv; non-budget run failures are reported and count toward the >2 incomplete rule; skill is computed on cases scored by both the arm and base.

### Amendment P2-A2 (5 Dec 2026, before any live run)
An arm is also marked incomplete if any planned case ends with no scored run. With 3 repeats this only happens after 3 failures on one case, so it agrees with the more-than-2 rule; it is stated here because the code enforces it.

### Amendment P2-A3 (5 Dec 2026, before any calibration run)
- **Judge fallback and degraded runs.** Each run records `judge_fallback` (the judge was called and gave nothing usable, so a mechanical merge was used), `n_valid_critics`, and `degraded` (a multi-critic run with fewer than 6 of 8 valid critics, or in which the judge was not called). They are reported per run and per arm. Such runs are still scored, but each counts toward the incomplete rule: an arm is incomplete if more than 2 of its runs were stopped, failed, fell back or were degraded (each run counted once).
- **Grader.** For each killed case the grader sees the claim as logged in the kill log, the cause category with its one-line description, and a one-line outcome note per killed case written before any run (file `cards/calib/outcome_notes.csv`, columns `case_id,note`). The notes are never shown to critics or the judge. Without notes the grader is category-level only, and the summary says so (`grader_basis`: `category` or `note`).
- **Cause definitions.** Critics and the judge see the same one-line cause descriptions as the grader.
- **Cards.** An optional `method` field on a card (how the claim was or would be checked) is part of the card and is shown to critics and the judge.
- **Stability.** Measure 5 uses only cases with at least 2 scored repeats; the number of such cases is reported (`n_cases_for_stability`).

### Amendment P2-A4 (5 Dec 2026, before any calibration run)
To cut cost, at Taj's request: the panel_sonnet arm is dropped from this calibration (arms: base, single, samples, panel); each model arm runs 2 repeats per case instead of 3 (stability is computed from these 2); the total budget is 15.00 USD (per-run cap unchanged at 1.00 USD). Taj approved the 11 cards and the outcome notes on 4 Dec 2026, 22:26 Toronto time. All other P2 rules and amendments stand.

## P3. Production use (5 Dec 2026)
Written after calibration 1 (P2 with amendments P2-A1 to P2-A4). No forecasting arm was distinguishable from a constant 0.5 on the 11 cases, so the tool is used as an objection generator first.
- **Default tool.** `killswarm check` in lean mode: one call on claude-opus-5-5, the same prompt as the calibrated "single" arm.
- **Deep mode.** `killswarm check --deep` runs the persona panel (claude-haiku-5-5 critics, claude-opus-5-5 judge). It is used for claims that are going public.
- **Objections first.** The report lists the objections first, ranked, each with its cause and the concrete test that would settle it. Nothing in it is presented as a verdict.
- **p_kill.** p_kill is still produced, and is logged in the ledger (with `--register`) only for the prospective test in P1. Reports show it as an unvalidated number with the note that calibration 1 found these forecasts no better than 50/50.
- **Track record in prompts.** The sentence on earlier claims is omitted, and nothing is said in its place, when the leave-one-out pool has fewer than 5 earlier cases both for the claim's type and overall. When the type has at least 5, its counts are given; otherwise, when there are at least 5 overall, the overall counts are given. This applies to `check`, `panel` and the model arms of `calibrate`.
- **Grader control.** Before any claim about objection quality (for example killer-in-top-5), `killswarm grader-control` is run on the same calibration and its false-match rate is reported with the hit rate.

### P3-A1 (5 Dec 2026)
Appended after an independent audit of v0.1.0 (tests/test_audit4.py), before any prospective check was registered. Released as v0.1.1. P3 above stands except where this note says otherwise.
- **Calibration cards are never registered.** `check --register` and `panel --register` refuse, before any paid call, a card whose claim id is a kill-log case, a card id (or case id) listed in `cards/calib/id_map.csv`, in an `id_map.csv` next to the card or in an explicit `--id-map`, and any card that sits in a folder holding an `id_map.csv`. Calibration cards are resolved retrospective cases under neutral ids (C01 to C11), so P1's rule that retrospective cases seed base rates only applies to them. `register` checks the default id map as well.
- **The ledger is checked first.** `--register` refuses, before any paid call, a ledger that fails `verify` and a claim that is already resolved, with a one-line message.
- **The whole card is committed.** Every forecast entry written by `check` or `panel` stores `card_sha256`, the sha256 of the card as canonical JSON (sorted keys, no spaces, UTF-8), beside `claim_sha256`. The stated test ("Passes if"), method and evidence therefore cannot be changed after the forecast without the change showing. Verification and scoring are unchanged.
- **Degraded deep runs are not registered.** A run that is degraded (fewer than 6 of 8 valid critics, or no judge call) or in which the judge's output was unusable (mechanical merge) is refused by `--register`, as a budget-stopped run already was. It is never logged under the full deep source `check:deep:<critic>+<judge>`.
- **Lean cap 0.50 USD** (was 0.25). The cap stays a hard cap: every call reserves its worst case times the live provider's 3 attempts, and the one repair of a reply cut off at the length limit (twice the output room, the cut reply in its prompt) reserves about 0.37 on its own, which 0.25 could never cover once the first call was paid. Typical lean cost is unchanged (about 0.03 to 0.05 USD). Deep stays 0.50 USD. Reservations now assume 2 characters per token (was 3); the cost charged always comes from the API's reported usage.
- **Report wording.** report.md and the issue comment say "Forecast (unvalidated, not registered)" unless the forecast was actually written to the ledger, and then "Registered forecast (unvalidated)".
- **Issue runs only for owner-authored issues.** The `check-issue` workflow runs only when both the person who opened or labeled the issue and the issue's author are the repository owner. To check someone else's claim, the owner copies it into a new issue. Model output and error text are posted in a code block with mentions, links, images, HTML and issue references broken.
- **Grader control.** The corrected killer-in-top-5 is the hit rate minus the false-match rate, both over the same killed-case runs (those whose control was graded), reported beside `false_match_rate_killed_runs`. It is not reported (null, with the reason) when the control was stopped by the budget or any killed-case run lacks a graded control. The derangement now finds a different-cause pairing whenever one exists.

## P4. Shadow arm (8 Dec 2026, written before any shadow code or shadow forecast)
**Why.** Calibration 1 and the first P1 resolutions show the lean check's objections often name the real killer while its p_kill does not move (Mission 15 archive hours: p_kill 0.20, killed; its objections 3 and 5 named the causes). P4 tests a fixed rule that turns the check's own objections into a probability, without touching P1.

**What the shadow arm is.** A deterministic post-processor, no model calls, applied to the saved output of a registered lean check (report.json from the forecast run). For the top 5 ranked objections with severity s_i (integers 1 to 5):
- p_obj = 1 − Π_i (1 − 0.06 · s_i)
- p_shadow = 0.5 · p_kill(official) + 0.5 · p_obj, clipped to [0.05, 0.95].
- Cause probabilities: the official cause_probs, unchanged.
These constants are fixed here and are not tuned on any outcome. A later rule is a new amendment and a new arm name.

**Isolation from P1.** Shadow forecasts go only to `ledger/shadow.jsonl`, its own hash chain, never to `ledger/forecasts.jsonl`. P1's 20-claim test, its stop rule and every official score are computed exactly as before. The shadow arm never changes an official forecast, card or resolution.

**When a shadow forecast counts.** Only for a claim whose official forecast is registered and still unresolved when the shadow entry is committed (the commit time is the timestamp). Shadow entries for already-resolved claims may be computed as a replay, are labelled `replay`, and are never scored.

**Scoring.** At 20 shadow-eligible resolved claims, report the Brier score of p_shadow and of the official p_kill on the same claims, with a paired bootstrap 95% interval of the difference. The shadow arm replaces the official arm only if it is better on that interval, by a new amendment. Before 20, results are exploratory and are not quoted as skill.

**Deferred.** Quantity-first forecasting (an extra model call that estimates the measured quantity before comparing it to the pass mark) and a separate "feasibility" claim type need model calls or base-rate data; they are not part of this arm.

### P3-A2 (22 Dec 2026): refusals and served model
Appended; P3 and P3-A1 stand. For a successful reply the official arms' API request and ledger entry are unchanged.
- **Refusals.** A reply with `stop_reason` "refusal" is recorded as a refusal, with its category when given. It is never read as bad JSON, repaired or asked again. Its cost is counted. The report says so in plain words, and `--register` refuses any run containing one.
- **Served model.** report.json records the requested and the served model of each call. If they differ (ignoring a trailing date), report.md says so and `--register` refuses.

## P5. Model shadow arm
**DRAFT, awaiting owner approval.** Written before any P5 forecast.

**What it is.** `killswarm model-shadow CARD`: the official lean check's prompt and procedure (one call, with the same single repair of an unusable reply) on claude-opus-5-6, effort medium, max_tokens 6000, hard cap 0.50 USD.

**Track record.** The prompt's track-record sentence uses only kill-log cases resolved before the official forecast's time. Kill-log dates are days (read as UTC): if a case is dated on the official forecast's day, or has no date, the run is refused before any paid call. An unregistered run with no official forecast sends no track-record sentence.

**Isolation.** P5 forecasts go only to `ledger/shadow_p5.jsonl`, its own hash chain, never to `ledger/forecasts.jsonl` or `ledger/shadow.jsonl`. P1, P3 and P4 are computed exactly as before.

**Registration.** Only when the card already has a registered, unresolved official lean forecast (source `check:lean:claude-opus-5-5`, or `panel:single:claude-haiku-5-5+claude-opus-5-5`: the same request from `panel --arm single`; no other panel arm) with the same `card_sha256`; otherwise it is refused before any paid call. One P5 entry per claim. Refused, degraded, truncated, budget-stopped or served-model-mismatch runs are not registered.

**Which outcomes count.** Only outcomes unknown at registration time count. The 5.6 models' training data runs to October 2026, so an outcome public by then may be known to the model and must not be entered.

**Scoring.** `killswarm model-shadow-score`: Brier score of claude-opus-5-6 and of the official lean forecast on the same resolved claims, with a paired bootstrap 95% interval of the difference. Each claim counts once. There is one evaluation point: the first 20 resolved paired claims by resolution time; later claims do not change that verdict. Below 20 paired claims the result is not quotable.

**Change of the official arm.** The official arm changes only by a later amendment, and only if the 95% interval favours claude-opus-5-6.
