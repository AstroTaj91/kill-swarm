Simulated critique, not expert opinion.

# C03 (single)

## Forecast
- p_kill: 0.50
- causes: our_error 0.25, determinism 0.25, prior_art 0.15, identifiability 0.10, routine_unpublished 0.10, statistics 0.05, error_calibration 0.05, other 0.05

## Objections, ranked
1. [determinism, severity 4, raised by 1] Periodic orbits from the CR3BP catalogue do not stay periodic under DE421 ephemerides. The real-ephemeris costs depend on how orbits are converged, on the epoch and on the number of revolutions. A 'flat floor' of 4,759 to 4,836 m/s (a spread of about 1.6%) could appear or disappear depending on these choices.
   - Test: Re-converge the quasi-periodic ephemeris orbits at three or more epochs spread across an 18.6-year lunar nodal cycle and with different revolution counts. Recompute the cheapest cost per perilune class. If the cross-class spread exceeds about 3% or the ranking reverses, the finding fails.
2. [identifiability, severity 3, raised by 1] GMAT is not an independent check if the same transfer design, initial guesses and differential corrector targets are fed into it. Agreement may only reflect the shared inputs, not robustness of the result.
   - Test: Use independently generated transfers in GMAT, built with its own targeting from LEO, and compare per-class minima to the model within a stated tolerance, e.g. 1%.
3. [our_error, severity 3, raised by 1] The 19-rank shift from a powered flyby may be an artifact of how the screening was set up. Possible sources are the flyby altitude bounds, the departure orbit and the choice of the minimum over a coarse grid. Rank changes among families with nearly identical costs are expected, so they are not meaningful.
   - Test: Bootstrap or perturb the grid resolution and flyby constraints, then compute the Kendall tau between ranks with and without the flyby. Report rank shifts only where the cost difference exceeds the model error.
4. [prior_art, severity 3, raised by 1] Earlier cislunar transfer surveys, including Whitley and Martinez 2016 and work on NRHO/DRO cost comparisons, already report similar near-uniform transfer costs and the benefit of lunar flybys. Both findings may therefore be known.
   - Test: Compare the per-class minima and the flyby effect with tables in Whitley & Martinez 2016 and Qiao et al. 2024. If they agree within 2%, the result is not novel.
   - Citations: Whitley R., Martinez R., 'Options for Staging Orbits in Cislunar Space', IEEE Aerospace Conference 2016
5. [our_error, severity 2, raised by 1] 'Full catalogue' coverage is doubtful. The JPL catalogue is sampled, and some families, such as resonant orbits, may be truncated. Missing members could move the cost floor.
   - Test: List the families and members screened against the JPL API counts, and densify the sampling to check that the minima are stable.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Whitley R., Martinez R., 'Options for Staging Orbits in Cislunar Space', IEEE Aerospace Conference 2016: no identifier

## Cost
- calls 1, tokens in 1070 out 1097, cost $0.0262 of $1.00 cap
