Simulated critique, not expert opinion.

# C05 (samples)

## Forecast
- p_kill: 0.50
- causes: our_error 0.28, identifiability 0.20, error_calibration 0.15, statistics 0.14, determinism 0.08, other 0.07, prior_art 0.05, routine_unpublished 0.03

## Objections, ranked
1. [statistics, severity 4, raised by 8] The counts do not reconcile and 'systematic' is not supported. 26 transfers were rebuilt, but only 18 rows were matched, and only 9 of those 18 show the offset. Half the matched rows agree with the monograph. No matching rule is given, which invites selection effects, and the same-sign claim is not quantified by any statistic.
   - Test: Publish the full 26-row table with the matching rule. Give per-row printed C3, rebuilt C3 and the signed difference. Run a sign test and a paired test with a confidence interval on the mean offset over all matched rows. The claim passes only if the offset is significant at a pre-stated alpha.
2. [error_calibration, severity 4, raised by 8] The 0.02-0.03 km²/s² offset may come from printed-table rounding. If C3 or its inputs (v-infinity, epochs) are printed to limited precision, the differences may lie within rounding. That would also explain why only some rows differ.
   - Test: Find the printed precision of every C3 and input column. Propagate the rounding intervals (e.g. Monte Carlo over the rounding bins) and round the rebuilt C3 to the printed precision. If the 0.021-0.032 offsets fall inside the rounding envelope, the claim fails.
3. [identifiability, severity 4, raised by 8] Convention or model differences could produce a same-sign shift without the monograph being wrong. Candidates are the ephemeris (monograph-era versus DE421), GM values and the Earth-Moon mass ratio, the frame, the time scale, the C3 definition point, and patched-conic versus full-ephemeris propagation.
   - Test: Identify the monograph's stated constants, ephemeris, frame and C3 definition. Rebuild using them, then vary one choice at a time (including DE440 or older ephemerides). Report which choice removes the offset.
   - Citations: Folkner et al. 2009, JPL IPN Progress Report 42-178 (DE421)
4. [our_error, severity 4, raised by 8] The GMAT pass criterion is weak and not independent. If GMAT shares the Python inputs, transcription and conventions, agreement only shows that the two codes agree. It does not show the monograph is wrong. 'Persists' also has no numeric threshold.
   - Test: Have a second person transcribe the inputs into GMAT independently from the monograph. Pre-define a numeric pass threshold, for example an offset greater than 3 times the propagated uncertainty. Require both codes to disagree with the monograph beyond rounding uncertainty.
5. [our_error, severity 4, raised by 3] The rebuild itself may contain an error: a unit or C3 definition mistake (v_inf² versus 2×energy, km versus m), a misread column, or wrong input epochs. The pipeline has not been checked against a known-good case.
   - Test: Audit the units and the C3 formula. Hand-check several rows. Run the pipeline on a published benchmark transfer with a known C3 and require agreement better than 1e-4 km²/s².
6. [determinism, severity 3, raised by 7] The offset may depend on integrator tolerance, step size or force-model settings. No convergence check is reported.
   - Test: Re-run all transfers at tolerances of 1e-10, 1e-12 and 1e-14, with two integrators, and with and without lunar harmonics and solar perturbations. The offset must be stable and must exceed the run-to-run spread.
7. [prior_art, severity 2, raised by 4] The discrepancy may already be documented in monograph errata or in the lunar transfer literature.
   - Test: Search the Parker & Anderson errata, JPL notes and the lunar transfer literature for reported C3 discrepancies on these transfers.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Folkner et al. 2009, JPL IPN Progress Report 42-178 (DE421): no identifier

## Cost
- calls 9, tokens in 20981 out 17032, cost $0.0894 of $1.00 cap
