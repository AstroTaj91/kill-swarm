Simulated critique, not expert opinion.

# C11 (panel)

## Forecast
- p_kill: 0.50
- causes: statistics 0.36, identifiability 0.24, prior_art 0.10, our_error 0.08, error_calibration 0.07, other 0.06, determinism 0.05, routine_unpublished 0.04

## Objections, ranked
1. [statistics, severity 4, raised by 8] Only 145 labelled binaries have both Gaia and X-ray data. With so few positives, the paired delta-AUC interval will be wide and may include zero, so the claim may fail its own pass criterion. Neither the delta-AUC interval nor the class counts are reported, and there is no permutation null.
   - Test: Report positive and negative counts in the 145-object subset. Compute delta-AUC (with X-ray minus Gaia-only) on identical folds using repeated stratified CV (100+ repeats) plus a paired bootstrap or DeLong interval, and run a label-permutation null. The claim passes only if the 95% lower bound exceeds zero and the observed gain lies outside the permutation distribution.
2. [identifiability, severity 4, raised by 8] X-ray luminosity and detectability track mass, age, rotation, distance, region membership and survey depth. These also correlate with brightness and with APOGEE RV-detection completeness. The X-ray gain may therefore proxy stellar properties or selection rather than binarity.
   - Test: Add G magnitude, colour, distance, mass and age proxies, rotation, region, X-ray exposure depth and APOGEE epoch count as baseline covariates. Then re-test the X-ray increment in a nested comparison and within matched or stratified bins, including distance shells. If the gain vanishes, the claim fails.
3. [statistics, severity 4, raised by 6] There are many analytic paths: 10 X-ray catalogues, match radii, feature definitions and classifiers. Choosing the best-performing configuration after seeing results inflates the apparent gain.
   - Test: Pre-register a single X-ray feature definition, or nest catalogue and feature selection inside the training folds. Report every configuration tried and the gain of the pre-specified one, or a multiverse fraction compared against a permuted-feature null.
4. [prior_art, severity 3, raised by 6] The Gaia-only baseline may be weak. Gaia RUWE is already an established binarity indicator, and the baseline is not shown to include RUWE, astrometric excess noise and CMD position with an equal tuning budget. Without that, the 'beyond Gaia' gain is overstated.
   - Test: Build the baseline from RUWE, astrometric_excess_noise and its significance, G and colour, with the same nested CV and tuning budget as the X-ray model. Show that the X-ray increment remains significant.
5. [identifiability, severity 3, raised by 5] The spectroscopic-binary labels come from APOGEE RV variability and depend on epoch coverage, brightness, rotation and period regime. The classifier may learn the APOGEE selection function rather than binarity, and Gaia RUWE probes a different period regime.
   - Test: Stratify by APOGEE visit count and RV baseline, and by period or RUWE regime. Also evaluate on an independent label set (Gaia astrometric orbits, eclipsing or resolved binaries) and check that the X-ray gain replicates.
   - Citations: Kounkel 2019 (APOGEE young-star binary catalogue)
6. [our_error, severity 3, raised by 5] The handling of X-ray non-detections and the cross-match is unspecified. Upper limits encoded as zeros or missing values carry survey-depth and sky-position information. Chance coincidences and duplicate counterparts across the 10 catalogues can also leak across folds.
   - Test: Re-run with censored upper limits, missingness indicators and a complete-case analysis. Vary the match radius and the tie-breaking rule, run a shifted-position control cross-match, and use CV grouped by source_id. The gain must be stable across these choices and absent in the control.
7. [error_calibration, severity 3, raised by 4] Stars within a region share distance, extinction and X-ray depth. Random CV folds leak region-level information and inflate AUC, and no out-of-region or out-of-survey generalisation is shown.
   - Test: Use leave-one-region-out grouped CV and test on a held-out region or survey. Require the delta-AUC interval to exclude zero.
8. [prior_art, severity 3, raised by 4] Using X-ray activity as a binarity indicator in young stars may already be published, or may be routine feature engineering. The card cites no X-ray binarity work.
   - Test: Search ADS/arXiv for X-ray plus spectroscopic binary/RUWE studies in young clusters. If any combine X-ray and Gaia for binary discrimination, quantify what the present work adds beyond them.
9. [statistics, severity 3, raised by 2] The pass criterion as written is ill-posed. 'AUC interval above zero' is trivially satisfied, because chance is 0.5. The criterion must instead be stated as the paired delta-AUC against the Gaia-only baseline.
   - Test: Restate the endpoint as the 95% lower bound on delta-AUC from identical folds, re-evaluate the claim against it, and report whether the verdict changes.
10. [determinism, severity 2, raised by 5] The gain may be unstable across random seeds, fold splits, hyperparameters and classifier families on a sample this small.
   - Test: Repeat the pipeline over 50+ seeds and fold partitions with two model classes and fixed hyperparameters. The claim holds only if the sign and interval of the gain are stable.
11. [error_calibration, severity 2, raised by 2] Label noise (missed binaries, unconfirmed singles) is uncalibrated, and there is no injection-recovery test.
   - Test: Simulate binary populations with the APOGEE RV sampling and inject realistic missed-binary rates. Check that the X-ray gain and the interval coverage hold.
12. [other, severity 2, raised by 2] A detection-method claim based on AUC alone provides no operating-point performance and no prospective validation.
   - Test: Report precision and recall at 5% and 10% FPR with and without X-ray features. Apply the model to unlabelled stars and confirm new candidates with RV or imaging follow-up.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Kounkel 2019 (APOGEE young-star binary catalogue): no identifier

## Cost
- calls 9, tokens in 24062 out 20799, cost $0.1175 of $1.00 cap
