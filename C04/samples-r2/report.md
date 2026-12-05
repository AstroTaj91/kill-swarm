Simulated critique, not expert opinion.

# C04 (samples)

## Forecast
- p_kill: 0.60
- causes: identifiability 0.37, statistics 0.18, error_calibration 0.16, other 0.10, our_error 0.08, determinism 0.06, prior_art 0.03, routine_unpublished 0.02

## Objections, ranked
1. [identifiability, severity 4, raised by 8] Astrometry gives an orbit but leaves the companion mass uncertain because of the inclination (and mass-ratio) degeneracy. A brown dwarf, a low-mass star, or a blended or background source can fit equally well, so 'is a planet' is not established without a mass constraint.
   - Test: Fit the DR4 epoch astrometry with a free companion mass and inclination, using the measured white-dwarf mass and the 5.5 pc distance. Report the mass posterior. The claim passes only if the 95% interval lies below about 13 Jupiter masses and is consistent with RV and imaging limits.
2. [statistics, severity 4, raised by 7] No trials-corrected false-alarm probability is given. The candidate was selected from many white dwarfs and a wide period grid, so the nominal Δχ²=149 overstates significance, and DR4 candidates carry a substantial false-positive base rate.
   - Test: Inject and recover synthetic signals with the DR4 scan pattern, and run the same pipeline on a control sample of white dwarfs with no known companions. Compute a global FAP for Δχ²≥149 at periods of 5–7 yr. The claim fails if comparable signals arise at a non-negligible rate.
3. [error_calibration, severity 4, raised by 6] Δχ² depends on correct per-epoch errors. Gaia uncertainties are often underestimated, and correlated or red noise, chromaticity and attitude systematics could produce or inflate the signal.
   - Test: Refit with a free error-scaling term and a red-noise or GP model, or with the published DR4 inflation factors. Check that Δχ² stays above a threshold calibrated by injection.
4. [identifiability, severity 4, raised by 3] Stein 2051 is a known wide binary with an M-dwarf companion (A). B's orbital motion around the common barycentre can be absorbed by a single-star fit into a spurious long-period orbit.
   - Test: Fit a model that includes the motion from the A–B wide orbit, using the known relative astrometry, and compare Δχ²/BIC against the single-star Keplerian. The claim fails if Δχ² drops below threshold or the period moves to track the binary motion.
5. [other, severity 3, raised by 5] The 'independent recovery' reuses the same DR4 epochs and a similar model, so shared systematics (scan-angle, chromaticity, nuisance terms) would reproduce it. It shows consistency, not confirmation.
   - Test: Recover the signal in split subsets (by year and by scan direction), with an independent reduction and freed nuisance parameters, and in control stars of similar magnitude and colour. The claim fails if the signal vanishes or appears in the controls.
6. [identifiability, severity 3, raised by 4] The period (about 2000 d) is comparable to the DR4 baseline. The orbit is therefore degenerate with parallax, proper motion and scan-law terms, and the 2011±263 d and 2219 d solutions show the period is poorly pinned.
   - Test: Run a joint MCMC or nested-sampling fit of parallax, proper motion and orbit. Check whether the period posterior is multimodal, and whether the orbit persists with the astrometric priors fixed to DR3.
7. [other, severity 2, raised by 7] The claim relies on DR4 epoch astrometry and a DPAC list that may not be public, so outside reviewers cannot verify it.
   - Test: On public DR4 release, confirm the DPAC entry and re-run the fit from the public epochs. Check that the period and Δχ² match the quoted values.
8. [determinism, severity 2, raised by 2] The recovered period and significance may depend on fit settings (grid spacing, starting points, software version) or on scan-law aliasing.
   - Test: Vary the grid spacing, starting points and data segmentation. Check that the period stays within the DPAC uncertainty.
9. [our_error, severity 2, raised by 2] A procedural error in the independent fit (wrong epoch, reference-frame correction or distance) could produce the result. Separately, the wording 'is a planet' overstates the evidence relative to 'candidate'.
   - Test: Have a second group reproduce the fit blind from the raw DR4 epochs.
10. [prior_art, severity 1, raised by 1] The candidate already appears in the DPAC catalogue, so the claim may add little beyond restating the catalogue entry.
   - Test: Compare the claim's content with the DPAC entry and with the yield framework of Sanderson 2022.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 20503 out 18816, cost $0.0950 of $1.00 cap
