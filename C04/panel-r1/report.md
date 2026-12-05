Simulated critique, not expert opinion.

# C04 (panel)

## Forecast
- p_kill: 0.60
- causes: identifiability 0.36, error_calibration 0.18, statistics 0.16, other 0.10, our_error 0.07, determinism 0.06, prior_art 0.04, routine_unpublished 0.03

## Objections, ranked
1. [identifiability, severity 5, raised by 7] Stein 2051 B is in a known wide binary with the M dwarf Stein 2051 A. The single-star fit does not model the orbital motion of that companion, photocentre or reflex effects, or a possible unresolved close companion. Any of these could produce a long-period astrometric residual that mimics the planet signal.
   - Test: Fit the wide-binary orbit jointly with the candidate, using the known relative astrometry of A and B, or subtract it before the periodogram. Compare the Keplerian-plus-binary model with the binary-only model by Bayesian evidence or ΔBIC. Check that A's own residuals do not show the same period. The claim survives only if the residual periodicity at about 2000 d remains significant after the binary motion is removed.
2. [identifiability, severity 5, raised by 6] The period (about 2011 to 2219 d, roughly 5.5 to 6 yr) is comparable to the DR4 baseline. A signal this long is degenerate with proper-motion and parallax errors, quadratic acceleration terms and slowly varying scan-law or attitude systematics.
   - Test: Refit with proper motion and parallax free, plus a linear and a quadratic acceleration term and a red-noise GP term. Compare against the Keplerian model by evidence or cross-validated likelihood. Inject synthetic orbits of 1500 to 2500 d into the real scan geometry and measure period bias and recovery. Also inject trend-only nulls and record how often they reach Δχ² ≥ 149.
3. [statistics, severity 4, raised by 7] Δχ² = 149 is quoted without a look-elsewhere-corrected false-alarm probability. That correction must cover the period grid and the number of white dwarfs searched.
   - Test: Run the identical period search on matched null realisations (simulated, shuffled or scrambled residuals with the same scan law) and on a control sample of white dwarfs. Compute the global probability that the maximum Δχ² reaches 149 or more. The claim fails if that probability exceeds about 1e-3.
4. [error_calibration, severity 4, raised by 7] Gaia formal epoch uncertainties are likely underestimated, with excess noise, correlated errors and scan-angle systematics. This would inflate both Δχ² and the stated precision of the period.
   - Test: Check the reduced χ² of the null single-star fit. Inflate the epoch errors using an excess-noise model calibrated on quasars or comparable single white dwarfs, or apply a correlated-noise model. Then refit and confirm that Δχ² stays well above the trials-corrected threshold.
   - Citations: arXiv:2012.03380
5. [identifiability, severity 4, raised by 6] The claim states 'is a planet', but astrometry alone gives a sky-projected orbit whose companion mass depends on inclination and on the primary mass. Nothing on the card excludes a brown dwarf or low-mass star, and there is no independent RV, imaging or photometric confirmation.
   - Test: Derive the posterior on companion mass from the full orbit fit, marginalised over inclination and over the white-dwarf mass and its uncertainty. Report the fraction of the posterior below 13 Jupiter masses. Either obtain RV, imaging or photometric data that break the sin i degeneracy, or downgrade the claim to 'astrometric companion candidate'.
6. [statistics, severity 3, raised by 7] The 'independent recovery' reuses the same DR4 epoch astrometry and model family. The two periods agree within about 1σ, so this is the same peak found again and does not confirm the signal against shared systematics.
   - Test: Recover the signal with a pipeline that shares no code or priors with DPAC and uses different epoch selection and weighting. Also fit each half of the baseline and each field-of-view or time subset separately. Count the signal as independently confirmed only if it persists consistently across these.
7. [other, severity 3, raised by 3] The pass criterion ('real planet rather than noise, artefact or other cause') has no predefined thresholds. It also cannot be met by astrometry alone, so the claim is not testable as written.
   - Test: Pre-register thresholds on the false-alarm probability, the trials-corrected Δχ², the rival explanations to be excluded and the companion-mass limit. If no independent data channel is available, restate the claim as 'astrometric signal consistent with a companion'.
8. [determinism, severity 3, raised by 2] The pipeline has not been shown to detect a signal reliably in this regime, near the systematic floor at 5.5 pc and this magnitude. It is also not shown that the result is stable to calibration and attitude choices, reference sources or seeds.
   - Test: Repeat the fit with alternative calibration and attitude treatments, different reference-source selections and multiple seeds and starting periods. Run injection-recovery on a grid of amplitudes and periods. Require the recovered period and Δχ² to be stable across all of these.
9. [prior_art, severity 2, raised by 2] Novelty is not established. The claim is an interpretation of an existing DPAC candidate, and earlier DR3 non-single-star solutions or published companion searches of Stein 2051 B are not checked.
   - Test: Cross-match against the DR3 non-single-star and orbit catalogues. Search the literature for astrometric, timing or imaging companion constraints on Stein 2051 B, and compare them with the candidate's period and mass.
10. [routine_unpublished, severity 2, raised by 1] An independent single-star refit with false-alarm checks on a catalogue candidate is routine follow-up practice. It adds no new datum.
   - Test: Compare the method step by step with the standard DPAC validation. If it is equivalent, novelty requires new RV, imaging or timing data.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 23807 out 23265, cost $0.1147 of $1.00 cap
