Simulated critique, not expert opinion.

# C09 (panel)

## Forecast
- p_kill: 0.47
- causes: prior_art 0.33, identifiability 0.17, determinism 0.15, our_error 0.12, statistics 0.07, routine_unpublished 0.07, error_calibration 0.05, other 0.04

## Objections, ranked
1. [prior_art, severity 4, raised by 8] The headline conclusion restates Jah et al. (1999). Re-running the comparison for five cases on DE442 and GMAT is a replication. The card does not say what is new beyond the updated ephemeris and toolchain.
   - Test: Tabulate the cases, inclinations, epochs and delta-v values from Jah et al. (1999) next to the five new cases. If the new cases fall inside the 1999 parameter range and agree within the modelling uncertainty, reframe the claim as a modern re-verification.
   - Citations: Jah, Potterveld, Rustick & Madler 1999
2. [identifiability, severity 4, raised by 7] The direct-transfer baseline may be weaker than the flyby search: a single-burn rather than split or combined burn, fewer free variables, a narrower window or fewer starts. The flyby win could then come from unequal search effort rather than from the physics.
   - Test: Optimise the direct transfer as a single burn, a split burn and a combined burn. Give it the same epoch grid, time-of-flight bounds, number of multi-starts and cost function as the flyby search. Confirm that the flyby still wins in all five cases against the strongest direct baseline, and check it against the analytic plane-change cost.
3. [determinism, severity 3, raised by 7] The winner in each case comes from local optimisers on non-convex problems. The result may flip with the seed or initial guess, the optimiser settings, the GMAT version, the integrator tolerance or the DE442 kernel, and none of these is pinned.
   - Test: Run 50 to 100 multi-starts per case under two optimiser settings, two GMAT versions and two integrator tolerances, with the SPK hash recorded. The claim fails if any case changes sign.
4. [our_error, severity 3, raised by 7] The method was validated against a single published three-body solution, with the reference and tolerance unstated. This leaves frame, unit, epoch or model errors undetected, and it does not validate the direct-transfer model.
   - Test: Name the reference and pre-state a tolerance. Benchmark the pipeline against at least two further independent solutions across the inclination range, including an analytic case. Cross-propagate all five cases in an independent propagator and require discrepancies below the flyby-direct margin.
5. [prior_art, severity 3, raised by 5] Choi et al. (2021) is listed as prior work, but the card does not say whether it already covers flyby-versus-direct comparisons over 28.5 to 80 degrees, which would narrow the novelty further.
   - Test: Extract the inclinations, baseline definitions and delta-v results from Choi et al. (2021). Report any overlap with the five cases and any disagreement larger than the stated uncertainty.
   - Citations: Choi et al. 2021
6. [identifiability, severity 3, raised by 4] Each case uses a single epoch. The flyby's plane-change benefit depends on the Moon's phase and node, so a win at one epoch may not generalise across synodic or nodal cycles.
   - Test: Sweep the departure epoch over a full synodic month, and over the lunar nodal cycle where feasible, for each inclination. Report the fraction of epochs in which the flyby wins.
7. [error_calibration, severity 3, raised by 4] No delta-v margin or uncertainty budget is reported. Ephemeris, finite-burn and force-model differences could exceed the margin, so a 'win' may fall within modelling error.
   - Test: Report the per-case margin. Propagate ephemeris and finite-burn variants plus dispersion Monte Carlo through each case. Count a case as a win only if its margin exceeds the propagated spread.
8. [statistics, severity 2, raised by 2] Five cases with an all-or-nothing criterion carry little evidential weight. The search history is not reported, so undisclosed configurations may have been tried before the cases were fixed.
   - Test: Release the full configuration log. Run on at least 30 fresh inclination and epoch cases not used during development, and report the win fraction with a confidence interval.
9. [routine_unpublished, severity 2, raised by 1] Lunar-assisted versus direct plane-change trade studies are a routine, unpublished part of mission design.
   - Test: Survey mission-design practice and trade-study literature for whether this comparison is a standard deliverable.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Jah, Potterveld, Rustick & Madler 1999: no identifier
- Choi et al. 2021: no identifier

## Cost
- calls 9, tokens in 20619 out 17264, cost $0.0889 of $1.00 cap
