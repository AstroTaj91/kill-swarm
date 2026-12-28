Simulated critique, not expert opinion.

# Kill Swarm check: p1-em6-content-energy (lean, claude-opus-5-5)

## Objections, most serious first
1. Several stop gates are bundled together: the answer-key cut, the two-null-text check, the repeat check and the 10% meter agreement. Each one can fail or leave the result undecided. With temperature 0.6 and long thinking traces, energy per correct answer is very noisy at 150 questions. The bootstrap range may straddle zero on at least one model, and the claim requires both models.
   - Cause: statistics (severity 4 of 5)
   - Test that would settle it: Run a power analysis on the per-question energy variance from a pilot of about 20 questions. Then run the full 150 per model and check whether both bootstrap ranges exclude zero.
2. Energy per correct answer is a ratio. If the sheet raises accuracy on easy generated arithmetic, the ratio drops even when energy per call is unchanged. Bootstrapping over questions with a ratio of sums can give misleading ranges when correct counts are small or near ceiling.
   - Cause: error_calibration (severity 3 of 5)
   - Test that would settle it: Report energy per call and accuracy separately. Bootstrap the ratio of sums with paired resampling. Check that the conclusion holds for energy per call alone.
3. Qwen3 thinking length on arithmetic varies strongly with the seed. With only seeds 42 and 43, the sign of the difference on the 4b model may flip across seeds.
   - Cause: determinism (severity 3 of 5)
   - Test that would settle it: Rerun with 5 extra seeds. Check that the worth is positive on each seed for each model.
4. Matching unrelated text by token count does not control for how plausible or relevant it seems to the model. Any instruction-like text might shorten reasoning. The effect could come from format or style rather than relevant method content.
   - Cause: identifiability (severity 3 of 5)
   - Test that would settle it: Add an arm with an irrelevant but instruction-formatted method sheet, such as cooking steps, of matched length. Compare it against the relevant sheet.
   - Citations (check them): arXiv 2604.01161
5. pynvml energy counter resolution, GPU idle-baseline drift and thermal state on an RTX 3060 can bias the per-call energy. This matters most for short calls and for the order in which arms are run.
   - Cause: our_error (severity 3 of 5)
   - Test that would settle it: Randomize arm order per question. Measure idle before and after each block. Confirm the counter and sampled power agree within 10% across all arms.
6. That relevant instructions or few-shot hints cut tokens and cost per correct answer is widely known from prompt-engineering and context-file cost studies. The novelty rests only on measuring energy on a consumer GPU.
   - Cause: prior_art (severity 2 of 5)
   - Test that would settle it: Run a literature search for energy or token cost per correct answer comparing relevant against irrelevant prompts. If such results already exist, the measurement is likely confirmatory rather than new.
   - Citations (check them): arXiv 2602.11988; arXiv 2611.22238

---

Forecast (unvalidated, not registered): p_kill = 0.42 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Cost
- calls 1, tokens in 1593 out 1094, cost $0.0283 of $0.50 cap
