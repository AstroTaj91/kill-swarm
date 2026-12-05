Simulated critique, not expert opinion.

# C05 (samples)

## Forecast
- p_kill: 0.50
- causes: our_error 0.29, identifiability 0.22, error_calibration 0.18, statistics 0.13, determinism 0.07, other 0.05, prior_art 0.04, routine_unpublished 0.02

## Objections, ranked
1. [error_calibration, severity 4, raised by 8] Rounding in the printed tables may explain the offset. Printed precision of C3 and of the inputs (state, epoch, mu) could produce offsets of 0.02 to 0.03 km²/s², and no uncertainty budget is given for either the printed values or the reproduction.
   - Test: Find the printed precision of every column. Run a Monte Carlo over the rounding intervals of all printed inputs to get a C3 band for each row. The claim survives only if most matched rows fall outside that band.
2. [identifiability, severity 4, raised by 8] The offset may come from a convention or model mismatch rather than an error in the monograph. Candidates are ephemeris version vs DE421, Earth/Moon GM and mass ratio, frame, time system or epoch, and the point at which C3 is defined. A single shared constant mismatch would produce exactly this kind of constant-sign offset.
   - Test: Rebuild with the monograph's documented constants and ephemeris. Then toggle one convention at a time in Python and GMAT. If any single toggle removes the offset, the discrepancy is a convention difference, not a monograph error.
3. [statistics, severity 4, raised by 8] The sample accounting does not reconcile. 26 transfers were rebuilt, 18 were matched, and 9 show the offset. Neither the matching rule nor the reason for the exclusions is stated. With only half the matched rows showing the offset, the 'systematic' label and the sign consistency lack a statistical test, and selection could drive the pattern.
   - Test: Publish the full 26-row table with matching status and the reason for each exclusion. Report residuals for all matched rows with a sign test against a binomial 0.5 null and a bootstrap CI on the mean offset. Pre-register the matching rule.
4. [our_error, severity 4, raised by 5] Transcription, unit, or column-misread errors in the rebuild could produce a consistent-sign offset. No independent check of the input transcription is documented.
   - Test: Have a second person or script re-transcribe all 26 rows independently and diff the inputs. Hand-compute C3 from v_inf for several rows and compare with both the monograph and the rebuild.
5. [our_error, severity 3, raised by 6] The pass criterion is not independent. Python and GMAT share the same reconstructed inputs and possibly the same DE421 setup, so agreement between them only shows the two codes are self-consistent. It does not show the monograph is wrong.
   - Test: Run GMAT with the monograph's own stated initial conditions and model parameters, and with independently sourced states. Compare the result directly with the printed C3. State in advance the offset magnitude that counts as disagreement.
6. [determinism, severity 2, raised by 5] Integrator tolerance, step size, and force-model settings could shift C3 at the 0.01 to 0.03 level, so the offset may not hold across configurations. The GMAT result has not yet been reported.
   - Test: Repeat the Python and GMAT runs at three or more tolerances, two step sizes, and two force-model variants. The offset must stay within a stated band in every run.
7. [statistics, severity 2, raised by 2] The same-sign pattern may be common-mode, driven by one shared input such as an epoch or transfer family, which reduces the effective sample size.
   - Test: Regress the offset on shared variables (epoch, transfer family, lunar distance) and bootstrap over clusters. The claim needs a CI that excludes zero after clustering.
8. [prior_art, severity 2, raised by 2] The monograph may already carry an erratum or a convention note that explains these values. The prior-work citations are vague.
   - Test: Give the full citation and edition of the monograph. Search its errata and the lunar transfer literature for reported C3 corrections on these transfers.
9. [other, severity 2, raised by 1] The claim cannot be reproduced from the card. It gives no transfer IDs, no monograph edition or table numbers, and no GMAT script.
   - Test: Publish the transfer list, the table references, and the GMAT and Python configs, then have an independent party reproduce the offset.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 19865 out 16389, cost $0.0881 of $1.00 cap
