Simulated critique, not expert opinion.

# C04 (panel)

## Forecast
- p_kill: 0.55
- causes: identifiability 0.30, statistics 0.20, error_calibration 0.20, determinism 0.08, other 0.08, our_error 0.07, prior_art 0.05, routine_unpublished 0.02

## Objections, ranked
1. [identifiability, severity 5, raised by 7] Stein 2051 B has a known wide companion, the red dwarf Stein 2051 A. The method is a single-star fit, so it does not model the A–B orbital motion or possible photocentre contamination from A. Either could leak into the fit as a spurious long-period residual, and the card does not rule this out.
   - Test: Refit with an explicit model of the A–B system, using A's astrometry and parallax as constraints, plus a free acceleration or curvature term. Compare Bayesian evidence and BIC against the single-star-plus-planet model. The claim fails if the ~2000–2200 d signal loses significance or the companion-orbit model fits equally well.
2. [error_calibration, severity 4, raised by 8] The Gaia formal astrometric uncertainties may be underestimated for this bright, nearby source. Scan-angle-correlated, attitude and chromatic systematics would then inflate Δχ² = 149 and make the ±263 d period error too small.
   - Test: Rescale the per-epoch errors so the single-star reduced χ² equals 1, or apply empirical inflation from quasars and single-star controls of similar magnitude and colour. Recompute Δχ² and the false-alarm probability (FAP). Also check the reference stars for residual 5–6 yr periodicities. The detection must stay at roughly 5σ-equivalent after rescaling.
3. [identifiability, severity 4, raised by 7] The evidence shows a periodic astrometric signal, not a planetary-mass companion. The card gives no companion-mass posterior, so a brown dwarf or low-mass star is not excluded, and 'is a planet' is not supported as written.
   - Test: Fit a full Keplerian with inclination and eccentricity free, using the measured white-dwarf mass and the 5.5 pc distance. Report P(M_c < 13 M_Jup) and add RV or high-contrast imaging limits. The claim fails, or must be reworded as a companion candidate, if the posterior does not clearly exclude masses above the planetary range.
4. [statistics, severity 4, raised by 7] Δχ² = 149 is reported without a false-alarm probability. It is not corrected for the number of trial periods searched or the number of white dwarfs searched (look-elsewhere effect).
   - Test: Build an empirical null distribution of peak Δχ² over the full period grid. Use residual shuffles or injections on this source, and apply the same pipeline to a control sample of white dwarfs and single stars of similar magnitude and parallax. Report the global FAP; the claim fails if 149 is not beyond the 99.9th percentile of the null.
5. [statistics, severity 4, raised by 5] The 'independent recovery' reuses the same DR4 epoch astrometry and similar models, so it is a refit, not a confirmation. The 2011 d and 2219 d periods agree only loosely (about 0.8σ), which shows the period is weakly constrained.
   - Test: Rerun with a separately written pipeline that uses different priors, outlier handling and calibration. Run about 1000 injection-recovery trials of matched amplitude and period on this source's scan law, and report the recovery rate and period scatter compared with the real candidate.
6. [identifiability, severity 4, raised by 2] The period is comparable to the DR4 baseline (~2000 d), so less than about one orbit is sampled. Over such a window, the orbit is degenerate with proper-motion and parallax errors and with slow secular trends.
   - Test: Grid the period from 0.5× to 3× the baseline and compare the Keplerian fit with models using linear or quadratic trends, applying BIC or evidence penalties. The claim fails if a trend model is preferred or the period posterior is unbounded at long periods.
7. [determinism, severity 3, raised by 3] The best-fit period and Δχ² may depend on starting points, priors, the period grid and the outlier cuts. The card reports no sensitivity analysis.
   - Test: Refit from at least 100 random starts with 2–3 alternative priors on eccentricity, inclination and mass, plus alternative grids and outlier cuts. The claim holds only if most runs recover the same solution and stay above threshold.
8. [identifiability, severity 3, raised by 2] Instrumental artefacts could produce a similar Keplerian signal: scan-law aliasing, attitude residuals, or a background or blended source. The card does not exclude any of these.
   - Test: Split the epochs by scan angle and by time block and check that phase and amplitude agree within errors. Check imaging for background contaminants. The claim fails if the signal is not stable across the splits.
9. [determinism, severity 2, raised by 3] The result relies on DR4 data and a DPAC candidate list whose processing version is not pinned, and the inputs and code are not available. The result may not reproduce on the final public release.
   - Test: Release the epoch data, code and configuration, then reproduce the period and Δχ² on the official public DR4 within the stated uncertainties.
10. [prior_art, severity 2, raised by 2] Novelty is weak. The candidate is already a DPAC catalogue entry, and earlier analyses may already show the same acceleration, such as the Hipparcos–Gaia proper-motion anomaly catalogue or DR3 solutions.
   - Test: Query the proper-motion anomaly catalogues, DR3 non-single-star solutions and the literature for Stein 2051 B. Reframe the claim as follow-up of a known candidate if the signal is already reported.
11. [other, severity 2, raised by 1] Listing the DPAC catalogue entry as supporting evidence is circular, because inclusion in a candidate list is a selection outcome, not a validation.
   - Test: Re-evaluate the claim using only the independent fit with a calibrated FAP. The claim should stand without the catalogue listing.
12. [other, severity 2, raised by 1] The pass criterion is vague and sets no numeric thresholds for false-alarm probability or companion mass.
   - Test: Pre-register thresholds, for example FAP < 1e-3 and P(M < 13 M_Jup) > 0.9, plus a named confirmation method, and evaluate the claim against them.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 23040 out 24428, cost $0.1373 of $1.00 cap
