Simulated critique, not expert opinion.

# C04 (single)

## Forecast
- p_kill: 0.60
- causes: identifiability 0.45, error_calibration 0.13, statistics 0.12, our_error 0.10, determinism 0.08, prior_art 0.05, other 0.05, routine_unpublished 0.02

## Objections, ranked
1. [identifiability, severity 5, raised by 1] Stein 2051 B is in a wide binary with the M dwarf Stein 2051 A, about 10 arcsec away. The orbital motion of that pair adds acceleration and curvature to the astrometry. A period of about 2000-2200 d is close to the DR4 baseline (about 2000 d), so a partial Keplerian orbit is nearly degenerate with acceleration plus jerk from the wide binary. The planet interpretation is therefore not uniquely identified.
   - Test: Refit the DR4 epoch astrometry with an acceleration plus jerk model that includes the known orbital constraints of the A–B pair (Hipparcos–Gaia proper-motion anomaly, historical relative astrometry). Compare against the Keplerian model with BIC or Bayes factors. The planet claim fails if the Δχ² advantage of the Keplerian drops below about 25 or the period posterior is unbounded above the baseline.
2. [error_calibration, severity 4, raised by 1] The bright companion Stein 2051 A, roughly 2–3 mag brighter in G and about 10 arcsec away, can contaminate the windows of along-scan transits. That contamination depends on scan angle, and Gaia's scan law has quasi-periodic structure, so it can create spurious periodic residuals.
   - Test: Correlate the residuals with scan position angle and with the projected separation and position angle of A within the observing window. Refit after excluding transits where A falls within about 2–4 arcsec of the across-scan window, or after down-weighting them. The signal should persist with consistent amplitude and period.
3. [identifiability, severity 4, raised by 1] With a period at or near the baseline, the period uncertainty (±263 d) and the mass and inclination are poorly constrained. The companion mass could lie in the brown dwarf regime rather than the planetary one. 'Is a planet' needs an upper mass limit below about 13 M_Jup at high confidence.
   - Test: Run full MCMC posteriors on M_p sin i and M_p using the white dwarf mass from Sahu et al. 2017 lensing. Report the 95% upper mass bound. The claim fails if that bound exceeds 13 M_Jup.
   - Citations: Sahu et al. 2017, Science 356, 1046
4. [statistics, severity 3, raised by 1] A Δχ² of 149 from a periodogram scan of many trial periods, using formal DR4 epoch uncertainties, may overstate significance. Excess-noise and attitude-noise underestimation is common for bright or crowded sources.
   - Test: Inflate the epoch errors so that the single-star reduced χ² equals 1. Recompute the false-alarm probability using bootstrap or injection–recovery on scrambled residuals with the same time sampling. The claim needs FAP below 1e-3 after accounting for the look-elsewhere effect.
5. [other, severity 3, raised by 1] Gaia candidates are not confirmations. Long-period white dwarf companions lack independent RV confirmation, because white dwarf spectral lines are weak and broad. The claim may be downgraded to 'candidate'.
   - Test: Seek an independent constraint, for example JWST or high-contrast imaging limits on a companion at the implied separation, or a Hipparcos–Gaia proper-motion anomaly consistent with the orbit.
   - Citations: Sanderson, Bonsor & Mustill 2022, MNRAS 517, 5835
6. [determinism, severity 2, raised by 1] The independent recovery (2219 d) differs from the DPAC value (2011 d). This hints that the solution depends on fit choices such as outlier rejection, priors and the treatment of the binary.
   - Test: Repeat the fit with different outlier clipping, initial periods and noise models. Check whether the period, amplitude and significance remain stable within their errors.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Sahu et al. 2017, Science 356, 1046: no identifier
- Sanderson, Bonsor & Mustill 2022, MNRAS 517, 5835: no identifier

## Cost
- calls 1, tokens in 1085 out 1882, cost $0.0420 of $1.00 cap
