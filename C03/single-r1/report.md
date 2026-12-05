Simulated critique, not expert opinion.

# C03 (single)

## Forecast
- p_kill: 0.45
- causes: our_error 0.25, determinism 0.22, prior_art 0.15, identifiability 0.12, error_calibration 0.08, routine_unpublished 0.08, statistics 0.05, other 0.05

## Objections, ranked
1. [our_error, severity 4, raised by 1] Catalogue CR3BP periodic orbits are not periodic in an ephemeris model. They must be differentially corrected into quasi-periodic analogues, and some families (e.g. unstable DROs, high-amplitude Lyapunov orbits) may fail to converge or drift. 'Full catalogue' screening in DE421 may silently drop families, which would bias the comparison.
   - Test: Report the convergence rate of the ephemeris correction per family. Recompute the floor and rank shifts using only families that converged in both models and check that the findings survive.
2. [determinism, severity 4, raised by 1] Ephemeris results depend on the epoch, so the cost floor and the flyby rank shifts may vary with Sun–Earth–Moon geometry. A single epoch could pass or fail by chance.
   - Test: Repeat the ephemeris screening over at least 12 epochs spanning one Saros/lunar-nodal cycle. Report the distribution of the floor spread and of the maximum rank shift; the claim holds if both findings appear in at least 90% of epochs.
3. [other, severity 3, raised by 1] 'Persist' has no stated tolerance. A 'flat cost floor' (4,759–4,836 m/s, a spread of about 77 m/s) could look flat or not depending on the threshold, and ephemeris effects such as solar perturbation and lunar eccentricity can shift transfer costs by tens of m/s. Pass or fail is therefore ill-defined.
   - Test: Pre-register a tolerance, e.g. a floor spread under 100 m/s and the same cheapest family per perilune class. Recompute in DE421 and GMAT and report the spread and rank agreement (Kendall tau) against the CR3BP results.
4. [determinism, severity 3, raised by 1] The 19-rank flyby shift could reflect optimizer local minima or initial-guess sensitivity in the powered-flyby transfer optimization rather than a physical screening bias.
   - Test: Re-run the flyby optimization from at least 20 random initial guesses per family. Check whether the rank shifts are stable to within 2 ranks.
5. [our_error, severity 3, raised by 1] GMAT and the in-house DE421 model may share assumptions (the same DE kernel and lunar gravity field), so agreement between them is not independent validation. Mismatched frames or units (e.g. the frames chosen for the lunar gravity field, or time systems) are a common source of bugs.
   - Test: Propagate 5 reference trajectories in both tools with identical force models. Compare state residuals after 30 days; differences above about 1 km indicate a setup error.
6. [prior_art, severity 3, raised by 1] The idea that cost is insensitive to orbit choice and that lunar flybys reorder transfer costs has been noted in NRHO/gateway trade studies and lunar flyby transfer literature, so novelty may be limited.
   - Test: Compare against Whitley and Martinez 2016 and Qiao et al. 2024 for reported cost ranges across families and flyby benefits. If these already report a near-constant floor or flyby reordering, the claim reduces to confirmation.
   - Citations: Whitley, R. and Martinez, R., 'Options for Staging Orbits in Cislunar Space', IEEE Aerospace Conference 2016
7. [identifiability, severity 3, raised by 1] The flat floor may be set by a fixed departure leg (e.g. LEO escape at about 3.1 km/s dominating the total), not by a property of the depot orbits. If so, the floor's persistence across models is trivially expected and does not discriminate between explanations.
   - Test: Decompose the delta-v into departure, flyby and insertion legs. Check whether the insertion component alone still shows a flat floor across perilune classes in the ephemeris model.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Whitley, R. and Martinez, R., 'Options for Staging Orbits in Cislunar Space', IEEE Aerospace Conference 2016: no identifier

## Cost
- calls 1, tokens in 1070 out 1493, cost $0.0341 of $1.00 cap
