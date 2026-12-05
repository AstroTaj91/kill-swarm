Simulated critique, not expert opinion.

# C03 (samples)

## Forecast
- p_kill: 0.35
- causes: identifiability 0.20, determinism 0.20, our_error 0.14, statistics 0.11, error_calibration 0.10, prior_art 0.10, other 0.10, routine_unpublished 0.05

## Objections, ranked
1. [determinism, severity 4, raised by 8] The flyby screening bias (shifts of up to 19 ranks) may reflect instability among near-tied families. Such shifts could come from integrator or targeting tolerance, initial guesses, catalogue order, or solver differences between GMAT and the in-house code, rather than from physics.
   - Test: Repeat the ranking with at least two integrator tolerances, perturbed initial guesses, shuffled catalogue order and two GMAT versions. Bootstrap the delta-v values within convergence tolerance to build a null distribution of rank changes. Compare the observed shifts against that null and against a flyby-free control, and report Spearman or Kendall correlation.
2. [identifiability, severity 4, raised by 7] The flat cost floor rests on a narrow spread of about 77 m/s (4,759 to 4,836 m/s). Moving from the three-body model to DE421 plus lunar gravity, with epoch dependence, can shift transfer delta-v by amounts of that order. The floor may then lose its flatness, or stay flat only because every class shifts together.
   - Test: Re-optimise the cheapest orbit per perilune class in the CR3BP, in DE421 plus lunar gravity, and in GMAT, using identical boundary conditions and an epoch sweep over at least one synodic month. Report the per-class offsets and the spread across classes. The finding passes only if the spread stays below a pre-registered bound and the class ordering and the minimum-cost family are preserved.
3. [other, severity 3, raised by 8] The pass criterion ('both findings persist') is not quantified. There is no tolerance on the cost floor and no rank-correlation or sign/magnitude threshold for the flyby bias, so the claim can be judged passed or failed after the fact.
   - Test: Pre-register numeric thresholds before re-running, for example a floor within ±X m/s, Spearman correlation above 0.9, and a flyby shift of the same sign and within tolerance. Report pass or fail against them.
4. [prior_art, severity 3, raised by 8] The cited prior work (Qiao, Zheng and Qi 2024; Whitley and Martinez 2016) may already report similar cost floors or flyby-driven ranking effects.
   - Test: Tabulate the minimum-delta-v values and any flyby or ranking results in both papers for the same perilune classes. If they match, narrow the claim to the ephemeris and GMAT validation.
   - Citations: Qiao, Zheng and Qi 2024; Whitley and Martinez 2016
5. [our_error, severity 3, raised by 7] The claim of full-catalogue coverage is likely overstated. Some orbits may fail to converge or be filtered out in the DE421 or GMAT runs, so the models may be compared on different subsets.
   - Test: Report the entries attempted, converged and excluded in each model. Recompute the floor and rank bias on the common converged subset, and on random 20% subsamples.
   - Citations: JPL periodic orbit catalogue
6. [identifiability, severity 3, raised by 3] The flyby bias may be an artifact of how the powered flyby is modelled (patch point, burn timing, fixed insertion location), not a property of flybys.
   - Test: Vary or randomise the flyby patch point, burn epoch and insertion phase, and check whether the rank shifts and their sign persist across these conventions.
7. [our_error, severity 3, raised by 3] Frame, time-system, unit or shared-pipeline mismatches between the in-house code and GMAT could cause spurious offsets, or spurious agreement that is not independent validation.
   - Test: Propagate a published cislunar benchmark transfer through all three models from the same state and epoch, and confirm agreement within tolerance. Document the frames and time systems (TDB vs TT, Moon-centred vs barycentric) and run GMAT with an independently specified force model.
   - Citations: Whitley and Martinez 2016
8. [statistics, severity 2, raised by 2] The flatness of the floor may be an artifact of discrete catalogue sampling resolution.
   - Test: Densify or interpolate the orbit families, then recompute the per-class minima and report the spread against sampling step size.
9. [routine_unpublished, severity 2, raised by 2] Re-screening orbit families with ephemeris models and GMAT is routine in mission design, so this may be a verification exercise rather than a discovery.
   - Test: Survey operational mission-design documentation or practitioners on whether this re-screening is standard practice.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Qiao, Zheng and Qi 2024: no identifier
- Whitley and Martinez 2016: no identifier
- JPL periodic orbit catalogue: no identifier
- Whitley and Martinez 2016: no identifier

## Cost
- calls 9, tokens in 21180 out 16282, cost $0.0932 of $1.00 cap
