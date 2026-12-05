Simulated critique, not expert opinion.

# C02 (panel)

## Forecast
- p_kill: 0.60
- causes: statistics 0.27, identifiability 0.25, error_calibration 0.17, our_error 0.10, prior_art 0.07, determinism 0.06, routine_unpublished 0.04, other 0.04

## Objections, ranked
1. [statistics, severity 5, raised by 8] No global false-alarm probability is given. Three hits among 496 stars, searched over a 20 to 4,000 day period grid, have no trials factor or look-elsewhere correction and no injection-recovery calibration. The alias, scan-angle and split-half checks have no stated null distribution, so the three hits could be the expected noise tail.
   - Test: Run the identical pipeline on noise-only versions of the 496 stars (shuffled residuals or simulated DR4-like epochs), on matched control white dwarfs, and with injected companions. Report the global false-alarm count at the adopted threshold, corrected over periods and stars. The claim survives only if three clearly exceeds the null expectation.
2. [identifiability, severity 4, raised by 8] The listed checks do not separate a companion from rival causes. Candidates include a background or blended source, photocentre shifts, unresolved binary light, a scan-law or attitude systematic stable across both halves, and intrinsic variability. The stated pass criterion requires excluding all of these.
   - Test: For each target, check RUWE, excess noise, neighbour density, deep imaging and photometric variability at the reported period. Fit companion, systematic and background-source models and compare their Bayesian evidence. Apply the pipeline to non-WD control stars. Seek RV or follow-up astrometry at the predicted period.
3. [error_calibration, severity 4, raised by 8] Per-epoch DR4 errors for faint white dwarfs may be underestimated or correlated. That would inflate periodogram power and make noise look like an orbit.
   - Test: Compare residual scatter with formal errors per magnitude bin for non-signal stars, quasars and known single white dwarfs. Inflate errors until reduced chi-squared is about 1, then rerun the search and check whether all three signals survive.
4. [identifiability, severity 4, raised by 5] Periods near or beyond the DR4 baseline (up to 4,000 days) are degenerate with proper-motion and parallax residuals and with period-eccentricity-mass trade-offs. The orbit may be prior-dominated or multimodal, and no period or mass posterior is reported.
   - Test: Run nested sampling with quadratic proper-motion terms plus a Keplerian for each signal. Report the period, eccentricity and mass posteriors and the fraction of the orbit sampled. Reject any signal whose posterior is unbounded at long periods or multimodal across aliases.
5. [prior_art, severity 3, raised by 6] Absence from DPAC's candidate list does not establish novelty. The objects may appear in DR3 non-single-star solutions, white-dwarf binary or RV catalogues, Hipparcos-Gaia proper-motion anomaly lists, or DPAC internal vetting as rejected sources. Standard DPAC orbit searches may already cover them routinely.
   - Test: Cross-match the three source IDs against the DR3 NSS tables, the DR4 NSS and exoplanet tables including rejected or flagged entries, SIMBAD, and published white-dwarf companion surveys. Ask DPAC about the vetting logs. Any prior consistent solution kills the novelty claim.
   - Citations: Gaia Collaboration, Arenou et al. 2023, A&A 674, A34, DOI 10.1051/0004-6361/202243782
6. [statistics, severity 3, raised by 5] Three detections in 496 stars far exceeds the low white-dwarf companion yield predicted by Sanderson 2022. This points to a lenient threshold or an undisclosed sample enrichment, and the card makes no comparison.
   - Test: Compute the expected detectable count for this subsample from the Sanderson 2022 rates and injection-measured sensitivity. Report the Poisson probability of seeing three or more.
   - Citations: Sanderson 2022, expected Gaia white-dwarf planet yield
7. [other, severity 3, raised by 4] The pass criterion of a 'real companion' is not operationalised. No follow-up is cited, and planet versus stellar companion is left undetermined without a mass inference.
   - Test: Define acceptance as a companion mass and period confirmed by independent RV or imaging. Report the mass posterior and drop 'planetary' unless the stellar regime is excluded.
8. [determinism, severity 3, raised by 3] The detections may depend on pipeline settings such as period grid spacing, outlier clipping, weighting, false-alarm estimator and split-half seed.
   - Test: Rerun across a grid of these settings and report whether all three sources and their periods survive every variant.
9. [our_error, severity 3, raised by 2] The data version and 496-star selection are unspecified. DR4 epoch data may be pre-release, so results may change with final processing and cannot be reproduced.
   - Test: Publish the release or version tag, a query or file hashes, and the exact input list. Rerun the analysis on the pinned data and confirm the same three objects and periods are recovered.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Sanderson 2022, expected Gaia white-dwarf planet yield: no identifier

## Cost
- calls 9, tokens in 23623 out 20594, cost $0.1080 of $1.00 cap
