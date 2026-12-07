Simulated critique, not expert opinion.

# Kill Swarm check: p1-m13-v02-validation (lean, claude-opus-5-5)

## Objections, most serious first
1. Recall and false-alarm rate on point estimates with a label-defined positive class rest on very few papers. If about 25–35 of 120 are labelled substantive, a true recall of 0.80 has a broad sampling spread, so the result near the threshold is close to a coin flip. v0.1 sat at 0.71 recall (15/21). The test has little power to tell a real improvement from noise.
   - Cause: statistics (severity 4 of 5)
   - Test that would settle it: Before the run, compute a binomial 95% interval for recall from the realised positive count. If the interval spans 0.80 by more than ±0.12, report the claim as unresolved rather than passed. Also simulate the pass probability assuming true recall 0.80 and FAR 0.15.
2. The new word-level rules were tuned on the six v0.1 misses, so they are likely overfit to those surface patterns. On the development set the only reported improvement (recall 18/21) came from counting medium-severity flags, and that pushed FAR to 12/59 ≈ 0.20, right at the limit. headline_drift uses only high-severity flags, and its development-set recall/FAR after the new rules is not reported. The recall gain may vanish under the actual flag definition.
   - Cause: our_error (severity 4 of 5)
   - Test that would settle it: Report development-set recall and FAR for the frozen v0.2 headline_drift (high-severity only) before the fresh run. If recall is below 0.80 on the development set itself, the fresh test is likely to fail.
3. Half the sample comes from the error/withdrawal/correction pool. That pool carries rewritten abstracts in which many non-substantive rephrasings sit alongside the real changes. Word-level hedge and modifier rules are likely to fire on stylistic edits, raising FAR among papers labelled no-substantive-change in that pool above 0.20.
   - Cause: statistics (severity 3 of 5)
   - Test that would settle it: Stratify FAR by pool on the fresh sample. If FAR among no-change papers from the error pool exceeds 0.25, the overall FAR is driven by pool composition.
4. The labels come from LLM labellers deciding 'substantive' from abstracts alone. Scope narrowing and hedging are exactly where human or LLM judgement is unreliable, so label noise can make the tool's word-flag criteria and the labellers' notion of 'substantive' hard to tell apart. Agreement with the labels may track the labellers' sensitivity to wording rather than true headline change.
   - Cause: identifiability (severity 3 of 5)
   - Test that would settle it: Report Cohen's kappa between the two labellers. Have a human expert relabel a random 30 papers; if human–LLM agreement is below 0.6 kappa, the pass/fail outcome is not interpretable.
5. The labels depend on LLM labeller versions and sampling. Meanwhile 'latest version' on arXiv can change between sample drawing and evaluation. Rerunning the labelling or fetching later could change the class assignment and the outcome near the threshold.
   - Cause: determinism (severity 2 of 5)
   - Test that would settle it: Snapshot the version numbers and abstract texts at draw time. Run the labellers twice at temperature 0 or with fixed settings and report how many labels flip and whether pass/fail changes.
6. Abstract-level diffing of preprint versions and of preprint versus published articles, including detection of changed conclusions, is established (Klein et al.; COVID preprint studies; arxiv-diff tools). The novelty is limited to a particular rule set and threshold.
   - Cause: prior_art (severity 2 of 5)
   - Test that would settle it: Run a literature search for automated detection of claim or scope change between preprint versions, including hedge/certainty detection work. Compare to a simple baseline such as an embedding-similarity threshold on the same 120 papers; if the baseline matches recall and FAR, the rule set adds nothing.
   - Citations (check them): Klein M. et al., Comparing published scientific journal articles to their pre-print versions, Int J Digit Libr 2019, doi:10.1007/s00799-018-0234-1

---

Forecast (unvalidated, not registered): p_kill = 0.57 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Cost
- calls 1, tokens in 1757 out 1909, cost $0.0452 of $0.50 cap
