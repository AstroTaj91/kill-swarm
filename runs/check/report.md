Simulated critique, not expert opinion.

# Kill Swarm check: p1-m13-drift-eval (lean, claude-opus-5-5)

## Objections, most serious first
1. String-similarity sentence alignment will treat heavy rewording as removal. Any changed number or dropped key term also raises a high-severity flag. Abstracts revised for clarity, or with updated numerical results, are common in the negative pool. So a false-alarm rate of 0.20 or less is at real risk. The claimants themselves name this failure mode as evidence.
   - Cause: our_error (severity 4 of 5)
   - Test that would settle it: Run the frozen tool on the frozen sample. Compute the false-alarm rate on papers labelled no-substantive-change, and separately on the subset with any abstract text change. A rate above 0.20 kills the claim.
2. Sample sizes are small, about 40 per class, and shrink further after relabelling moves papers between pools. Many errata change only the body, not the abstract, so the positive pool may collapse to around 20 to 25 papers. A point estimate of 0.80 then has a Wilson lower bound near 0.6. Passing on point estimates is therefore weak evidence, and the result is sensitive to which papers the seed happens to draw.
   - Cause: statistics (severity 3 of 5)
   - Test that would settle it: Report the final class counts after relabelling and the Wilson intervals. Check whether the recall lower bound is at least 0.6 and the false-alarm upper bound is at most 0.35. Bootstrap with alternative seeds to see how often each threshold flips.
3. Withdrawn papers usually replace the whole abstract with a withdrawal notice. These are trivially detected and inflate recall. They are not representative of subtle headline drift such as the closed-form amplitude case the tool was built for.
   - Cause: identifiability (severity 3 of 5)
   - Test that would settle it: Recompute recall after excluding versions whose latest abstract is a withdrawal stub. Recall below 0.80 on the remaining positives would show the pass depends on trivial cases.
4. Whether a 'substantive claim was removed or changed' is a subjective label. Low agreement between labellers makes the ground truth noisy, and the third-labeller tie-break may follow the same surface cues the tool uses.
   - Cause: identifiability (severity 2 of 5)
   - Test that would settle it: Report Cohen's kappa between the two blind labellers on the full sample. A kappa below 0.6 undermines the evaluation.
5. Fetching HTML versus PDF fallback, and the parsing of LaTeX math in abstracts, can make the extracted abstract text vary across runs or across arXiv rendering changes. That would alter the flags.
   - Cause: determinism (severity 2 of 5)
   - Test that would settle it: Run the tool twice, on different days and with a cleared cache, on the same 80 papers. Any change in a headline_drift flag shows the result is not deterministic.
6. Diffing versions of a document, and studying how preprints change between versions, is established practice; Klein et al. is one example. The tool is an engineering instance and not a new detection method.
   - Cause: prior_art (severity 1 of 5)
   - Test that would settle it: Do a literature search for automated comparison of arXiv versions and preprint-to-publication change detection. Look for an existing tool with reported precision and recall.
   - Citations (check them): Klein et al., Comparing published scientific journal articles to their pre-print versions, Int J Digit Libr 2019

---

Forecast (unvalidated, not registered): p_kill = 0.55 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Run notes
- Unverified citation: Klein et al., Comparing published scientific journal articles to their pre-print versions, Int J Digit Libr 2019: no identifier

## Cost
- calls 1, tokens in 1557 out 1754, cost $0.0413 of $0.50 cap
