Simulated critique, not expert opinion.

# C02 (single)

## Forecast
- p_kill: 0.68
- causes: statistics 0.30, identifiability 0.22, error_calibration 0.20, our_error 0.10, prior_art 0.05, determinism 0.05, other 0.05, routine_unpublished 0.03

## Objections, ranked
1. [statistics, severity 5, raised by 1] Look-elsewhere effect. Many trial periods were searched across 496 stars over 20–4000 days. Three detections may be consistent with the expected number of false alarms. White dwarfs are faint, so their per-epoch astrometric errors are large and the false-alarm rate is high.
   - Test: Inject the real epoch timestamps and scan angles with pure noise for all 496 stars, about 1000 realisations each. Run the full pipeline, including the alias, scan-angle and split-half checks. Count how many surviving detections are expected. If 3 or more occur in at least 5% of realisations, the claim fails.
2. [error_calibration, severity 4, raised by 1] Per-epoch along-scan uncertainties for faint, blue white dwarfs may be underestimated. Excess scatter or correlated residuals would then mimic orbital signals.
   - Test: Compare the single-star fit's reduced chi-square and RUWE for the 3 targets with magnitude- and colour-matched non-flagged white dwarfs. If the flagged stars sit within the tail of the error distribution after inflating the errors, the signals are not significant.
3. [identifiability, severity 4, raised by 1] Signals near 4000 days exceed or approach the DR4 baseline, so they cannot be told apart from linear or perspective acceleration. They could also come from a wide stellar companion, such as an unresolved M dwarf or a double white dwarf. The claim is phrased as 'planetary or stellar companion', which hides the fact that the nature of the companion is not identified.
   - Test: Refit with acceleration-only models and compare BIC. Check for photometric excess in the infrared (2MASS/WISE) and for radial-velocity variability. If an acceleration model fits equally well or the period exceeds the baseline, downgrade the claim.
4. [our_error, severity 3, raised by 1] A blended or close neighbour, or source-confusion, can induce scan-angle–dependent shifts that partially survive split-half tests. Periods near Gaia's scanning-law harmonics (around 63 days, and 1 year) are known artefact sites.
   - Test: Check the 3 periods against the precession period, 1 yr, and its harmonics. Inspect DR4 IPD and multi-peak flags and search for neighbours within 2 arcsec. Any match is an artefact.
5. [determinism, severity 2, raised by 1] The 496-star subset selection and the pipeline thresholds may be tuned. The results may shift with periodogram grid resolution or optimiser starting points.
   - Test: Rerun with a different period grid, different initial guesses, and an alternative fitting code. Do all three remain detected at the same periods?
6. [prior_art, severity 2, raised by 1] Being absent from the DPAC candidate list may mean the targets were rejected by DPAC's validation rather than missed. Separately, white-dwarf astrometric candidates may already appear in community follow-up papers.
   - Test: Check the DPAC rejected and filtered lists and the literature (ADS) for these source IDs.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 1062 out 1225, cost $0.0287 of $1.00 cap
