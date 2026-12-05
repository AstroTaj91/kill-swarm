Simulated critique, not expert opinion.

# C11 (samples)

## Forecast
- p_kill: 0.42
- causes: statistics 0.36, identifiability 0.25, our_error 0.12, prior_art 0.08, error_calibration 0.07, other 0.06, determinism 0.04, routine_unpublished 0.02

## Objections, ranked
1. [statistics, severity 4, raised by 8] Only 145 labelled binaries have both Gaia and X-ray data. A cross-validated AUC gain estimated on so few positives will have a wide interval, and the 95% interval on the paired difference may include zero.
   - Test: Run repeated stratified k-fold CV with many seeds and nested tuning on the 145-star subset, and bootstrap the paired delta-AUC (with X-ray minus without). Report the positives per fold and the interval. The claim passes only if the lower 95% bound exceeds zero.
2. [identifiability, severity 4, raised by 8] X-ray luminosity and detection track age, mass, rotation, activity and distance. These also drive APOGEE spectroscopic-binary detection and tidal spin-up. The X-ray features may therefore proxy for these confounders rather than adding independent close-binary information.
   - Test: Add age, mass, rotation, colour, absolute magnitude, distance and cluster as baseline covariates. Then test the X-ray increment within narrow age and mass bins and in matched binary/single samples, plus a placebo activity proxy. If the gain vanishes, the claim fails.
3. [other, severity 4, raised by 3] The stated pass criterion is ill-posed. Chance AUC is 0.5, so 'AUC with a 95% interval above zero' is essentially always met. The criterion must be the paired AUC increment over the Gaia-only baseline. As written, the claim needs correction.
   - Test: Re-run with the corrected criterion on the paired delta-AUC. Use a feature-shuffle permutation null (1,000 shuffles of the X-ray columns) and check that the observed delta-AUC exceeds the null's 95th percentile.
4. [our_error, severity 4, raised by 2] The baseline and X-ray models may be evaluated on different populations (full sample vs the 145-star subset), and non-detections may be handled inconsistently. Treating upper limits from heterogeneous catalogues as zero or missing could create a spurious gain driven by sample change or catalogue sensitivity patterns.
   - Test: Evaluate both models on the identical subset, and on the full sample with non-detections coded explicitly. Add catalogue-of-origin indicators and run each catalogue separately to see whether one catalogue's depth drives the gain.
5. [identifiability, severity 3, raised by 8] Spectroscopic binary labels are incomplete and selection-biased by RV cadence, epochs, precision, period and brightness. Undetected binaries are labelled single, and this label noise may correlate with X-ray detectability. The classifier may then learn the survey selection function instead of binarity.
   - Test: Restrict to stars with uniform RV epoch coverage or known completeness, vary the RV-scatter threshold, and inject synthetic binaries through the real selection function. Check whether the X-ray gain persists across period bins and epoch-count strata.
6. [statistics, severity 3, raised by 4] With 10 X-ray catalogues, plus choices of match radius, flux thresholds and feature sets, there are many analyst degrees of freedom. Picking the best configuration inflates the apparent gain unless multiplicity is controlled.
   - Test: Use nested CV with catalogue and feature selection inside the training folds, or pre-register one configuration. Alternatively, apply a Bonferroni or Benjamini-Hochberg correction across catalogues. Report the held-out gain.
7. [our_error, severity 3, raised by 4] Cross-matching 10 X-ray catalogues to Gaia in crowded star-forming regions produces spurious, ambiguous or duplicate counterparts. These could inject false signal into the X-ray features.
   - Test: Repeat the analysis with stricter radii, probabilistic matching and dropped ambiguous matches. Run a random-offset control match; the delta-AUC should vanish for shifted positions.
8. [prior_art, severity 2, raised by 8] The baseline may omit RUWE and astrometric excess noise. X-ray/activity binarity indicators in young clusters may also already appear in the literature, which limits novelty and overstates the marginal value.
   - Test: Include RUWE, astrometric excess noise and related Gaia quality fields in the baseline and report the X-ray increment. Search ADS and arXiv for combined X-ray and RUWE binarity studies of young clusters.
9. [determinism, severity 2, raised by 4] The AUC gain may depend on random seeds, fold assignment, hyperparameters, model family and class-imbalance handling, given the small positive count.
   - Test: Rerun the pipeline over 20 to 100 seeds and 3 model families. Report the distribution of delta-AUC; the claim fails if the sign flips.
10. [error_calibration, severity 2, raised by 1] Heavy class imbalance (288 of 5,007 stars are binaries) is not addressed. AUC alone may misrepresent the gain without PR-AUC or calibration checks.
   - Test: Report PR-AUC, Brier score and reliability curves with and without X-ray features across class-weighting choices.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 21063 out 17710, cost $0.1003 of $1.00 cap
