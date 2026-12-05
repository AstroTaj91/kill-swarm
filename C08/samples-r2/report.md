Simulated critique, not expert opinion.

# C08 (samples)

## Forecast
- p_kill: 0.30
- causes: statistics 0.20, identifiability 0.20, our_error 0.20, error_calibration 0.12, other 0.10, determinism 0.09, prior_art 0.06, routine_unpublished 0.03

## Objections, ranked
1. [identifiability, severity 4, raised by 7] The 571 d peak may be an alias or artefact of the Gaia scanning-law window function, the yearly window, correlated systematics, attitude errors or binary photocentre motion. Sparse pre-release epochs could fit rival periods about equally well, so recovery alone does not single out the planetary orbit.
   - Test: Compute the spectral window for this source's actual epoch sampling. Compare the likelihood or BIC of the 571 d Keplerian against alias peaks (~365 d, scan-law sidelobes, P/2, 2P) and against a systematics-only nuisance model. Run the same pipeline on matched control stars and quasars. The claim passes only if 571 d is the top peak by a pre-stated margin and the controls show no comparable signal.
2. [our_error, severity 4, raised by 6] Pipeline settings (thresholds, detrending, search range) may have been tuned while looking at Gaia-4b. If so, the recovery is circular and does not validate the method blindly.
   - Test: Freeze all settings on synthetic injections and non-target pre-release stars before unblinding. Run once on the Gaia-4b host and the controls with no further tuning. Report whether recovery and the control false-positive rate hold with the frozen settings.
3. [statistics, severity 3, raised by 7] A single known-target recovery gives no completeness or false-alarm rate. The FAP is not quantified against a null distribution, so a lucky or chance peak cannot be ruled out.
   - Test: Inject at least 1000 Keplerians spanning the Gaia-4b regime into real pre-release epoch cadence and report recovery fraction versus period and S/N. Build the null distribution from at least 10^4 scrambled-epoch realisations and from the quasars and test stars. Require the Gaia-4b peak's FAP to be below a pre-set threshold.
4. [error_calibration, severity 3, raised by 7] The pass criterion ('within uncertainties of about 571 d') is undefined. It does not say whether the uncertainty is formal, bootstrap, MCMC or the published value, nor what multiple of it counts. A loose band would let aliases or wrong periods pass, and a too-tight band could reject a correct recovery.
   - Test: Pre-register the estimator and tolerance, for example |P_rec − P_pub| < 2σ_pub. Report the recovered period interval and count how many alias or trial periods would also pass.
5. [error_calibration, severity 3, raised by 6] Per-epoch formal uncertainties in the pre-release astrometry may be underestimated, with correlated along-scan errors. That would inflate significance and distort the 'within uncertainties' test.
   - Test: Calibrate the error-inflation factor from the residual scatter of at least 100 quasars and non-companion stars. Rescale the errors to bring reduced chi-squared near 1, then recheck both the FAP and the period agreement.
6. [other, severity 3, raised by 6] The pre-release data are restricted, and per-epoch astrometry for this source may not be included. The claim may then be unverifiable by outsiders, or not runnable as described.
   - Test: Confirm from the DR4 pre-release documentation that per-epoch along-scan data exist for this source ID. Release the pipeline commit, configuration and source IDs, and have an independent party with access reproduce the recovery.
7. [our_error, severity 3, raised by 4] Bugs in time-system, unit or reference-epoch handling, a misread published period, or confusing an alias with agreement could make a mismatch look like a match, or hide a real one.
   - Test: Extract the published period and uncertainty independently from the source paper. Run the pipeline on synthetic data with a known injected ~571 d signal at different epochs. Verify the recovered period and phase, and check the time conversion against an independent implementation.
8. [determinism, severity 2, raised by 7] The recovered period may depend on random seeds, starting values, period-grid resolution, priors or software version.
   - Test: Rerun across at least 20–100 seeds and starting points, several grid resolutions, two software versions, and bootstrap epoch subsets. The claim holds only if every run stays within the stated tolerance.
9. [prior_art, severity 2, raised by 3] Recovering an already-published planet is a validation, not a new detection, and should not be framed as a discovery.
   - Test: Restate the claim explicitly as a validation. Run blind with Gaia-4b masked and report any signals that are new versus already published.
10. [identifiability, severity 2, raised by 1] The published orbit may have been derived from epochs that overlap the pre-release sample, which would make the recovery non-independent.
   - Test: Identify which epochs were used in the published orbit and repeat the recovery on the non-overlapping epochs only.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 20036 out 15847, cost $0.0938 of $1.00 cap
