Simulated critique, not expert opinion.

# C03 (panel)

## Forecast
- p_kill: 0.42
- causes: determinism 0.18, identifiability 0.17, prior_art 0.14, statistics 0.12, error_calibration 0.12, our_error 0.12, routine_unpublished 0.10, other 0.05

## Objections, ranked
1. [determinism, severity 4, raised by 6] The 19-rank flyby reordering is a rank statistic among close-cost families. It may be driven by integrator tolerance, shooting convergence, tie-breaking, epoch or phase grid, class bin edges, or GMAT and ephemeris version, rather than by the flyby physics.
   - Test: Re-run the ranking under at least 3 tolerances, 2 epoch grids or 10 epochs, 20 initial-guess seeds, shuffled catalogue order and 2 GMAT versions. Report Kendall tau and the per-family rank-shift distribution. The bias holds only if the flyby shift exceeds this spread and keeps its sign in every variant.
2. [error_calibration, severity 4, raised by 5] The 77 m/s spread of the cost floor (4,759 to 4,836 m/s) carries no uncertainty. It is comparable to optimizer and corrector noise and to the shift expected when moving from CR3BP to DE421 plus lunar gravity and GMAT. 'Flat' may therefore mean 'not resolved', and the floor may not survive the change of model.
   - Test: Per perilune class, report the minimum delta-v in CR3BP, in DE421 plus lunar gravity and in GMAT, with fixed epoch and force model. Re-converge each minimum over several tolerances and initial guesses to estimate within-class noise. The floor passes only if it stays flat within a pre-set tolerance and the model-to-model shift is smaller than that tolerance.
3. [our_error, severity 4, raised by 2] The card states that the findings hold in DE421 and GMAT, but the evidence reports only three-body numbers. No ephemeris or GMAT results are shown, so the claim's own pass test cannot be checked.
   - Test: Publish a side-by-side table of CR3BP, DE421 and GMAT minimum delta-v and family ranks for every perilune class, then apply the pass criterion to it.
4. [our_error, severity 4, raised by 2] The DE421 and GMAT checks may not be independent. If they reuse the same CR3BP initial conditions, unit conversion, mu constants or delta-v definition, a shared error or targeting artefact would reproduce the same floor and ranks in both, so agreement would validate nothing.
   - Test: Re-solve the targeting independently in DE421 and in GMAT from the same endpoints, without importing CR3BP states. Verify the Jacobi constant and other invariants through two separate conversion pipelines, then compare the floor and the rank ordering.
5. [other, severity 3, raised by 7] The pass criterion 'persist' has no numeric threshold for floor width or rank shift. The claim can therefore be read as passed after seeing almost any result.
   - Test: Pre-register tolerances, for example a floor shift under 50 m/s and a flyby rank shift that keeps its sign with a CI excluding zero. Apply them unchanged to the DE421 and GMAT runs and report pass or fail.
6. [prior_art, severity 3, raised by 7] Novelty is not checked against the cited prior work. Whitley and Martinez 2016 and Qiao, Zheng and Qi 2024 may already report a flat cost plateau across perilune classes or flyby-driven reordering of orbit families.
   - Test: Extract the delta-v versus perilune tables and any family rankings from both papers. Compare them with the claimed floor and rank shifts under matched assumptions. If either paper reports the same floor or reordering, the finding is not new.
   - Citations: Whitley, R. and Martinez, R. (2016), Options for Staging Orbits in Cislunar Space, IEEE Aerospace Conference; Qiao, Zheng and Qi 2024
7. [identifiability, severity 3, raised by 5] The flyby bias is confounded with perilune altitude, the lunar gravity model, epoch, the ranking metric and the catalogue parameterisation. The data cannot separate a flyby effect from these rivals.
   - Test: Vary flyby epoch, gravity model, cost metric and an independent family generator separately. Regress rank shift on flyby presence with perilune class as a covariate. The attribution fails if the flyby coefficient vanishes.
8. [statistics, severity 3, raised by 5] 'Full catalogue' coverage is not shown. Non-converged or filtered entries, and families missed by continuation, may make the screen a selected subset.
   - Test: Report entries attempted, converged, excluded and binned, against the catalogue total. Regenerate families from independent seeds. Re-rank with failed entries counted as worst-rank and check whether the conclusions change.
9. [routine_unpublished, severity 3, raised by 4] Re-checking CR3BP catalogue screens in ephemeris models and GMAT is routine validation in mission-design groups. The result may be an expected validation step rather than a discovery.
   - Test: Survey mission-design workflows and NRHO/DRO validation studies, and ask practitioners whether this cross-check is standard and whether they would predict the floor and the reordering.
10. [identifiability, severity 3, raised by 2] The flat floor may be an artefact of catalogue sampling density or of taking a minimum over many similar orbits. The per-class minimum then reflects which orbits happen to be sampled rather than a true cost plateau.
   - Test: Resample the catalogue to uniform density in perilune and Jacobi constant, or bootstrap random subsets of equal per-class size. Build a null distribution of per-class minima and check whether the observed floor differs from it.
11. [statistics, severity 3, raised by 2] The headline maximum rank shift of 19 is taken over many families and classes with no correction for multiple comparisons, so it is inflated by selection.
   - Test: Run a permutation test that shuffles flyby labels within classes. Compare the observed maximum shift with the permuted maxima and apply a Holm correction.
12. [determinism, severity 2, raised by 1] Results depend on pinning the DE421 file and the GMAT build. DE421 is superseded, and sensitivity to the ephemeris version is not reported.
   - Test: Rerun with a later ephemeris version, record file checksums, and report the changes in the floor and in family ranks.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Whitley, R. and Martinez, R. (2016), Options for Staging Orbits in Cislunar Space, IEEE Aerospace Conference: no identifier
- Qiao, Zheng and Qi 2024: no identifier

## Cost
- calls 10, tokens in 25127 out 21257, cost $0.1121 of $1.00 cap
