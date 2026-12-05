Simulated critique, not expert opinion.

# C04 (samples)

## Forecast
- p_kill: 0.60
- causes: identifiability 0.36, error_calibration 0.17, statistics 0.14, other 0.13, our_error 0.08, determinism 0.07, prior_art 0.03, routine_unpublished 0.02

## Objections, ranked
1. [identifiability, severity 4, raised by 8] The claim says the candidate 'is a planet', but astrometry alone constrains only a period and an astrometric signature. Mass depends on inclination, so a brown-dwarf or low-mass stellar companion fits the same data. The planethood wording goes beyond the evidence.
   - Test: Fit the DR4 epoch astrometry marginalising over inclination and companion mass, using the measured white-dwarf mass. Add RV or imaging limits where they exist. The claim passes only if most of the companion-mass posterior lies below about 13 Jupiter masses and the planetary solution is preferred over brown-dwarf and stellar alternatives by a stated evidence margin.
2. [error_calibration, severity 4, raised by 8] The quoted Δχ² = 149 assumes Gaussian, uncorrelated, correctly scaled per-epoch errors. Gaia along-scan errors are correlated, affected by scan-law and chromatic systematics, and often underestimated. The nominal significance and the ±263 d period error may therefore be inflated.
   - Test: Run the same single-star plus Keplerian pipeline on a control sample of several hundred white dwarfs and field stars or quasars matched in magnitude, colour and scan coverage. Rescale the errors so the control reduced χ² distribution matches the null, then refit the candidate. The candidate survives only if its Δχ² stays well above the empirical null distribution.
3. [statistics, severity 4, raised by 6] The period of roughly 2000–2200 d is comparable to the DR4 baseline, so it covers about one orbit. The orbit can therefore be degenerate with proper motion, parallax or a linear/quadratic trend. The peak may be one of several aliases, and no false-alarm probability or trial count is reported.
   - Test: Compute a dense-grid periodogram, including periods beyond the baseline, with the full parallax and proper-motion covariance. Estimate the false-alarm probability from injection-recovery on simulated single-star datasets with the same sampling. Compare the Keplerian against a quadratic-trend model. The claim fails if the trend model fits comparably or if null datasets reach Δχ² ≥ 149 near 2000 d at a non-negligible rate.
4. [identifiability, severity 4, raised by 5] Stein 2051 B is in a wide binary with the M dwarf Stein 2051 A. Orbital motion of the pair, contamination from a bright neighbour or the reference frame, or a background source or unresolved companion could mimic a long-period residual in a single-star fit.
   - Test: Refit including a wide-companion acceleration term or relative-orbit term, plus a background-source model. Check that Δχ² and the period persist. If the signal drops substantially, it is explained by the binary motion or by blending.
5. [other, severity 3, raised by 8] The DR4 epoch astrometry and the DPAC candidate list may not be publicly available. If so, outside reviewers cannot verify or reproduce the evidence.
   - Test: Confirm the public release of the DR4 epoch astrometry and the candidate entry for Stein 2051 B. Reproduce P, σ(P) and Δχ² from the public data using the stated method.
6. [statistics, severity 3, raised by 4] The 'independent recovery' uses the same DR4 epoch astrometry, error model and scan corrections as DPAC. Agreement between the two therefore shows consistency of method, not confirmation of the signal.
   - Test: Write a separate pipeline that fits the raw along-scan data with errors re-estimated from residual scatter. Also fit held-out epoch or scan-angle subsets. Check that the period and Δχ² reproduce within uncertainties.
7. [determinism, severity 3, raised by 2] The period moves from 2011 d to 2219 d depending on the fit. This points to sensitivity to priors, starting grids or outlier clipping rather than a stable solution.
   - Test: Vary the period grid, starting points, priors and clipping thresholds across a documented set of settings. Report the fraction that recover a period within DPAC's 1σ range with Δχ² above threshold. The claim fails if recovery is unstable.
8. [other, severity 2, raised by 3] Being a pipeline candidate does not make an object a confirmed planet. Earlier astrometric candidate lists have had substantial false-positive rates, and the yield prediction does not support this particular object.
   - Test: Estimate the follow-up confirmation rate of Gaia astrometric candidates at comparable significance. Compare the expected DR4 white-dwarf planet yield against the number of candidates, and check whether the candidate count is consistent with false positives.
9. [prior_art, severity 2, raised by 1] No object-specific prior astrometric analysis of Stein 2051 B is cited, so novelty is not established.
   - Test: Search the literature and DR3 notes for earlier astrometric or dynamical analyses of Stein 2051 B, including its relativistic-deflection mass measurement, and state how this result differs from them.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 21794 out 19474, cost $0.1025 of $1.00 cap
