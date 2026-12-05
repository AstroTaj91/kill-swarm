Simulated critique, not expert opinion.

# C11 (single)

## Forecast
- p_kill: 0.50
- causes: statistics 0.30, identifiability 0.25, our_error 0.15, prior_art 0.10, error_calibration 0.05, routine_unpublished 0.05, determinism 0.05, other 0.05

## Objections, ranked
1. [statistics, severity 4, raised by 1] Only 145 labelled binaries have both Gaia and X-ray data. With roughly 10 X-ray features added, the cross-validated AUC gain will be small and noisy. A paired bootstrap interval may straddle zero, or appear positive only after choosing among classifiers, feature sets or catalogue subsets.
   - Test: Run repeated stratified CV (e.g. 10x10) with a pre-registered single model. Compute the paired DeLong or bootstrap 95% CI on delta-AUC. Count every model and feature-set variant tried and correct for them.
2. [identifiability, severity 4, raised by 1] X-ray detection and flux correlate with distance, region, age, extinction and brightness. They also trace selection by which catalogue covers which cluster, and APOGEE spectroscopic binary detectability varies by field and epoch count. X-ray features may therefore act as a proxy for region or survey footprint, not for binarity. Missingness of X-ray data alone could carry the signal.
   - Test: Add region, distance, APOGEE visit count and an X-ray coverage indicator as baseline features. Use leave-one-region-out CV. Check whether delta-AUC persists among stars inside the X-ray footprints only.
3. [our_error, severity 3, raised by 1] Cross-matching 10 heterogeneous X-ray catalogues with different PSFs can wrongly assign blended X-ray sources to stars. Visual or wide companions then produce X-ray flux that correlates with high RUWE and confusion. Duplicated stars across catalogues could also leak between CV folds.
   - Test: Restrict to unambiguous matches within catalogue-specific error radii. Deduplicate by Gaia source_id and group CV by source. Recompute delta-AUC.
4. [identifiability, severity 3, raised by 1] Negatives are not confirmed single stars. Many APOGEE non-detections are undetected binaries, with the detectability fraction depending on visit count. This label noise biases the AUC and may interact with the features.
   - Test: Restrict negatives to stars with at least 3 APOGEE visits and low RV scatter. Recompute delta-AUC.
5. [prior_art, severity 2, raised by 1] Unresolved binaries have two coronae, so the summed X-ray luminosity is higher at fixed magnitude. This is an expected effect, and X-ray overluminosity in binaries is long known. In addition, Gaia RUWE and photometric excess already capture much of the unresolved-companion signal, so the claim may be incremental.
   - Test: Run a literature search for X-ray luminosity enhancement in pre-main-sequence binaries and for ML binary classifiers using X-ray features. Compare delta-AUC against the gain from adding a photometric-excess feature.
6. [determinism, severity 2, raised by 1] With so few positives, the AUC gain may depend on the random CV split and classifier seed.
   - Test: Report the distribution of delta-AUC over 50 random seeds and splits. Pass only if at least 95% of runs are positive.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 1066 out 1230, cost $0.0289 of $1.00 cap
