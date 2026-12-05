Simulated critique, not expert opinion.

# C08 (single)

## Forecast
- p_kill: 0.30
- causes: routine_unpublished 0.20, other 0.18, our_error 0.17, prior_art 0.15, identifiability 0.10, error_calibration 0.08, statistics 0.07, determinism 0.05

## Objections, ranked
1. [other, severity 4, raised by 1] Access to and provenance of a 'DR4 pre-release sample' containing epoch astrometry is unclear. The sample is described as including test stars, so the Gaia-4b entry could be a simulated or injected signal, or the data may not be shareable for verification.
   - Test: Document the exact data product, its release version and the source_id for Gaia-4b. Confirm with ESA documentation that the entry is real observed epoch data, and that results can be shared or reproduced.
2. [routine_unpublished, severity 3, raised by 1] Recovering a planet whose ~571 d period is already published is a validation step. Gaia DPAC orbit pipelines and independent groups routinely run such checks on epoch astrometry. As a discovery or novelty claim it is not new, though it may stand as a pipeline sanity check.
   - Test: Check whether Gaia DR4 or pre-release documentation and DPAC validation papers already list Gaia-4b as a recovered benchmark. If they do, reframe the claim as validation only.
3. [our_error, severity 3, raised by 1] The single-star Keplerian fit may mis-model the source if there are blending, binary or perspective-acceleration terms. It may also adopt Gaia's own solution through a bug, such as reading catalog orbit parameters instead of fitting the epochs.
   - Test: Re-run the pipeline on raw epoch data with catalog orbital fields masked. Run a blind fit seeded from a wide random initial period range (10–3000 d) and confirm that the global periodogram peak is at ~571 d.
4. [prior_art, severity 2, raised by 1] The Gaia-4b orbit was itself derived from Gaia astrometry (DR3 orbital solution) combined with radial velocities. Matching the period on overlapping Gaia data is therefore partly circular and does not independently confirm the method.
   - Test: Fit only the DR4 epochs not used in the DR3 solution, or the RV-independent segment. Check whether the period is still recovered within errors.
5. [error_calibration, severity 2, raised by 1] Gaia epoch errors are known to be underestimated, and the scanning law introduces systematics. 'Within uncertainties' may pass only because the inflated or deflated errors are mis-calibrated, and the false-alarm probability may be wrong for the same reason.
   - Test: Compute the false-alarm probability by bootstrapping and scrambling residuals on the actual Gaia-4b epochs, with error inflation calibrated on constant stars and quasars in the sample. Report the period uncertainty under both raw and inflated errors.
6. [determinism, severity 2, raised by 1] The baseline of roughly 5.5 yr covers only ~3–4 cycles of a 571 d orbit, and Gaia's sparse cadence can produce aliases. Period agreement may depend on initialization or optimizer settings.
   - Test: Run 100 fits with different seeds and starting periods. Require that more than 95% converge to within 1σ of 571 d and that no alias peak has comparable likelihood.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 1026 out 1789, cost $0.0399 of $1.00 cap
