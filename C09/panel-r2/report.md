Simulated critique, not expert opinion.

# C09 (panel)

## Forecast
- p_kill: 0.45
- causes: prior_art 0.30, determinism 0.18, identifiability 0.15, our_error 0.12, statistics 0.10, routine_unpublished 0.06, other 0.05, error_calibration 0.04

## Objections, ranked
1. [prior_art, severity 4, raised by 8] The claim is not new. It restates the Jah et al. (1999) conclusion on five cases with a newer ephemeris and GMAT, and Choi et al. (2021) covers similar ground. The card does not say what is new, so this reads as a replication rather than a finding.
   - Test: Tabulate the cases in Jah et al. (1999) and Choi et al. (2021) (inclination, epoch, geometry, delta-v) against the five new cases. Count how many outcomes differ in sign or by more than the stated uncertainties. If none differ, reframe the claim as a reproduction.
2. [determinism, severity 4, raised by 8] The flyby win may reflect an under-searched direct-transfer baseline: fewer starts, a coarser grid, a local solver or different settings. In that case the result measures optimiser quality, not physics, and could change with seeds or optimiser choice.
   - Test: Rerun both arms with matched compute, the same number of random starts (20 to 200 seeds) and at least two independent optimisers. Report the spread of the best delta-v for each arm. The claim holds only if the flyby wins in all five cases against the worst-case direct baseline.
3. [identifiability, severity 4, raised by 4] The two arms may not be compared on equal terms. The definition of 'best direct transfer' (impulse model, free or fixed node and epoch), the time-of-flight and launch-window bounds, the cost function, and whether departure and insertion burns are included are all unstated. A different but reasonable baseline could flip outcomes.
   - Test: Rerun all five cases with identical degrees of freedom, bounds and cost function for both arms, under at least three direct-baseline definitions (single impulse at apogee, optimal combined burn, split burns). Check whether the all-five pass holds under each.
4. [statistics, severity 3, raised by 7] The pass test is binary over only five cases. No margin, error bars or sensitivity analysis is reported, so a single near-tie, for example at 28.5 degrees where direct plane changes are cheap, could flip the verdict.
   - Test: Report the flyby-minus-direct margin with an interval from seed, tolerance and ephemeris perturbations for each case. The claim holds only if every interval excludes zero, including the 28.5-degree case.
5. [our_error, severity 3, raised by 6] Validation rests on a single, unnamed published three-body solution. One agreement does not validate the pipeline across 28.5 to 80 degrees. If the reference is Jah et al. itself, the check is not independent.
   - Test: Name the reference solution. Reproduce at least three independent published solutions spanning the inclination range. Run a null test with lunar gravity switched off; the flyby advantage should vanish.
6. [identifiability, severity 3, raised by 4] The outcome may depend on modelling choices: restricted three-body versus full ephemeris, GMAT version, integrator tolerance, or DE442 versus DE440. Small margins could be within this model-to-model spread.
   - Test: Recompute each case under a restricted three-body model, full ephemeris, two integrator tolerances (differing by a factor of ten), two GMAT builds and DE440. Check that the winner is the same in every setting and that the margin exceeds the spread.
7. [our_error, severity 3, raised by 3] The arms may use different force models (n-body DE442 versus patched-conic), or there may be setup errors in frame conversion, ephemeris epoch handling or the plane-change definition. These could bias the comparison toward the flyby.
   - Test: Model both arms in GMAT with identical force model, DE442, integrator tolerances and conventions. Cross-check against an independent propagator and confirm the sign of every difference is unchanged.
8. [identifiability, severity 3, raised by 2] The result may depend on the chosen launch window or lunar phasing, so a win at one epoch could reverse at another.
   - Test: Sweep departure epochs across lunar cycles, and over a nodal cycle if feasible, for each case. Report the fraction of epochs where the flyby wins.
9. [other, severity 2, raised by 3] The case selection is unverified and small. 'Fixed before runs' has no pre-registration record, and dropped cases are possible.
   - Test: Provide timestamped case-selection records and run logs. Sweep inclinations in 5-degree steps and compare the fraction of flyby wins with the five-case result.
10. [routine_unpublished, severity 2, raised by 1] Flyby-versus-direct plane-change trades are routine, mostly unpublished mission-design studies.
   - Test: Survey trajectory-design groups or trade-study reports. If the comparison is standard practice, reframe the work as a verification exercise.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 20284 out 16201, cost $0.0917 of $1.00 cap
