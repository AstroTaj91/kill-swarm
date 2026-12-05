Simulated critique, not expert opinion.

# C08 (panel)

## Forecast
- p_kill: 0.40
- causes: statistics 0.20, identifiability 0.20, our_error 0.17, prior_art 0.15, error_calibration 0.12, routine_unpublished 0.06, determinism 0.06, other 0.04

## Objections, ranked
1. [statistics, severity 4, raised by 8] No recovery result is reported. The evidence is a unit-tested pipeline and injections on synthetic cadence. The claim is a single-target (n=1) recovery of a published period with no frozen pipeline, so the method may have been tuned on Gaia-4b until it returned about 571 d, which makes the result circular. No false-alarm rate is given on the quasars and test stars in the sample, and no trials-corrected FAP is given for the 571 d peak.
   - Test: Freeze the pipeline configuration and thresholds and record a hash. Then run once, blind, on the full pre-release sample, which includes Gaia-4b, withheld injected planets, quasars and test stars. Report: the recovered period with MCMC or bootstrap uncertainty; the trials-corrected FAP over the whole period grid; the recovery rate on injections; the false-alarm count on the quasar and test-star controls; and how many configurations were tried before the freeze. The claim passes only if Gaia-4b is recovered under these conditions and the control false-alarm rate is low.
2. [identifiability, severity 4, raised by 8] Gaia scan-law sampling produces aliases near 1 yr and its harmonics and near the precession period. Combined with scan-angle-correlated systematics, it can create a peak near 571 d. The single-star Keplerian fit is not shown to beat alias, systematic or degenerate (eccentricity and inclination) rival models, and with no independent RV or photometric check the data cannot rule out a non-planetary signal.
   - Test: Compute the spectral window of the real epochs. Inject signals at 571 d, at nearby periods and at alias periods into the real sampling and attitude model, and count how often the true period is selected over aliases. Fit scan-law-only and systematics-only null models to the target and report delta-BIC or Bayes factor against the Keplerian model. The claim passes only if the planet model wins by a pre-stated margin and the 571 d peak exceeds the distribution seen in control stars. Where available, check consistency with independent RV data.
3. [our_error, severity 4, raised by 6] The pass criterion 'within uncertainties of about 571 d' is undefined. It names no reference orbit, no uncertainty value, no sigma convention and no policy on aliases or harmonics. The 571 d value itself has not been checked against the published orbit. A long period over a short baseline gives a wide window, so almost any nearby peak could pass and the test may not be able to fail.
   - Test: Before running, pull the published Gaia-4b period and its uncertainty from the source paper, citing table and version. Confirm the 571 d value, then fix a numeric tolerance (for example a combined 1-sigma band) and an alias rejection rule (P/2, 2P, yearly alias). Report the recovered offset in sigma against that pre-registered criterion.
4. [error_calibration, severity 3, raised by 7] Period uncertainties are probably underestimated. Pre-release per-epoch errors are correlated and depend on scan geometry, and the pipeline may assume white noise. Period-eccentricity-amplitude degeneracies widen the true interval further. A 'within uncertainties' pass could therefore come from mis-sized error bars.
   - Test: Check the reduced chi-square of single-star fits on test stars without companions, and inflate errors if it is well above 1. Inject about 1000 orbits with correlated noise drawn from real residuals into the real epochs and measure empirical coverage of the nominal 1-sigma and 2-sigma period intervals. Accept the pass criterion only if coverage is near nominal.
5. [prior_art, severity 3, raised by 6] This is not new. The Gaia-4b orbit is already published, possibly from overlapping Gaia astrometry, so recovering it is a benchmark and not a detection. Gaia's own non-single-star orbit pipeline already performs Keplerian fits with false-alarm checks, and the card does not say how the Wobble Sieve differs from it.
   - Test: Run a standard Keplerian or Lomb-Scargle periodogram with bootstrap FAP, and the Gaia NSS-style solution, on the same epochs. Tabulate period, uncertainty and FAP against the Wobble Sieve. If there is no improvement, reframe the claim as a validation step, not a new result.
6. [statistics, severity 3, raised by 5] Injection tests on clean synthetic cadence leave out the real correlated noise, outliers, gaps and attitude systematics. Their success may therefore not transfer to the real pre-release data.
   - Test: Repeat the injections using real per-star epoch times and real scan-angle residuals. Run the null pipeline on shuffled-residual versions of the real data and confirm there are no peaks above threshold. Compare recovery rate and bias with the synthetic results.
7. [determinism, severity 2, raised by 7] The result may depend on seeds, optimiser starting points, period grid resolution, clipping thresholds, software version and the reduction version of the pre-release snapshot. None of these are recorded.
   - Test: Rerun with at least 50 seeds, 10 starting points, several grid steps and clipping thresholds, 2 software environments and, if available, 2 data snapshots, using a checksummed input. Report the spread of recovered periods. The claim fails if the spread exceeds the quoted uncertainty or a material fraction of runs miss 571 d.
8. [other, severity 2, raised by 4] The pre-release data are restricted and unversioned, so a reviewer cannot independently reproduce the result.
   - Test: Publish source IDs, data version and checksum, code commit, configuration and seeds. Have an outside group with access reproduce the recovered period within the stated uncertainty.
9. [routine_unpublished, severity 2, raised by 1] Recovering a known companion is routine pipeline acceptance testing in survey teams and is normally not published as a standalone result.
   - Test: Check whether Gaia DR3 and earlier astrometric pipeline papers report known-companion recovery as a validation section, and survey pipeline maintainers on whether such tests are ever published on their own.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 22002 out 20433, cost $0.1097 of $1.00 cap
