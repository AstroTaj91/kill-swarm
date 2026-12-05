Simulated critique, not expert opinion.

# C08 (panel)

## Forecast
- p_kill: 0.33
- causes: statistics 0.20, identifiability 0.20, error_calibration 0.14, our_error 0.13, prior_art 0.12, determinism 0.08, routine_unpublished 0.07, other 0.06

## Objections, ranked
1. [statistics, severity 4, raised by 7] There is no false-alarm rate on the null population. Many trial periods searched across many stars can produce spurious peaks, and the false-alarm check is never quantified on the quasars and test stars in the sample.
   - Test: Run the fixed pipeline on all quasars and test stars in the pre-release sample with a pre-set grid and threshold. Report the number of detections above threshold and a shuffled-epoch null FAP. Check that Gaia-4b's peak exceeds the null maximum after correcting for the number of trial periods and stars.
2. [identifiability, severity 4, raised by 6] Aliasing and model degeneracy: Gaia's scan law produces strong yearly and ~63 d window aliases, and harmonics. A peak near 571 d could be an alias, a harmonic, a scan-angle systematic, or a binary orbit rather than the planet, and a single recovery cannot separate these rivals.
   - Test: Compute the spectral window of the actual epoch sampling. Inject a Gaia-4b-like signal at the true period and at its top aliases into the real epochs. Fit the planet, a binary, a scan-angle systematic model and each alias period, and compare BIC or Bayes factors. Show the 571 d planet wins by a stated margin.
   - Citations: Scargle 1982, ApJ 263, 835
3. [error_calibration, severity 4, raised by 6] Error calibration: Gaia formal and pre-release astrometric errors are often underestimated, and synthetic-cadence injections omit real scan-angle systematics and correlated noise. A pass within these errors may be spurious, and the claimed FAP may be miscalibrated.
   - Test: Inject several hundred signals into real field-star epochs using the actual error columns. Check the coverage of the 68% and 95% period intervals. Rerun the fit with a systematic error floor and confirm the agreement survives. Compare the empirical FAP against the nominal FAP.
4. [identifiability, severity 4, raised by 5] Circularity: the card does not say the pipeline settings (period grid, detrending, thresholds, acceptance window) were frozen before Gaia-4b was inspected. If they were tuned on Gaia-4b or on the same pre-release sample, recovering it is not an independent validation.
   - Test: Freeze all settings in a dated, versioned config built from injections and known-null sources only. Run once, blinded to the target, on a held-out set of planets and null stars. Report the recovery rate and false-alarm rate, and show the Gaia-4b recovery holds across a grid of thresholds.
5. [statistics, severity 4, raised by 5] The pass criterion is undefined and too loose. The card gives no reference period, uncertainty or source. A wide posterior from sparse epochs could let wrong aliases pass, so the test may be unable to fail.
   - Test: Pre-register the published period, its uncertainty and a citation, plus a tolerance (for example 1-sigma or under 2%). Report the recovered period with bootstrap or MCMC intervals. Show the criterion would reject the neighbouring alias periods.
6. [other, severity 4, raised by 1] No actual recovery result is reported. The evidence lists only pipeline construction and injection tests; no recovered period, peak power or FAP for Gaia-4b is given.
   - Test: Run the frozen pipeline on Gaia-4b's pre-release epochs. Report the period with its uncertainty, the peak power and the FAP, then apply the pre-stated pass criterion.
7. [prior_art, severity 3, raised by 5] The result is not novel. Recovering a published planet with a standard single-star Keplerian fit plus periodogram is a routine validation step that resembles the Gaia NSS pipelines, so it does not show a new capability.
   - Test: Run a baseline (Lomb-Scargle plus Keplerian fit, or the Gaia NSS-style fit) on the same epochs. Claim novelty only if the Sieve recovers planets the baseline misses at the same FAP.
8. [determinism, severity 3, raised by 5] Stability: the recovered period may change with random seeds, grid spacing, starting values, optimiser or software version.
   - Test: Rerun with 20 or more seeds, 3 grid spacings, several starting periods and two software versions. Confirm every run stays within tolerance of 571 d.
9. [determinism, severity 3, raised by 4] Reproducibility: the pre-release data are not a pinned, public version, and the code and configuration are not shared, so outside teams cannot verify the result. Pre-release processing quirks could also differ from the final DR4.
   - Test: Record the data product ID, checksums and processing flags, and release the code, configuration and seeds. Rerun in a clean environment and compare against the final DR4 when it becomes available.
10. [prior_art, severity 3, raised by 1] The pre-release epochs may overlap the data used to derive the published Gaia-4b orbit, which would make agreement partly circular.
   - Test: Identify which epochs the published orbit used. Report the overlap with the pre-release sample and rerun the recovery excluding the overlapping epochs.
11. [our_error, severity 2, raised by 2] The injection code and its fidelity are unverified, and only the period is compared. Eccentricity, inclination and amplitude may disagree with the published orbit.
   - Test: Have an independent rerun of the injection code on shared synthetic data. Compare the full recovered orbital elements with the published solution, parameter by parameter.
12. [routine_unpublished, severity 2, raised by 1] Recovering a known planet is routine, unpublished validation practice for astrometry teams.
   - Test: Check the Gaia DR3 and DR4 validation documentation for known-companion recovery. State explicitly what the Sieve adds beyond that practice.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Scargle 1982, ApJ 263, 835: no identifier

## Cost
- calls 10, tokens in 23757 out 20180, cost $0.1057 of $1.00 cap
