Simulated critique, not expert opinion.

# C07 (samples)

## Forecast
- p_kill: 0.30
- causes: our_error 0.27, determinism 0.22, error_calibration 0.13, identifiability 0.10, statistics 0.08, routine_unpublished 0.08, prior_art 0.06, other 0.06

## Objections, ranked
1. [our_error, severity 4, raised by 8] The claim says 'lunar flyby altitude' but scopes the result to 'four published Mars windows'. Either the wording is wrong, or the comparison was made on the wrong body or event. As written, the test target is ambiguous.
   - Test: Confirm the flyby body and event for each window from the Sarin paper and from the engine/GMAT output files, matching epoch and body-centred state. Re-state the claim with the correct body and encounter type, then rerun the comparison on exactly those events.
2. [determinism, severity 4, raised by 8] The 0.8 km agreement may depend on integrator type, step size, tolerance and ephemeris interpolation settings. It could pass at one configuration and fail at another.
   - Test: Re-run all four windows in both tools across a grid of integrator types and tolerances (e.g. relative tolerance 1e-10 to 1e-13). Report the maximum altitude difference at each setting. The claim holds only if it stays at or below 0.8 km across the grid, or if the settings are fixed and stated.
3. [our_error, severity 3, raised by 7] 'Same ephemeris and force model' is asserted but not verified. Differences in time scale (TDB/TT/UTC), frame conventions, light-time, body constants (GM, radii), DE421 file version or gravity-field truncation can each produce km-scale offsets.
   - Test: Export and diff the full force-model, frame and constant configuration and the ephemeris file hashes from both tools. Compare state vectors at a common epoch. Check agreement on a two-body case first. Then switch one term at a time to measure each term's effect on the altitude difference.
4. [error_calibration, severity 3, raised by 7] The 0.8 km tolerance has no error budget behind it. It may have been chosen after seeing the results, so a pass or fail does not distinguish real agreement from numerical scatter.
   - Test: Derive a combined uncertainty per window from integrator truncation, ephemeris interpolation and time-conversion errors, or from a Monte Carlo over perturbed initial states. Show the threshold was fixed in advance and report where the observed differences sit relative to that uncertainty.
5. [identifiability, severity 3, raised by 3] Flyby altitude depends on how altitude is defined: the lunar radius used, spherical versus ellipsoidal shape, and closest approach versus periapsis. If the conventions differ, an offset of several hundred metres can arise. Agreement may then reflect matching conventions rather than matching dynamics.
   - Test: Recompute altitude in both tools with the same radius and definition. Vary the radius (e.g. 1737.4 vs 1738.0 km) and report how the engine–GMAT difference changes.
6. [statistics, severity 2, raised by 7] Four windows is a small sample, and a single maximum-difference criterion hides the actual size of the differences. The result does not support general agreement between the tools.
   - Test: Report signed altitude and timing differences for each window. Extend the comparison to more windows or epochs sampled across the launch period and report the distribution of differences.
7. [routine_unpublished, severity 2, raised by 4] Cross-checking a trajectory against GMAT is routine verification practice in mission design and is usually not published, so it is not a new result.
   - Test: Survey mission-design verification practice and GMAT validation reports for comparable cross-tool flyby checks. If such checks are standard, reframe the claim as a validation note.
8. [prior_art, severity 2, raised by 3] GMAT validation material or the Sarin paper may already report an equivalent comparison.
   - Test: Search the Sarin paper and GMAT's validation suite for a reported engine-vs-GMAT or reference flyby agreement on these windows. If an equivalent comparison exists, mark the claim as not new.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 18942 out 15155, cost $0.0828 of $1.00 cap
