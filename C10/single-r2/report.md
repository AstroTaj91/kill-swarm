Simulated critique, not expert opinion.

# C10 (single)

## Forecast
- p_kill: 0.27
- causes: our_error 0.38, determinism 0.35, other 0.08, identifiability 0.05, prior_art 0.05, error_calibration 0.04, routine_unpublished 0.03, statistics 0.02

## Objections, ranked
1. [our_error, severity 4, raised by 1] The evidence shows a DE421 run, not a DE442 run. The DE442 figure looks inferred from the small ephemeris difference rather than computed. If the 'DE442' run happened, it may have quietly loaded the DE421 kernel or a cached result, since the outputs are identical to 0.1 m/s.
   - Test: Rerun with only de442.bsp furnished (no de421.bsp in the meta-kernel). Log the kernel via ktotal/kdata. Confirm that Earth–Moon state vectors at the flyby epoch differ from DE421 by a non-zero amount. Then report the optimum.
2. [determinism, severity 3, raised by 1] Low lunar flybys near 124 km are highly sensitive. Ephemeris shifts of hundreds of metres, amplified through the flyby B-plane, can move the optimiser to a different local minimum. The grid survey may then seed a different basin, so the saving and altitude can move by more than the tolerance.
   - Test: Run the full-model optimiser on DE442 from the top N survey seeds and from perturbed initial guesses. Check that the best solution stays within 0.5 m/s and 10 km of 108.3 m/s and 124 km, and that the result is stable across solver versions and tolerances.
3. [identifiability, severity 2, raised by 1] 'Under 1 km for Earth and Moon' does not show that the optimum is invariant. Planetary perturber positions and the lunar orientation/gravity frame kernels tied to DE442 versus DE421 may differ, and non-spherical lunar gravity at 124 km depends on the frame.
   - Test: Swap ephemeris, PCK and frame kernels one at a time and attribute the Δv change to each. Every swap should shift Δv by less than 0.5 m/s.
4. [error_calibration, severity 2, raised by 1] The quoted precision of 0.1 m/s may be within the optimiser's convergence tolerance or integrator error, so agreement to 0.5 m/s may not be meaningful.
   - Test: Tighten the integrator and optimiser tolerances by 10x and 100x on DE442. The Δv should change by much less than 0.5 m/s.
5. [prior_art, severity 1, raised by 1] The 2035 window optimum may already be reported in the cited Sarin window paper, which would limit novelty.
   - Test: Compare against the published window Δv and flyby altitude in the Sarin paper.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 1036 out 1241, cost $0.0290 of $1.00 cap
