Simulated critique, not expert opinion.

# C02 (samples)

## Forecast
- p_kill: 0.60
- causes: identifiability 0.30, statistics 0.24, error_calibration 0.15, our_error 0.09, other 0.08, prior_art 0.06, determinism 0.05, routine_unpublished 0.03

## Objections, ranked
1. [identifiability, severity 4, raised by 8] The checks do not rule out non-companion causes. Alias, scan-angle and split-half tests can all be passed by unmodelled Gaia systematics (scan-law or attitude residuals, chromatic effects), by photocentre shifts from background or blended sources, or by correlated noise. No independent discriminator such as RV, imaging or photometry is given. The pass criterion is not operationalised, so the claim cannot meet its own test as written.
   - Test: Inject synthetic companions and systematic-like patterns (scan-law-correlated residuals, background-source offsets) into the 496 stars and run the identical pipeline. Fit the Keplerian, systematics-only, drift and blend models to each signal and compare them by Bayes factor or BIC. Check RUWE, image parameters and neighbour density. Get RV or high-resolution imaging follow-up for at least one target. Kill if the systematic injections reproduce the signals or the Keplerian model is not preferred.
2. [statistics, severity 4, raised by 8] There is no look-elsewhere or trials correction. Three hits among 496 stars, each searched from 20 to 4,000 days, may be consistent with chance. The detection threshold and the number of trial periods are not reported, nor whether the threshold was fixed before the candidates were seen.
   - Test: Run the identical pipeline on null data: shuffled epochs or scrambled residuals for the 496 stars, or at least 10^4 DR4-realistic mocks. Count the stars that pass the same thresholds and report the global FAP. Kill if the null yields three or more.
3. [error_calibration, severity 4, raised by 8] Formal DR4 epoch uncertainties for faint white dwarfs may be underestimated or non-Gaussian. That would inflate both the periodogram power and the FAP significance.
   - Test: Compare the single-star residual scatter with the formal errors across the non-flagged stars and matched-magnitude reference sources or quasars. Rescale the errors and recompute the significance of the three signals.
4. [identifiability, severity 4, raised by 3] Long periods approach or exceed the DR4 baseline. Such signals are degenerate with proper motion, parallax and drift terms, so the period may be unconstrained, and a period near the 4,000-day bound is not a detection. Short periods may also alias with scan-law sampling.
   - Test: Profile Δχ² over a fixed-period grid with parallax, proper motion and a quadratic drift left free. Report the width of the period posterior and the recovery of injected companions as a function of period. Reject any signal whose period is unconstrained.
5. [prior_art, severity 3, raised by 7] Absence from the DPAC candidate list is ambiguous. DPAC may have examined these objects and rejected them for a documented systematic reason. They may also already be known binaries from DR3 non-single-star solutions, spectroscopy or the literature.
   - Test: Cross-match the three source IDs against DPAC candidate and rejection lists, DR3 NSS tables, SIMBAD and WD binary catalogues. Apply the DPAC cuts and report which criterion, if any, rejects each object.
6. [other, severity 3, raised by 6] DR4 epoch astrometry is not public. The 496-star subset, the selection cuts and the processing version are unspecified, so the result is not reproducible. It may also have been obtained from pre-release or simulated data, or be affected by version changes.
   - Test: State the release, processing version, selection query, source IDs and code. An independent group should re-run the analysis on public DR4 or a second processing version and recover the same three objects and periods.
7. [statistics, severity 3, raised by 4] The detection rate has not been checked against the cited Sanderson 2022 yield. Three in 496 may far exceed the prediction, which would suggest a pipeline or selection problem.
   - Test: Compute the expected detectable count for 496 WDs under DR4 sensitivity and the same thresholds. Report the Poisson p-value for observing three or more.
8. [our_error, severity 3, raised by 2] Data-handling bugs are possible, such as epoch-time offsets, mis-joined source IDs, crossmatch errors or sign conventions. Any of these could produce spurious periodicities.
   - Test: Re-derive the epoch residuals with an independent script from the raw DR4 table. Verify the time system, the ID join and each WD's identity against a second WD catalogue.
9. [determinism, severity 2, raised by 6] The result may depend on analysis settings: period grid, outlier clipping, priors, split-half partition, FAP method and fitting code.
   - Test: Re-run across alternative grids, clipping thresholds, priors and two independent codes. Report whether the same three stars and periods persist in every configuration.
10. [routine_unpublished, severity 2, raised by 1] Keplerian astrometric fitting of WDs may already be routine in DPAC's non-single-star processing, making this a routine application rather than a discovery.
   - Test: Search DPAC documentation and the astrometric binary literature for Keplerian fitting of WDs over 20–4,000 days and list the overlap.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 22585 out 20243, cost $0.1058 of $1.00 cap
