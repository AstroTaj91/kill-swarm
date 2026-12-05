Simulated critique, not expert opinion.

# C11 (samples)

## Forecast
- p_kill: 0.37
- causes: statistics 0.38, identifiability 0.25, error_calibration 0.10, prior_art 0.08, our_error 0.07, determinism 0.05, other 0.05, routine_unpublished 0.02

## Objections, ranked
1. [statistics, severity 4, raised by 8] Only 145 labelled binaries have both Gaia and X-ray data. With so few positives, the cross-validated AUC gain from X-ray features will have a wide interval that may include zero, so the stated pass criterion could fail on power alone. Overfitting is also possible with features from 10 catalogues.
   - Test: Use nested, repeated stratified k-fold CV with feature selection inside the loop. Compute the paired delta-AUC (with X-ray minus without) with a bootstrap or DeLong 95% CI over the 145 stars. Report positives per fold, a power simulation at this sample size, and a permutation null that shuffles the X-ray features. Pass only if the lower CI bound exceeds zero.
2. [identifiability, severity 4, raised by 8] X-ray emission and detection are confounded with youth, mass, rotation, distance, extinction and brightness, which also correlate with spectroscopic-binary detectability and with Gaia astrometric noise. The X-ray features may proxy for these shared drivers rather than for binarity.
   - Test: Add G magnitude, colour, distance, extinction, cluster membership, and age and mass proxies as covariates in both models, or match on them. Check whether the delta-AUC CI still excludes zero within matched bins and within a single star-forming region.
3. [identifiability, severity 3, raised by 7] The APOGEE spectroscopic-binary labels are biased toward short-period, high-amplitude systems and toward stars with many epochs. RV completeness may correlate with X-ray coverage through footprint, brightness and distance. Undetected binaries are labelled as singles, so label noise may vary with the very features being tested.
   - Test: Match on APOGEE visit count, RV baseline and S/N, and restrict to a completeness-matched or volume-limited subsample. Simulate label noise from RV completeness. Validate on independent labels, such as Gaia DR3 orbital solutions or another RV survey, and confirm the gain persists.
4. [statistics, severity 3, raised by 4] Ten X-ray catalogues with different match radii, flux thresholds and feature sets create forking paths. Choosing the best configuration post hoc inflates the apparent gain, and no correction or held-out confirmation is described.
   - Test: Pre-register a single merging and matching rule, or select the configuration only inside training folds. Then evaluate once on held-out data, or apply a max-statistic permutation correction across the configurations.
5. [statistics, severity 3, raised by 3] The pass criterion is malformed. An AUC interval 'above zero' is trivially satisfied, so the criterion must be restated as delta-AUC with its interval excluding zero.
   - Test: Restate the criterion before analysis as delta-AUC = AUC(Gaia+X-ray) minus AUC(Gaia only), with a paired CI, and report whether that CI excludes zero.
6. [error_calibration, severity 3, raised by 3] X-ray non-detections are censored, and the catalogues differ in depth. Encoding non-detections as missing values, zeros or imputed values can inject a sensitivity-driven signal that correlates with distance or cluster.
   - Test: Encode X-ray information as a detection flag plus a per-catalogue limiting flux or upper limit. Report delta-AUC under each encoding, controlling for distance and survey depth.
7. [identifiability, severity 3, raised by 3] The astrometric baseline may be weak, or RUWE may share information with X-ray flux through distance and extinction. Either would overstate the gain 'beyond Gaia'.
   - Test: Use a strong baseline of RUWE, astrometric_excess_noise, parallax_over_error and G magnitude. Fit the nested models and check whether the X-ray gain persists within narrow bins of distance and extinction.
8. [our_error, severity 3, raised by 1] Cross-match false-match rates vary by catalogue and by field crowding, and the matching procedure is not specified. Spurious matches could create artificial gains.
   - Test: Re-run with stricter match radii and per-catalogue Poisson false-match estimates, and confirm the gain is stable across match thresholds.
9. [prior_art, severity 2, raised by 6] Links between X-ray activity and binarity in young stars, and RUWE as a binarity indicator, are already established. The combined-classifier gain may not be new.
   - Test: Search ADS for X-ray and binarity studies in star-forming regions and for Gaia-plus-X-ray binary classifiers. Compare the reported gain against published RUWE-only and X-ray-only baselines on the same labels.
10. [error_calibration, severity 2, raised by 1] Under strong class imbalance, AUC alone may hide poor precision or poor calibration at a usable operating point.
   - Test: Report PR-AUC, calibration curves, and recall at a fixed false-positive rate, each bootstrapped, with and without X-ray features.
11. [determinism, severity 2, raised by 1] The delta-AUC may change sign depending on the CV seed, the classifier family or the threshold used to define a spectroscopic binary.
   - Test: Run at least 50 seeds across several classifier families and label thresholds, and report how stable the sign of delta-AUC is.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 20211 out 15749, cost $0.0968 of $1.00 cap
