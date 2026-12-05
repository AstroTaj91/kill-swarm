Simulated critique, not expert opinion.

# C08 (single)

## Forecast
- p_kill: 0.25
- causes: prior_art 0.20, routine_unpublished 0.20, our_error 0.17, error_calibration 0.15, identifiability 0.10, statistics 0.08, determinism 0.05, other 0.05

## Objections, ranked
1. [prior_art, severity 3, raised by 1] The recovery is circular and adds little. Gaia-4b's published orbit was derived from essentially the same Gaia epoch astrometry. Recovering a period of about 571 d from the data that defined it does not show the method can detect anything, and the result is not new.
   - Test: Run the Wobble Sieve blind on the full pre-release sample with the target identity hidden. Report the full candidate list, its false-alarm rates, and its rank for Gaia-4b. Compare against the published Gaia/RV orbit solution. Recovery only at top rank with FAP<1e-3 counts as a meaningful detection.
2. [routine_unpublished, severity 3, raised by 1] Keplerian periodogram fitting of Gaia epoch astrometry is routine. DPAC's non-single-star pipeline and several community codes (e.g., orvara, kepmodel-style fitters) already do it, so a single known-planet recovery does not set this pipeline apart.
   - Test: Benchmark against the DPAC NSS orbital solution and one public astrometric orbit fitter on the same sources. Compare recovered P, e and a0 and their uncertainties. If they match to within errors, the claim reduces to a sanity check.
3. [error_calibration, severity 3, raised by 1] 'Within uncertainties' is loose. If the pipeline's period error is inflated, or the published error is used generously, a pass is nearly guaranteed. If the errors are underestimated, a correct solution could fail.
   - Test: Use injection-recovery on synthetic Gaia cadence with P≈571 d and the same S/N. Check that the pull distribution (P_fit−P_true)/σ_P has unit width. Then state the pass threshold in advance as |ΔP| < 2σ combined.
4. [our_error, severity 3, raised by 1] Pre-release data handling errors could bias the result: epoch time standards, AL-scan abscissa conventions, outlier flags, or the wrong source ID among the mixed planets, quasars and test stars.
   - Test: Cross-check the source_id and the number of epochs against the DR4 pre-release documentation. Rerun the fit with documented outlier rejection, and confirm that a quasar control gives no significant period.
5. [identifiability, severity 2, raised by 1] The Gaia scanning law and the parallax/proper-motion terms can create aliases or absorb part of the orbital signal. A single-star fit with a periodogram might lock onto an alias, especially if the pre-release epochs cover a limited baseline.
   - Test: Show the periodogram over 10–3000 d and the window function. Confirm that the 571 d peak is not a scanning-law or 1-yr alias. Fit jointly with parallax and proper motion and check that the solution is stable.
6. [determinism, severity 1, raised by 1] Periodogram grid choice and optimizer starting points can change which peak is chosen and the fitted uncertainties.
   - Test: Rerun with three grid densities and 50 random optimizer initializations. Require the best-fit P to agree to well within σ_P.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 1026 out 1780, cost $0.0397 of $1.00 cap
