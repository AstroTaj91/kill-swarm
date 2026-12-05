Simulated critique, not expert opinion.

# C02 (panel)

## Forecast
- p_kill: 0.55
- causes: statistics 0.26, identifiability 0.25, error_calibration 0.16, our_error 0.10, prior_art 0.07, determinism 0.07, other 0.06, routine_unpublished 0.03

## Objections, ranked
1. [statistics, severity 4, raised by 8] No look-elsewhere or trials-factor correction. 496 stars were each searched over a 20 to 4,000 day period grid, and the number of pipeline variants tried is not reported. Alias, scan-angle and split-half checks are consistency filters and do not set a family-wise false-alarm rate, so three hits could be the expected tail of noise.
   - Test: Run the identical pipeline on the 496 stars twice: once with noise-only simulated astrometry or time-shuffled residuals (same epochs, errors and scan law), and once with injected synthetic Keplerians. Report the global false-alarm rate and the null distribution of hit counts. The claim survives only if 3 hits exceeds the 99th percentile of the null count after counting all trials.
2. [error_calibration, severity 4, raised by 8] Formal DR4 astrometric errors for faint, blue white dwarfs are likely underestimated, and the FAP method and threshold are not stated. Error bars that are too small inflate periodogram significance.
   - Test: Derive an error inflation factor from the residual scatter of non-variable white dwarfs and quasars matched in magnitude and colour. Rescale the errors, redo the periodogram and FAP, and check whether all three signals remain significant.
3. [identifiability, severity 4, raised by 7] The astrometric signal does not identify a companion. A background or blended source, a contaminating neighbour, scan-law or chromatic systematics, or photocentre effects can each fit a Keplerian model equally well. The listed checks test periodicity artefacts, not physical origin.
   - Test: For each star, fit a Keplerian model and fit blend, scan-law-systematic and red-noise alternatives, then compare Bayesian evidence or BIC. Cross-match each star for neighbours within the PSF in DR4 and in deep imaging. The companion explanation stands only if the Keplerian model is decisively preferred.
4. [determinism, severity 3, raised by 8] Detections and best periods may depend on the period grid, starting parameters, priors, clipping, weighting and software or processing version, and none of this sensitivity is reported.
   - Test: Rerun the fits across several period grids, 50 random starts, 3/4/5-sigma clipping, alternative weighting schemes and alternative implementations. Require the same three stars and periods to recur, within uncertainties, in at least 90% of variants.
5. [prior_art, severity 3, raised by 7] Absence from DPAC's candidate list does not establish novelty. The objects may already appear in DR3 non-single-star solutions or white-dwarf binary catalogues, or DPAC may have rejected them for a stated reason during internal validation.
   - Test: Cross-match all three stars against the DR3 NSS tables, the SB9 catalogue, white-dwarf binary and variability catalogues, and the full DR4 candidate catalogue at lower thresholds. Apply DPAC's selection cuts to the three stars and document which cut removes each one.
6. [identifiability, severity 3, raised by 3] Long periods near or beyond the DR4 baseline are degenerate with mis-modelled proper motion and parallax. The single-star null model can therefore leak into apparent long-period orbits.
   - Test: Refit each star with an orbit model and with a single-star model that adds acceleration or nonlinear proper-motion terms, and compare evidence. Separately, count how often null stars yield above-threshold signals at periods longer than the baseline.
7. [identifiability, severity 3, raised by 3] Inclination is unknown and alias modes are possible, so the companion mass and nature (planet, brown dwarf or star) and even the period are poorly constrained. Each star is reported with a single best period and no posterior.
   - Test: Run MCMC on each orbit and report posteriors for period, eccentricity, inclination and mass, plus the chi-square differences between alias modes. Seek RV or imaging follow-up for at least one star.
8. [our_error, severity 3, raised by 3] The signal could be driven by a single epoch or scan-angle group, and the robustness checks may share data or code with the selection step, so they are not independent.
   - Test: Jackknife the data by removing each epoch and each scan-angle group in turn, and require the period and power to stay stable each time. Have an independent group rerun the pipeline on pinned DR4 inputs with recorded checksums.
9. [prior_art, severity 2, raised by 5] Three companions among 496 white dwarfs may conflict with the yield expected from Sanderson 2022, and the claim does not compare its count to the expected yield. An excess would point to pipeline false positives.
   - Test: Compute the expected number of detectable companions for this subset from the Sanderson 2022 yield model at DR4 sensitivity, and report the Poisson probability of observing three or more.
10. [other, severity 2, raised by 3] The pass criterion leaves the rival causes unnamed and has no follow-up plan, so the claim cannot be confirmed or refuted on the present evidence.
   - Test: Pre-register the rival hypotheses together with discriminating observables and thresholds, and define an RV or imaging detection at the predicted amplitude and period for at least one star.
11. [routine_unpublished, severity 2, raised by 1] The DPAC validation teams may already run these periodogram searches routinely and may have rejected these three stars internally.
   - Test: Obtain the DPAC validation logs for the subset and check whether the three stars were flagged and then rejected.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 23870 out 21528, cost $0.1140 of $1.00 cap
