Simulated critique, not expert opinion.

# C02 (samples)

## Forecast
- p_kill: 0.52
- causes: identifiability 0.26, statistics 0.25, error_calibration 0.17, our_error 0.10, other 0.08, prior_art 0.06, determinism 0.05, routine_unpublished 0.03

## Objections, ranked
1. [statistics, severity 4, raised by 8] Three hits in 496 stars, each searched over 20–4,000 days, is a large multiple-testing problem. The card does not state a false-alarm threshold, the number of trial periods, or a look-elsewhere correction, so three may be no more than noise and residual systematics would produce.
   - Test: Inject synthetic Keplerian signals with DR4 sampling and the noise model into the same 496 stars, and run the identical pipeline on scrambled or time-shuffled noise-only realisations. Count how often three or more stars pass all the cuts. The claim survives only if the empirical, trials-corrected false-alarm rate is well below 3/496.
2. [identifiability, severity 4, raised by 8] A single-star astrometric fit cannot separate a companion from rival causes: a blended or background source, an unresolved neighbour, parallax or proper-motion mis-modelling, red noise, or systematics correlated with the scan law or attitude. The alias, scan-angle and split-half checks exclude only some of these, yet the pass criterion requires excluding all of them.
   - Test: Refit each signal with rival models: a linear drift, a background-source photocentre, a red-noise/GP term, and a systematic term from quasar or control fields. Compare them with BIC or Bayesian evidence, and check neighbours, RUWE and duplicated-source flags. Follow up with RV or imaging and require consistency at the predicted phases.
3. [error_calibration, severity 4, raised by 8] Gaia formal astrometric errors for faint white dwarfs may be underestimated or correlated. If so, the significance of the signals is inflated, and passing the split-half test does not validate the error model.
   - Test: Derive an empirical error inflation from the residual scatter of control single white dwarfs or quasars at matched magnitude and colour. Rescale the errors and recompute significance. The claim fails if any of the three signals drops below threshold.
4. [identifiability, severity 4, raised by 3] Periods up to 4,000 days exceed the roughly 2,000-day DR4 baseline. Long-period signals are degenerate with proper motion, parallax and secular trends, so their periods and significance are poorly constrained.
   - Test: Measure period recovery as a function of period by injection over 20–4,000 days. Refit each candidate with astrometric terms free and report the period posterior or profile width. A candidate fails if its period lies outside the recoverable range or is unconstrained.
5. [prior_art, severity 3, raised by 8] Being absent from DPAC's candidate list does not establish novelty or reality. DPAC may have rejected these objects on quality grounds, or they may already be known binaries in DR3 non-single-star results, the literature, or internal DPAC work.
   - Test: Cross-match the three source IDs against the DR4 candidate and rejection tables, DR3 NSS catalogues, white-dwarf binary catalogues and SIMBAD. Report quality flags (RUWE, excess noise, visibility periods) and any prior detection.
6. [other, severity 3, raised by 5] The pass criterion and companion nature are not operationalised. No mass constraint is given to separate a planetary from a stellar companion, and no expected yield from Sanderson 2022 is given for this sample.
   - Test: Pre-state confirmation and refutation criteria and report companion mass posteriors. Compute the expected detectable count for 496 stars from the Sanderson 2022 yield and compare it with three.
7. [other, severity 3, raised by 4] The claim is not reproducible as stated. DR4 epoch data may not be public, and the card gives no source IDs, subset cuts, period grid, threshold or orbital elements.
   - Test: Publish the IDs, subset definition, code, threshold and fitted elements, and state the data version and access route. An independent group should recover the same three signals.
8. [determinism, severity 2, raised by 7] The result may depend on quality cuts, subset choice, period grid, eccentricity priors, code version or starting values.
   - Test: Rerun the analysis under alternative cuts, grids, priors, seeds and two independent codes. The claim is fragile if the set of three detections or their periods changes.
9. [our_error, severity 2, raised by 3] Pipeline errors could create spurious periods that pass checks built into the same processing chain, for example wrong epoch times, reference-frame mistakes, mis-indexed sources or normalisation bugs.
   - Test: Independently re-derive the fits from raw epoch data with a separate codebase and verify timestamps and identifiers against Gaia documentation. Any mismatch in the three signals indicates an error.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 10, tokens in 25002 out 21262, cost $0.1036 of $1.00 cap
