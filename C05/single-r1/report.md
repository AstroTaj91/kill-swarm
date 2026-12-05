Simulated critique, not expert opinion.

# C05 (single)

## Forecast
- p_kill: 0.57
- causes: identifiability 0.32, our_error 0.22, statistics 0.14, error_calibration 0.10, determinism 0.07, other 0.07, prior_art 0.05, routine_unpublished 0.03

## Objections, ranked
1. [identifiability, severity 4, raised by 1] A 0.02–0.03 km²/s² same-sign offset in C3 is the size expected from modelling differences rather than errors in the monograph. Candidate sources are: ephemeris version (DE421 vs whatever DE the monograph used, possibly DE405), Earth/Moon/Sun GM values, Earth radius and parking-orbit altitude conventions, frame (EME2000 vs ICRF, J2000 epoch handling), and whether lunar or solar perturbations are included when C3 is evaluated at the injection point. A consistent sign is exactly what a single systematic model difference would produce, so it does not single out the monograph as wrong.
   - Test: Recompute C3 for the matched rows while switching DE405, DE421 and DE430 and swapping in the GM and Earth-radius constants stated in the monograph. If any plausible combination brings the offset below 0.005 km²/s², the claim is explained by model conventions and fails as a discrepancy claim.
2. [our_error, severity 4, raised by 1] Printed table values are rounded (epochs, angles, altitudes, velocities). When transfers are rebuilt from truncated inputs, the injection state shifts, and in sensitive low-energy transfers a re-targeting step can then converge to a slightly different solution with a different C3. The offset may come from the reconstruction rather than the source.
   - Test: Monte Carlo the printed inputs uniformly within their last printed digit, re-converge each transfer, and look at the resulting spread of C3. If the spread covers ±0.03, the offset is not significant.
3. [statistics, severity 3, raised by 1] Only 9 of 18 matched rows show the offset, and only 18 of 26 rebuilt transfers were matched. The half that agree undercut 'systematic'. The matching and selection criteria may also amount to cherry-picking.
   - Test: Report the C3 residual for all 26 transfers, with matching criteria fixed before looking at residuals. Run a sign test or a t-test of the residual mean against zero, and check whether the offset correlates with transfer family or epoch rather than being uniform.
4. [error_calibration, severity 3, raised by 1] The stated GMAT test is weak. If GMAT is fed the same reconstructed initial states, constants and ephemeris as the Python code, agreement between the two only checks the integrator. It does not check whether the monograph is in error, so the claim could 'pass' while still being an artifact.
   - Test: In GMAT, re-target each transfer from scratch to the published lunar/LPO arrival conditions using the monograph's stated force model. Compare the resulting C3 with the printed value, rather than re-propagating the Python initial states.
5. [determinism, severity 2, raised by 1] Low-energy (WSB/LPO) transfers are chaotic, so integrator tolerance, step control and the convergence starting guess can shift the converged C3 at the 0.01 level.
   - Test: Vary integrator type and tolerances (1e-10 to 1e-13) and the targeting initial guesses. Check that the C3 residual is stable to better than 0.005.
6. [prior_art, severity 2, raised by 1] Errata or later reproductions of the monograph's tables may already note constant or ephemeris differences that explain small C3 deviations.
   - Test: Search the DESCANSO errata and citing works that reproduce the Parker & Anderson tables for reported C3 discrepancies.
   - Citations: Parker, J.S. & Anderson, R.L., Low-Energy Lunar Trajectory Design, JPL Deep Space Communications and Navigation Series, Wiley, 2014

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Parker, J.S. & Anderson, R.L., Low-Energy Lunar Trajectory Design, JPL Deep Space Communications and Navigation Series, Wiley, 2014: no identifier

## Cost
- calls 1, tokens in 1058 out 1708, cost $0.0384 of $1.00 cap
