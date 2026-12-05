Simulated critique, not expert opinion.

# C03 (panel)

## Forecast
- p_kill: 0.37
- causes: determinism 0.20, identifiability 0.15, error_calibration 0.15, prior_art 0.15, our_error 0.12, statistics 0.10, routine_unpublished 0.08, other 0.05

## Objections, ranked
1. [error_calibration, severity 4, raised by 6] The flat cost floor is a 77 m/s spread (about 1.6%). Moving from CR3BP to DE421 plus lunar gravity, or to GMAT, can plausibly shift delta-v by a similar amount. No model-mismatch error budget is given, so 'flat' is not shown to be resolved against fidelity effects.
   - Test: Propagate the cheapest orbit per perilune class with matched initial states and epochs in CR3BP, DE421 plus lunar gravity, and GMAT. Report the per-orbit shifts. Flatness holds only if the cross-class spread stays inside a pre-registered model-mismatch band in all three models.
2. [determinism, severity 4, raised by 6] The 'up to 19 ranks' flyby bias may come from near-tied costs, tie-breaking, differential-corrector basins, seeds or integrator tolerances rather than from the flyby. No null baseline or seed spread is reported.
   - Test: Re-run the flyby and no-flyby rankings over at least 20 seeds, several integrator tolerances and several tie-breaking rules. Build a null from perturbed initial conditions. The bias counts only if the real shift exceeds the 99th percentile of the null and the seed spread.
3. [prior_art, severity 3, raised by 7] Novelty is unclear relative to Whitley and Martinez 2016, Qiao, Zheng and Qi 2024, and later NRHO/DRO staging-cost studies. Those works may already report a per-class cost floor or flyby-driven reordering.
   - Test: Tabulate the minimum transfer delta-v per perilune class and any ranking results from the cited works under matched assumptions. If they agree within uncertainty, reframe the claim as confirmation.
   - Citations: Whitley and Martinez 2016, Options for staging orbits in cislunar space, IEEE Aerospace Conference; Qiao, Zheng and Qi 2024
4. [statistics, severity 3, raised by 5] The 'persist' pass criterion is not quantified: there is no tolerance for floor shift, rank preservation or the meaning of persistence. The test can therefore be read as passing or failing almost arbitrarily.
   - Test: Pre-register numeric thresholds, for example a floor shift below X m/s, the same top-5 families per class, and Spearman correlation above a threshold. Report the outcome against these thresholds.
5. [our_error, severity 3, raised by 5] The claim of full-catalogue coverage is unverified. Convergence failures, binning or continuation gaps may silently drop families. The GMAT re-run likely covers only a subset, so the floor may be a survivorship or catalogue-coverage artefact.
   - Test: Report catalogue counts in each model: entries in, converged, and dropped at each step. Re-check the floor on the intersection of families converged in all three models and on the dropped families. State the GMAT sample size.
6. [identifiability, severity 3, raised by 5] The flatness and the rank shift may be produced by the catalogue sampling density, the cost metric or burn decomposition, or the flyby epoch and phase, rather than by the claimed physics or flyby effect.
   - Test: Refine and coarsen the perilune grid, decompose the delta-v budget, and sweep flyby epoch and phase over a synodic month against an equal-impulse non-flyby null. The claim holds only if the floor and rank shift survive and the null shows no comparable shifts.
7. [our_error, severity 3, raised by 3] Frame, time-system or unit mismatches between the CR3BP pipeline, DE421 and GMAT, or shared initial guesses, could create spurious agreement or spurious shifts.
   - Test: Propagate one reference transfer through all pipelines and an independent propagator. Confirm state agreement within a stated tolerance in a common frame and time scale.
8. [determinism, severity 3, raised by 2] The input versions are unpinned: DE421 file, GMAT build, catalogue snapshot and lunar gravity model are not stated. Results across software versions are untested.
   - Test: Record all versions and re-run from a clean environment on two machines and two GMAT versions. Per-class minima must agree to within 1 m/s.
9. [statistics, severity 3, raised by 1] The best value is the minimum over many catalogue candidates, so it is biased low. There is no held-out check and no count of configurations tried.
   - Test: Define the floor on half of the catalogue and bootstrap it on the held-out half. Report the full count of screening configurations tried.
10. [routine_unpublished, severity 2, raised by 3] Screening with ephemeris and GMAT validation is routine, often unpublished, practice in mission-design groups.
   - Test: Survey agency technical reports and practitioners for catalogue-wide delta-v screening that reports a floor or flyby reshuffling.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Whitley and Martinez 2016, Options for staging orbits in cislunar space, IEEE Aerospace Conference: no identifier
- Qiao, Zheng and Qi 2024: no identifier

## Cost
- calls 9, tokens in 21991 out 19565, cost $0.1013 of $1.00 cap
