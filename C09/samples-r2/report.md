Simulated critique, not expert opinion.

# C09 (samples)

## Forecast
- p_kill: 0.45
- causes: prior_art 0.30, determinism 0.18, our_error 0.17, identifiability 0.12, statistics 0.08, error_calibration 0.05, routine_unpublished 0.05, other 0.05

## Objections, ranked
1. [prior_art, severity 4, raised by 8] The claim restates the conclusion of Jah et al. (1999), which Choi et al. (2021) revisited. Unless the five cases or the method add something new, this is a replication, not a new finding.
   - Test: Tabulate the five cases next to the case sets and delta-v tables in Jah et al. (1999) and Choi et al. (2021). Count the cases that fall outside the prior parameter space or change the winner. If there are none, label the work a replication.
2. [determinism, severity 4, raised by 8] Both trajectory optimisations are multimodal. The 'flyby wins in all five' ranking may flip with the seed, the initial guess, the bounds or the number of revolutions.
   - Test: Run at least 100 random starts per case for both the flyby and direct optimisers, under several seeds and bound settings. The claim holds only if the best flyby beats the best direct in every case, by a margin larger than the spread across runs.
3. [identifiability, severity 4, raised by 4] The 'best direct transfer' baseline may be weak, for example a single apogee burn or one optimised less thoroughly than the flyby. Combined-burn, split-burn or bi-elliptic direct transfers might beat the flyby.
   - Test: Optimise direct transfers across the single-burn, combined Hohmann-plus-plane-change and bi-elliptic families, with the same optimiser and the same multi-start budget as the flyby. Check whether the flyby still wins in all five cases under each family.
4. [our_error, severity 4, raised by 2] The low-inclination case (28.5 degrees) may fail the stated test, because a direct plane change can be cheap there. A single failing case falsifies the all-five claim.
   - Test: Compute the optimal delta-v for flyby and for direct at each inclination with identical departure constraints. Report the sign of the difference per case. The claim fails if direct is cheaper in any case.
5. [our_error, severity 3, raised by 7] The optimiser's internal model, the three-body check and the GMAT/DE442 setup may differ in frame, epoch, force model, lunar gravity treatment or integrator tolerances. A tooling mismatch or input error could create or erase a small margin.
   - Test: Reproduce the published three-body solution to a stated tolerance. Propagate the five optimised trajectories in GMAT and in an independent DE442 integrator, using point-mass and full-force models. Confirm the delta-v ordering is unchanged and the discrepancy is well below the margin.
6. [statistics, severity 3, raised by 5] Five fixed cases cannot show generality. The advantage may depend on lunar phase, lunar node or epoch, and the cases may straddle a boundary between regions where different strategies win.
   - Test: Sweep inclination every 2 degrees from 20 to 90, and sweep launch epoch over a lunar cycle (and the 18.6-year node cycle at one inclination). Report the win fraction with a confidence interval.
7. [error_calibration, severity 3, raised by 3] There is no uncertainty margin on the pass threshold. Small flyby-minus-direct differences may lie within numerical or modelling error, set by integrator and convergence tolerances.
   - Test: Vary the integrator and optimiser tolerances by an order of magnitude and the ephemeris settings. Report the spread of the flyby-minus-direct difference. The claim passes only if the difference exceeds that spread in all cases.
8. [identifiability, severity 3, raised by 1] The ranking may depend on model fidelity. Patched-conic, circular restricted three-body and full-ephemeris models may disagree on which strategy wins.
   - Test: Compute each case in patched-conic, CR3BP and full DE442 GMAT models with the same cost definition. Check whether the sign of the flyby-minus-direct difference is consistent across models.
9. [other, severity 2, raised by 2] A single published three-body check validates only one configuration. It does not show the optimiser converges across the 28.5 to 80 degree range.
   - Test: Validate against at least two independent published solutions spanning the range. Report the delta-v discrepancy relative to the five-case margins.
10. [routine_unpublished, severity 2, raised by 1] Mission designers already use lunar flybys for large plane changes as routine practice.
   - Test: Survey mission design documents for lunar-flyby plane changes at 28.5 to 80 degrees. If the comparison is routine, reframe the claim as validation rather than discovery.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 18138 out 14364, cost $0.0837 of $1.00 cap
