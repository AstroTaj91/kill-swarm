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
