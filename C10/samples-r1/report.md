Simulated critique, not expert opinion.

# C10 (samples)

## Forecast
- p_kill: 0.25
- causes: our_error 0.35, determinism 0.27, prior_art 0.10, identifiability 0.08, error_calibration 0.07, statistics 0.05, other 0.05, routine_unpublished 0.03

## Objections, ranked
1. [our_error, severity 4, raised by 8] The DE442 result is identical to the DE421 result (108.3 m/s). That suggests the DE442 kernel may never have been loaded, for example through a stale metakernel, a cached kernel pool, a misconfigured path or a reused cached solution. The claim gives no evidence that DE442 was the active kernel.
   - Test: Log the loaded SPK, PCK and LSK kernel names and checksums at run time. Rerun the DE442 case in a fresh process with only DE442 furnished. Compare Earth and Moon state vectors at the 2035 epoch from both kernels and confirm they differ at the sub-km level. Pass if the log shows DE442 and the cold-start run reproduces 108.3 ±0.5 m/s.
   - Citations: 10.3847/1538-3881/abd414
2. [determinism, severity 4, raised by 8] The optimum comes from a single run of a nonconvex optimisation. It may depend on the starting guess, the seed, the grid resolution or the convergence tolerance. The 0.5 m/s pass band is not shown to be wider than the optimiser's own variation. Matching results on the two ephemerides may only mean both runs landed in the same local minimum from the same start.
   - Test: Run the DE442 full-model optimisation from at least 20 to 50 randomised or Latin-hypercube initial guesses, at two or more grid resolutions and at two convergence tolerances. Pass if the best converged solution is within 0.5 m/s of 108.3 m/s and 10 km of 124 km, and no run finds a lower delta-v.
3. [identifiability, severity 3, raised by 6] The argument that DE442 and DE421 differ by under 1 km for Earth and Moon does not cover the quantity that matters. The flyby geometry and delta-v also depend on other planets, on asteroid perturbers and on how the difference accumulates over the transfer. Ephemeris sensitivity was never measured directly.
   - Test: Without re-optimising, propagate the same optimal controls on DE421 and on DE442. Also difference every force-model body over the 2035 window. Pass if the flyby altitude changes by less than 10 km and the delta-v by less than 0.5 m/s.
   - Citations: 10.3847/1538-3881/abd414
4. [error_calibration, severity 3, raised by 6] No uncertainty is attached to 108.3 m/s or 124 km. Sensitivity to integrator tolerance, SPICE interpolation, force-model terms (relativistic, asteroid), frame choice and close-approach body model (radius, gravity field) was not tested.
   - Test: Vary integrator tolerance from 1e-10 to 1e-13, toggle the relativistic and asteroid terms, try alternate frames and use two planetary radius and gravity settings. Pass if every variant stays within 0.5 m/s and 10 km.
5. [prior_art, severity 2, raised by 8] The Sarin window paper may already report this 2035 optimum or this flyby geometry. The claim does not state what is new relative to it.
   - Test: Extract the 2035 delta-v and flyby altitude from the Sarin window paper under matched assumptions. If they agree within 0.5 m/s and 10 km, flag the claim as already published. Otherwise document the model difference.
6. [other, severity 2, raised by 2] The full-model force model and survey settings are underspecified, so the claim cannot be reproduced independently. The flyby body and the altitude constraint are not stated.
   - Test: Publish the full spec: force model, tolerances, constraints, grid, kernel list and flyby body. Have an independent team reproduce the result from the spec alone. Pass if they obtain 108.3 ±0.5 m/s and 124 ±10 km, with smooth variation at neighbouring epochs.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 11, tokens in 23391 out 18237, cost $0.0836 of $1.00 cap
