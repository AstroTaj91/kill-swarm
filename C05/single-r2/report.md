Simulated critique, not expert opinion.

# C05 (single)

## Forecast
- p_kill: 0.45
- causes: identifiability 0.30, our_error 0.30, statistics 0.12, error_calibration 0.08, prior_art 0.05, routine_unpublished 0.05, determinism 0.05, other 0.05

## Objections, ranked
1. [identifiability, severity 4, raised by 1] A same-sign offset of 0.02 to 0.03 km²/s² is what a modelling-convention mismatch would produce. Candidates include a different Earth GM, Earth radius or parking-orbit altitude definition, ephemeris version (DE421 vs DE405/DE430), epoch time scale (UTC vs TDB/ET), or frame. Such a mismatch would make the 'systematic offset' an artifact of the reproduction, not a discrepancy in the monograph.
   - Test: Re-run all 18 matched transfers while varying one convention at a time: ephemeris (DE405, DE421, DE430), Earth GM, time scale (UTC vs TDB) and perigee altitude reference. If any single setting removes the offset in all 9 affected rows, the claim is explained away.
2. [identifiability, severity 3, raised by 1] The GMAT check is not independent of the convention choices. If GMAT is set up with the same ephemeris, constants and initial states as the Python run, agreement only confirms the integrator. It does not show that the monograph is off.
   - Test: Configure GMAT from the monograph's stated force model and constants, not from the Python setup. Report whether the offset survives when only the monograph's own stated assumptions are used.
3. [statistics, severity 3, raised by 1] Only 9 of 18 matched rows show the offset, and 8 of the 26 rebuilt transfers were not matched. The 'systematic' description may rest on a selected subset. A same-sign pattern in 9 rows is weak if the other 9 rows scatter around zero.
   - Test: Report the signed C3 residual for all 26 transfers, including the unmatched ones, with the matching criterion fixed before looking. Check whether the mean offset across all rows differs from zero beyond the scatter expected from rounding.
4. [our_error, severity 3, raised by 1] Printed tables truncate initial states and epochs. Low-energy transfers are highly sensitive to initial conditions, so rebuilt trajectories may converge to nearby but different solutions. Rounding of printed C3, often given to about 0.01, may also contribute.
   - Test: Perturb the printed inputs by up to half a unit in their last printed digit and re-converge each transfer. If the resulting spread in C3 covers 0.03 km²/s², the offset is not significant.
5. [our_error, severity 2, raised by 1] The offset may come from a units or definition slip in the reproduction rather than in the monograph. Examples are C3 computed relative to a different center, or computed at a different epoch or point along the trajectory.
   - Test: Recompute C3 = v∞² from the departure state using the monograph's stated definition. Cross-check one published transfer against an independent tool such as SPICE-based state conversion.
6. [prior_art, severity 2, raised by 1] Discrepancies of this size between published lunar transfer tables and reproductions may already be known, or acknowledged as model-dependent, in the monograph itself or in later errata or papers.
   - Test: Check the monograph's stated tolerances and modelling notes, and search for errata or citing papers that report reproduction offsets.
   - Citations: Parker, J.S. & Anderson, R.L., Low-Energy Lunar Trajectory Design, JPL Deep Space Communications and Navigation Series, 2014

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Parker, J.S. & Anderson, R.L., Low-Energy Lunar Trajectory Design, JPL Deep Space Communications and Navigation Series, 2014: no identifier

## Cost
- calls 1, tokens in 1058 out 1681, cost $0.0379 of $1.00 cap
