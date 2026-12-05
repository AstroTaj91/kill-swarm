Simulated critique, not expert opinion.

# C04 (single)

## Forecast
- p_kill: 0.68
- causes: identifiability 0.42, statistics 0.12, error_calibration 0.12, other 0.10, our_error 0.08, determinism 0.08, prior_art 0.06, routine_unpublished 0.02

## Objections, ranked
1. [identifiability, severity 5, raised by 1] The recovered period (about 2000 to 2200 d) is about as long as the DR4 epoch baseline (about 66 months, roughly 2000 d). A single partial orbit cannot be reliably told apart from quadratic or cubic acceleration terms. Here those terms are expected anyway from orbital motion in the wide Stein 2051 AB binary, so the Keplerian solution may simply be absorbing curvature.
   - Test: Fit nested models to the DR4 epoch astrometry: 5-parameter, 7-parameter acceleration, 9-parameter jerk, and Keplerian with free acceleration terms. Compare BIC and the posterior on P. If the Keplerian gives no significant improvement over the 9-parameter model (ΔBIC < 10), or P is unbounded above, the planet claim fails. Also check whether the fitted acceleration matches the expected AB orbital acceleration from the known A–B separation and masses.
2. [other, severity 4, raised by 1] Stein 2051 B lies about 10 arcsec from its brighter M-dwarf companion Stein 2051 A, and close to the background star used in the 2014 relativistic deflection measurement. Scan-angle-dependent contamination from neighbouring sources, or a slowly changing blend with a background source, can produce spurious low-frequency signals in 1D along-scan residuals.
   - Test: Regress the along-scan residuals against scan angle and against the position angle and separation of Stein 2051 A and of the background star. Refit after excluding epochs where the scan direction points toward A within ±20°. If the signal amplitude drops by more than 50% or correlates with scan geometry, it is an artefact.
   - Citations: Sahu et al. 2017, Science 356, 1046
3. [identifiability, severity 3, raised by 1] Even if the orbit is real, the companion mass depends on the poorly constrained period and inclination at such a long P. It could exceed 13 M_Jup and be a brown dwarf or low-mass star rather than a planet, so 'is a planet' may be wrong as stated.
   - Test: Use the measured WD mass (about 0.68 M_sun) and run MCMC on the Keplerian to get the posterior on companion mass. Report P(M < 13 M_Jup). Check high-contrast IR imaging and IR excess limits for a luminous companion.
4. [error_calibration, severity 3, raised by 1] Δχ² = 149 may not mean significance if the per-epoch uncertainties for a faint WD next to a bright neighbour are underestimated. The DR4 epoch error inflation and attitude noise near the baseline frequency may also produce red-noise false alarms at long periods.
   - Test: Inject and recover on comparable-magnitude single WDs and stars at similar distance and crowding in DR4. Compute the empirical false-alarm rate for Δχ² ≥ 149 at P within 0.5–1.5× the baseline. A false-alarm rate above 1% kills the claim.
5. [statistics, severity 2, raised by 1] The 'independent' recovery uses the same DR4 epoch data and a similar model family, so agreement with DPAC (2011 vs 2219 d) is not independent confirmation. The look-elsewhere effect over many WD targets also needs accounting.
   - Test: Seek confirmation from non-Gaia data: HST or ground astrometry archives of Stein 2051 B, including the Sahu et al. HST epochs, combined with Hipparcos-to-Gaia proper-motion anomaly. The claim survives only if an independent dataset shows a consistent perturbation.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Sahu et al. 2017, Science 356, 1046: no identifier

## Cost
- calls 1, tokens in 1085 out 1900, cost $0.0423 of $1.00 cap
