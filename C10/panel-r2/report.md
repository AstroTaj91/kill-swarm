Simulated critique, not expert opinion.

# C10 (panel)

## Forecast
- p_kill: 0.30
- causes: our_error 0.30, determinism 0.23, prior_art 0.12, identifiability 0.10, statistics 0.08, error_calibration 0.07, routine_unpublished 0.05, other 0.05

## Objections, ranked
1. [determinism, severity 4, raised by 8] The optimum is a single run with no reported spread across starting points, seeds, survey-grid resolution, optimiser tolerance or run order. 108.3 m/s may be a local optimum or a grid artefact. The DE421 check shares the same code, grid and settings, so it cannot rule this out.
   - Test: Run at least 50 randomised starts on DE442, with grid spacing halved, doubled and offset by half a step, and with optimiser tolerance tightened 10x. Report the distribution of delta-v and altitude. The claim passes only if the best value is reproduced within 0.5 m/s and 10 km by most runs.
2. [our_error, severity 4, raised by 6] The DE421 and DE442 runs give the identical 108.3 m/s. That is consistent with the DE442 kernel never having been loaded: a silent fallback, stale meta-kernel or furnsh ordering, a cached trajectory, or a survey candidate list reused from the DE421 run. The card shows no evidence that the loaded ephemeris actually changed.
   - Test: Log the loaded kernel list (ktotal/kdata) and the SHA-256 of each BSP at run time for both runs. Compare Earth and Moon spkezr states at several 2035 epochs. They should differ by roughly sub-km amounts, not zero. Rerun on DE442 alone in a fresh process with the survey regenerated from scratch, and confirm the result.
   - Citations: 10.3847/1538-3881/abd414
3. [prior_art, severity 3, raised by 7] The 2035 window, the saving and the flyby altitude may already appear in the Sarin window paper. The card does not say what that paper reports or which model it used, so the result may be a reproduction rather than a new finding.
   - Test: Extract the 2035 delta-v, flyby altitude and model settings from the Sarin paper's tables and compare them with 108.3 m/s and 124 km. A match within tolerance means the claim is a reproduction.
4. [error_calibration, severity 3, raised by 5] No uncertainty is attached to 108.3 m/s or 124 km. The 0.5 m/s and 10 km tolerances are not tied to any budget for integrator, interpolation, grid or ephemeris error.
   - Test: Vary the integrator tolerance by 10x either way, compare results across DE440, DE441 and DE442, and recover an injected known optimum. Check that the resulting spread is well below 0.5 m/s and 10 km.
5. [identifiability, severity 3, raised by 4] The ephemeris-difference argument covers only Earth and Moon. Other bodies (Sun barycentre, Jupiter, asteroid perturbers) may differ more between DE421 and DE442 and move the optimum beyond 0.5 m/s. The cross-ephemeris agreement also has no power to detect shared model errors, such as a missing force term.
   - Test: Swap each body's ephemeris in isolation and perturb the top asteroid perturbers, then report the change in delta-v for each. Benchmark against an independent propagator such as GMAT. A shift above 0.5 m/s fails the claim.
6. [identifiability, severity 2, raised by 2] The epoch, frame and time-scale convention (TDB vs TT) are unspecified. A mismatch could move the flyby altitude by several km.
   - Test: Document the epoch and frame used. Rerun with the epoch shifted by ±1 hour and with an alternate time-scale path, and measure the shift in altitude.
7. [routine_unpublished, severity 2, raised by 2] A single full-model optimisation on a standard ephemeris is routine mission-design output, not a discovery.
   - Test: Check internal mission-design reports and operational tool outputs for the same 2035 window and value.
8. [statistics, severity 2, raised by 1] The number of configurations and models tried before 108.3 m/s was reported is not stated, so a best-of-many selection may inflate the saving.
   - Test: Document every configuration run for C10. Compare the best-of-N result against a randomised-epoch baseline.
9. [identifiability, severity 2, raised by 1] The flyby altitude constraint may be active at the optimum. If so, 124 km and 108.3 m/s are set by the constraint and are not independent outputs.
   - Test: Check the constraint's Lagrange multiplier or bound-hit flag. Sweep the altitude bound and see whether the optimum sits at a corner of the trade-off curve.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 20805 out 17574, cost $0.0927 of $1.00 cap
