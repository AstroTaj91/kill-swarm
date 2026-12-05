Simulated critique, not expert opinion.

# C11 (panel)

## Forecast
- p_kill: 0.45
- causes: statistics 0.35, identifiability 0.27, prior_art 0.09, our_error 0.09, error_calibration 0.08, determinism 0.05, other 0.04, routine_unpublished 0.03

## Objections, ranked
1. [identifiability, severity 5, raised by 8] X-ray detection and luminosity are confounded with age, mass, distance, activity and Gaia brightness. APOGEE spectroscopic-binary detection also depends on magnitude and mass. The AUC gain may therefore come from population proxies rather than from binarity.
   - Test: Fit a baseline with G magnitude, BP-RP, distance, an age/mass proxy, region membership and RUWE. Then add the X-ray features, and separately match binaries and singles on these covariates. The claim fails if delta-AUC loses significance after matching or within strata.
2. [statistics, severity 4, raised by 8] Only 145 labelled binaries have both Gaia and X-ray data, so cross-validated AUC is noisy. The interval on the paired AUC difference may straddle zero, and the power to detect a realistic increment is not reported.
   - Test: Report the positive and negative counts in the subset and per fold. Run 100+ repeats of stratified k-fold with a paired bootstrap or DeLong interval on delta-AUC. Run a power simulation at the observed class balance. Pass only if the lower bound exceeds zero.
3. [identifiability, severity 4, raised by 8] The APOGEE spectroscopic-binary labels are incomplete and biased toward short-period, high-amplitude, well-sampled bright stars. Negatives are not verified singles, and young-star jitter contaminates the positives. Label noise correlated with X-ray detection or epoch coverage may inflate the gain and limit generality to 'close binaries'.
   - Test: Restrict to stars with uniform RV epoch coverage and high-confidence orbits. Run label-noise injection. Evaluate delta-AUC on an independent label set, such as eclipsing or astrometric binaries.
   - Citations: Kounkel 2019 (APOGEE young-star binary catalogue)
4. [statistics, severity 4, raised by 6] With ten X-ray catalogues and many possible match radii, feature sets and non-detection rules, there is a garden-of-forking-paths risk. The reported gain may be a selected maximum.
   - Test: Pre-register one catalogue configuration, or nest all selection inside the CV folds. Repeat the full selection pipeline on 1000 label permutations and require the observed gain to exceed the 95th percentile of the null distribution of max delta-AUC.
5. [statistics, severity 4, raised by 4] The pass criterion is mis-specified. 'AUC interval above zero' is trivially met by any classifier, since chance AUC is 0.5. The criterion also sets no minimum effect size, so it does not test added value.
   - Test: Restate the criterion as the 95% interval of the paired delta-AUC (with minus without X-ray) on identical folds excluding zero, or exceeding a pre-set minimum gain such as 0.02.
6. [error_calibration, severity 3, raised by 4] Non-detections and missing footprint coverage carry information. If they are coded as zeros, pooled across heterogeneous catalogues with different depths, the feature may encode survey selection.
   - Test: Restrict to the uniform-depth footprint or a single homogeneous catalogue. Treat non-detections as censored upper limits or with a missingness indicator, and confirm that delta-AUC is stable.
7. [prior_art, severity 3, raised by 4] A weak Gaia baseline that omits RUWE or astrometric excess noise would inflate the increment. X-ray activity as a binarity or youth indicator may also already be known, and the prior-art search is incomplete.
   - Test: Use a baseline with RUWE, excess noise, G and colour, and report delta-AUC over it. Search ADS for X-ray-based binary studies in young clusters; restate the claim as a replication if such work exists.
8. [our_error, severity 3, raised by 4] Cross-match errors in crowded regions, such as ambiguous counterparts, radius choice and duplicate matches, could create or remove the signal.
   - Test: Report match statistics and repeat with stricter radii and unique matches only, using pinned catalogue versions. The gain must be stable.
9. [statistics, severity 3, raised by 3] No null or permutation run is reported. The X-ray features may add AUC as noise features in a small sample.
   - Test: Shuffle the X-ray columns while preserving marginals and rerun CV 1000 times. Require the observed delta-AUC to exceed the 95th percentile of this null. Also check that label shuffling gives AUC near 0.5.
10. [error_calibration, severity 3, raised by 1] Random CV folds leak shared region properties such as age and extinction, which could inflate the gain.
   - Test: Use grouped CV by star-forming region and check that the delta-AUC interval still excludes zero.
11. [determinism, severity 2, raised by 5] Results may depend on seeds, fold assignment, hyperparameter tuning and classifier family.
   - Test: Run 50+ seeds with nested tuning and 2-3 classifier families. Check that the sign and interval of delta-AUC are stable.
12. [identifiability, severity 2, raised by 1] The 'beyond' wording implies a physical contribution that a predictive classifier gain on one sample cannot establish.
   - Test: Reword the claim as incremental predictive gain, or validate it on an independent region or survey.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Kounkel 2019 (APOGEE young-star binary catalogue): no identifier

## Cost
- calls 10, tokens in 26252 out 22029, cost $0.1107 of $1.00 cap
