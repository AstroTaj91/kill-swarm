Simulated critique, not expert opinion.

# C08 (samples)

## Forecast
- p_kill: 0.30
- causes: identifiability 0.20, our_error 0.19, statistics 0.17, error_calibration 0.12, prior_art 0.12, other 0.09, determinism 0.08, routine_unpublished 0.03

## Objections, ranked
1. [identifiability, severity 4, raised by 6] A period near 571 d sits close to Gaia's annual and scanning-law aliases. With sparse epoch astrometry, the recovered peak could be a window-function alias, a harmonic or a systematics-driven peak that fits about as well as the true orbit. Matching the published period then would not uniquely identify the planet.
   - Test: Compute the spectral window of the pre-release epoch sampling and list the alias peaks (1/yr offsets, P/2, 2P). Fit the competing periods jointly, with scan-angle and attitude systematics as nuisance terms. Recovery counts only if 571 d is the top peak after prewhitening and is preferred over every alias by a pre-stated delta-BIC or delta-chi-squared.
2. [our_error, severity 4, raised by 5] The pipeline may have been tuned, thresholded or primed with priors using the known Gaia-4b orbit. If so, the recovery is partly circular and not a blind test.
   - Test: Freeze all pipeline parameters and thresholds using synthetic injections and other stars before unblinding. Run the frozen pipeline blind on the Gaia-4b data and report the top peak without any retuning. Also report recovery on held-out injected planets whose periods exclude 571 d.
3. [our_error, severity 4, raised by 3] Data provenance and inclusion are unverified. It is not shown that the pre-release sample actually contains Gaia-4b's epoch astrometry. It is also not shown that the data are independent of the data behind the published orbit, rather than DR3 relabelled. Selection or preprocessing may have used the published orbit.
   - Test: Document the release version, file hashes, source ID and record counts for Gaia-4b. Confirm that the epochs differ from those used in the published orbit and that no published parameters were used in selection. Rerun with shuffled epochs and check that the recovery disappears.
4. [error_calibration, severity 3, raised by 6] The pass criterion ('within uncertainties of about 571 d') is not operationalized. It does not say which uncertainty applies (formal fit error, bootstrap, or the published sigma) or what tolerance counts as a pass. A wide error bar could therefore pass an alias, or a correct recovery could be marked a miss.
   - Test: Before running, pre-register the tolerance, e.g. |P_rec - P_pub| < 1 combined sigma, and the estimator used. Check calibration by injecting Gaia-4b-like signals into the real cadence. The nominal 1-sigma intervals should cover the true period about 68% of the time.
5. [error_calibration, severity 3, raised by 6] Validation uses synthetic Gaia cadence only. Real pre-release astrometry has its own scan law, per-epoch errors, systematics and outliers, so performance and error bars may not transfer.
   - Test: Inject Gaia-4b-like signals into the real epoch astrometry of non-planet stars using the actual per-epoch uncertainties. Compare the spread of recovered periods with the formal or MCMC widths. A mismatch larger than a factor of 2 indicates miscalibration.
6. [statistics, severity 3, raised by 5] Recovering a single known target says nothing about the method's false-alarm rate or completeness. The false-alarm checks are not quantified.
   - Test: Run the full pipeline over the whole pre-release sample (planets, quasars, test stars) and over at least 1000 null stars. Report the false-alarm probability at Gaia-4b's peak power. Also report injection-recovery fractions across period and amplitude grids at a fixed threshold.
7. [prior_art, severity 3, raised by 4] Gaia-4b is already published, so this is a validation, not a discovery. The claim card does not frame it as a benchmark, so presenting it as new capability risks being judged not new.
   - Test: Restate the claim explicitly as a benchmark recovery. Cite the published orbit and report the difference in sigma. Confirm that no new detection is claimed.
8. [our_error, severity 3, raised by 2] The 571 d target value is not sourced. If the published period or its uncertainty differs, the claim fails its own test.
   - Test: Pull the period and sigma from the discovery paper and check that they match the 571 d stated in the card. Revise the pass criterion if they do not.
9. [statistics, severity 3, raised by 2] No actual recovery result on the real pre-release data is reported. The evidence covers only pipeline and synthetic tests, so the claim is a prediction rather than a demonstrated outcome.
   - Test: Run the locked pipeline on Gaia-4b's real epochs. Report the recovered period, its uncertainty and its false-alarm probability.
10. [determinism, severity 2, raised by 7] Recovery may depend on settings such as random seeds, optimizer starts, grid spacing, detrending, clipping, epoch subsets or software version.
   - Test: Rerun across at least 50–100 seeds and starting points, a grid of detrending and clipping settings, 10% random epoch drops, and two software versions. Require at least 90% of runs to land within tolerance.
11. [other, severity 2, raised by 5] Access to the DR4 pre-release data is restricted, so the recovery cannot easily be reproduced independently.
   - Test: Release the code, configuration hash and exact input table identifiers. Have an independent team with authorized access rerun the recovery and confirm the same period.
12. [identifiability, severity 2, raised by 1] The result does not show that the Wobble Sieve adds anything beyond a standard Lomb-Scargle or Keplerian fit.
   - Test: Run a standard Keplerian periodogram and least-squares fit on the same data. Compare its accuracy and robustness with the Wobble Sieve.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 19773 out 16088, cost $0.1002 of $1.00 cap
