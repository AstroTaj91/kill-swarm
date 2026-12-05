Simulated critique, not expert opinion.

# C03 (samples)

## Forecast
- p_kill: 0.33
- causes: identifiability 0.22, determinism 0.19, error_calibration 0.13, our_error 0.13, prior_art 0.11, statistics 0.10, routine_unpublished 0.06, other 0.06

## Objections, ranked
1. [determinism, severity 4, raised by 7] The flyby rank shift (up to 19 ranks) may be numerical rather than physical. Rankings of near-tied families can reorder under changes in integrator tolerance, solver seeds, GMAT force-model or version settings, start epoch, lunar gravity truncation, or catalogue ordering and tie-breaking.
   - Test: Repeat the full screen over a grid of at least 3 integrator tolerances, shooting-solver seeds, start epochs, lunar gravity degree (e.g. 8 vs 30), two GMAT configurations, and shuffled catalogue order. Report the rank-displacement distribution and Spearman correlation across runs. The finding fails if the maximum shift or its sign is unstable across the grid.
2. [error_calibration, severity 4, raised by 6] The flat cost floor spans only about 77 m/s (4,759 to 4,836 m/s, roughly 1.6%). Moving from the CR3BP to DE421 plus lunar gravity and GMAT can shift transfer costs by a comparable or larger amount. The floor may therefore move, lose its flatness, or reorder its classes.
   - Test: Re-optimise the cheapest orbit per perilune class in CR3BP, DE421 plus lunar gravity, and GMAT. Use identical initial families, perilune definitions and epochs. Report the per-class deltas and the cross-class spread. The floor fails if the model-to-model offset varies across classes by more than the floor spread, or if the class ordering changes.
3. [identifiability, severity 4, raised by 5] The flyby bias may be an artifact of the screening design rather than a physical effect. Candidate sources are the flyby modelling (patched-conic or impulsive), the flyby epoch, phase or bending constraints, the CR3BP mass ratio and epoch choices, and near-tied costs, where cost gaps are smaller than the cross-model discrepancy.
   - Test: Sweep flyby model, epoch, phase and magnitude, and the CR3BP mass ratio. Check whether families that move by large ranks have cost gaps larger than the CR3BP-to-DE421 cost discrepancy. The bias holds only if it keeps its sign and exceeds a set threshold across most of the grid and in GMAT.
4. [our_error, severity 3, raised by 8] The claim of 'full catalogue' coverage is asserted, not shown. Filtering, or convergence failures in DE421 or GMAT, could silently drop orbits. That would bias both the floor and the rank statistics and break like-for-like comparison across models.
   - Test: Count the catalogue entries attempted, converged and retained in each of the three models, and list exclusions with reasons. Confirm the same orbit set is used across models. Show that the floor and rank results do not change when dropped orbits are included or bounded.
5. [other, severity 3, raised by 7] The pass criterion ('both findings persist') has no numeric tolerance for either the floor spread or the rank shift. The claim could be read as passing or failing on wording alone.
   - Test: Pre-register thresholds before re-running: a maximum floor spread in m/s with class ordering preserved, and a minimum Kendall tau or Spearman correlation between rankings plus a minimum flyby rank shift. Report pass or fail against each threshold for DE421 and GMAT.
6. [prior_art, severity 2, raised by 8] Novelty is not established. The cited works may already report cost floors or flyby-driven reordering of cislunar periodic-orbit families.
   - Test: Tabulate every quantitative cost or ranking result in both cited papers on matched orbit classes. If the same floor or bias appears there, reframe the claim as a confirmation.
   - Citations: Whitley and Martinez 2016; Qiao, Zheng and Qi 2024
7. [our_error, severity 2, raised by 3] Frame, time-system or unit conversion errors between the CR3BP, DE421 and GMAT pipelines (rotating vs inertial frame, TDB vs UTC, nondimensional vs km units) could produce apparent shifts in the floor or the ranks.
   - Test: Run a published benchmark orbit or transfer (e.g. a known NRHO or halo case) through all three pipelines. Confirm the state vectors and delta-v match the published values within tolerance before comparing catalogue results.
8. [statistics, severity 2, raised by 3] No uncertainty is reported for the floor values or the rank shifts. Without one, cross-model differences cannot be judged significant or separated from discretization or model error.
   - Test: Bootstrap over catalogue members within each class and propagate tolerance-sweep errors. Report intervals on the cheapest cost and the rank shifts, and test whether the cross-model differences exceed them.
9. [identifiability, severity 2, raised by 1] Agreement across models does not identify which perturbation drives the floor, because the Sun and Earth terms are added together.
   - Test: Run an ablation: CR3BP plus Sun only, CR3BP plus Earth eccentricity only, and a bicircular model. Report which term moves the floor and the ranking.
10. [routine_unpublished, severity 2, raised by 1] Higher-fidelity ephemeris and GMAT evaluation of cislunar staging orbits is routine, unpublished trade-study practice in mission design.
   - Test: Survey agency technical reports and mission-design literature for equivalent cost-floor and flyby-reordering trade studies.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Whitley and Martinez 2016: no identifier
- Qiao, Zheng and Qi 2024: no identifier

## Cost
- calls 9, tokens in 20901 out 17039, cost $0.1011 of $1.00 cap
