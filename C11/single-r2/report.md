Simulated critique, not expert opinion.

# C11 (single)

## Forecast
- p_kill: 0.50
- causes: statistics 0.30, identifiability 0.25, our_error 0.15, prior_art 0.10, error_calibration 0.05, routine_unpublished 0.05, determinism 0.05, other 0.05

## Objections, ranked
1. [statistics, severity 4, raised by 1] Only 145 labelled binaries have both Gaia and X-ray data. AUC gains from added features are small and have wide confidence intervals at this sample size. With 10 catalogues and many possible feature encodings, the analysis has many forks, so the 95% interval excluding zero could be chance.
   - Test: Run repeated stratified CV with a paired DeLong test or a bootstrap over stars on the AUC difference, with the feature set fixed in advance. Kill if the 95% CI of delta-AUC includes zero, or if the result fails under a permutation of the X-ray features.
2. [identifiability, severity 4, raised by 1] X-ray detection or catalogue presence depends on distance, region, survey depth and footprint. These also correlate with whether APOGEE could detect a spectroscopic binary (S/N, number of visits). The X-ray signal may therefore be a selection or region proxy rather than a binarity signal.
   - Test: Add region, distance, APOGEE number of visits and S/N as baseline covariates. Use leave-one-region-out CV and restrict to stars inside a common X-ray footprint. Kill if delta-AUC vanishes.
3. [identifiability, severity 3, raised by 1] X-ray luminosity in young stars tracks age, mass and rotation. Close binaries are also tidally synchronised fast rotators. Any gain may come from rotation or activity, or from summed flux from two stars, rather than adding information beyond what photometry (CMD overluminosity) already gives.
   - Test: Include the Gaia CMD offset from the isochrone, vsini and the photometric period in the baseline model. Check whether X-ray still adds AUC.
4. [our_error, severity 3, raised by 1] The handling of missing X-ray data is unclear. The missingness indicator itself may leak survey-targeting information. Labels from Kounkel 2019 may also have been selected partly with X-ray membership catalogues.
   - Test: Audit the feature pipeline. Compare models on the subset with X-ray data only, with no missingness indicator. Confirm that membership and target selection did not use the X-ray catalogues.
5. [prior_art, severity 2, raised by 1] Coronal activity and X-ray overluminosity as binary indicators in young stars are known in the literature, so novelty may be limited.
   - Test: Do a literature search for X-ray luminosity excess or binarity in T Tauri stars, combined with RUWE in ML classifiers.
6. [determinism, severity 2, raised by 1] The AUC difference may be sensitive to CV seed, classifier hyperparameters and cross-match radius.
   - Test: Rerun over 20 or more seeds and three cross-match radii. Report the distribution of delta-AUC.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 1066 out 1121, cost $0.0267 of $1.00 cap
