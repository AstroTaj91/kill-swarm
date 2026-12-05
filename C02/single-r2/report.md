Simulated critique, not expert opinion.

# C02 (single)

## Forecast
- p_kill: 0.68
- causes: statistics 0.30, identifiability 0.25, error_calibration 0.20, our_error 0.10, prior_art 0.05, determinism 0.05, other 0.03, routine_unpublished 0.02

## Objections, ranked
1. [statistics, severity 5, raised by 1] Look-elsewhere effect: 496 stars were each searched across a 20-4000 d period grid. Three detections could be the expected number of false positives if the false-alarm probability was computed per star rather than across the whole sample. White dwarfs are faint (G~17-20), so their per-epoch astrometric errors are large and the noise tails are heavy.
   - Test: Inject null (no-signal) realizations by bootstrapping residuals or permuting epochs for all 496 stars, and count how many pass the full pipeline including the alias, scan-angle and split-half checks. If the expected count is 1 or more, the claim fails.
2. [error_calibration, severity 4, raised by 1] Gaia per-epoch along-scan uncertainties at faint magnitudes are known to be underestimated, which inflates periodogram significance. An error-inflation factor or excess-noise term may not have been applied.
   - Test: Compare the reduced chi-square and RUWE of the single-star fits for all 496 white dwarfs against a matched sample of non-WD stars at the same magnitude and colour. Re-run the Keplerian search with errors rescaled so that the median reduced chi-square is 1, and check whether the signals keep their significance.
3. [identifiability, severity 4, raised by 1] An astrometric wobble does not by itself identify a planet. It could come from an unresolved stellar or WD companion (a photocentre shift diluted by flux ratio), a background blend, or a chromatic/colour-dependent PSF effect for very blue sources. The measurable criterion allows stellar companions, but the claim needs that orbit to be the cause.
   - Test: Check for a radial-velocity or spectroscopic composite signature, for near-IR excess (2MASS/WISE/UKIDSS), and for nearby sources within 2 arcsec in Gaia and in high-resolution imaging. Also check that the inferred mass is consistent with non-detection of companion flux.
4. [our_error, severity 3, raised by 1] Absence from the DPAC candidate list may mean DPAC vetting rejected these sources, for example through quality flags or a duplicity indication, rather than that they are new signals.
   - Test: Cross-match the three sources against DPAC NSS rejection flags, duplicated_source, ipd_frac_multi_peak and ipd_gof_harmonic_amplitude, and confirm they are all nominal.
5. [statistics, severity 3, raised by 1] Periods near the Gaia scanning-law periodicities (~62.97 d precession, 1 yr, and their harmonics) or near the long-baseline limit (~4000 d is longer than the DR4 baseline of ~5.5 yr / ~2000 d) are poorly constrained. Signals longer than the baseline are degenerate with proper motion and acceleration.
   - Test: Report the posterior period distributions. Confirm that each period is below the baseline and away from the scanning-law aliases, and that the orbit beats a 9- or 12-parameter acceleration model by delta BIC > 10.
6. [determinism, severity 2, raised by 1] The results may depend on periodogram grid resolution, optimizer start points, or the choice of Gaia data release.
   - Test: Re-run the fits with a different grid density and with MCMC from multiple seeds, and check that the best period and significance are stable.
7. [prior_art, severity 2, raised by 1] Gaia WD-companion candidates from DR3 acceleration solutions and other literature may already include these sources.
   - Test: Cross-match against DR3 NSS solutions and published WD-companion astrometric candidate lists.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 1062 out 1419, cost $0.0326 of $1.00 cap
