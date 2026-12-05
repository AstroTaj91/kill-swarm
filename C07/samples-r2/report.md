Simulated critique, not expert opinion.

# C07 (samples)

## Forecast
- p_kill: 0.30
- causes: our_error 0.30, determinism 0.22, error_calibration 0.13, statistics 0.08, identifiability 0.08, prior_art 0.07, routine_unpublished 0.07, other 0.05

## Objections, ranked
1. [our_error, severity 4, raised by 8] The claim is internally inconsistent. It names a 'lunar flyby altitude' but refers to 'published Mars windows'. The flyby body, the event and the altitude definition are unclear: closest-approach method, reference radius and shape model are all unstated. A label error or a definitional mismatch between the tools could make the comparison invalid.
   - Test: Pull the four Sarin windows and state the flyby body, epoch and encounter type for each. Recompute the altitude in both tools with one shared definition: minimum body-centred distance from a dense ephemeris with a common root-finder, minus the same reference radius. Correct the claim text if the body differs.
2. [determinism, severity 4, raised by 8] The 0.8 km agreement may depend on integrator type, step size, tolerance or GMAT version rather than on the dynamics. A single run per window does not show that the bound is robust.
   - Test: Re-run all four windows over a grid of settings: at least three tolerances (1e-10 to 1e-13), two integrators (for example RKF7(8) and PD) and two GMAT versions. The claim fails if the altitude difference exceeds 0.8 km in any window under reasonable settings.
3. [error_calibration, severity 3, raised by 6] The 0.8 km threshold has no justification and no uncertainty budget, and it may have been chosen after seeing the results. No error bars are given for either tool's altitude.
   - Test: Derive an error budget from integrator truncation, ephemeris interpolation and closest-approach root-finding error. Fix the threshold in advance and check that it exceeds the converged numerical spread. Report per-window differences with uncertainties.
4. [our_error, severity 3, raised by 5] 'Same ephemeris and force model' is asserted but not verified. Silent mismatches could produce km-scale offsets or masked cancellations: TDB vs TT vs UTC time scales, frame conventions, light-time handling, body constants, gravity degree, or DE421 interpolation.
   - Test: Export and tabulate the full configuration of both tools. Propagate a single shared state for one day and require agreement to within about 1 m. Then perturb one setting at a time and confirm the altitude difference responds as expected.
5. [statistics, severity 2, raised by 6] Four windows is a small sample and the windows may have been selected after the fact. The claim wording could be read as general agreement.
   - Test: Pre-register the window list. Extend to all Sarin windows or to a sweep over launch dates, and report the distribution and maximum of the altitude differences. Otherwise restrict the wording to the four windows.
6. [prior_art, severity 2, raised by 5] Cross-validating against GMAT with the same dynamics is routine verification. A comparable comparison may already appear in the GMAT validation documentation or the Sarin paper.
   - Test: Search the Sarin paper and the GMAT validation reports for an engine-to-GMAT flyby comparison on these windows. If one exists, reframe the claim as a confirmation.
7. [identifiability, severity 2, raised by 3] Both tools share DE421 and the same force model, so agreement may reflect shared assumptions and would not catch a common modelling error. It is not independent validation. If the engine solutions were taken directly from the Sarin paper, the test is also not independent.
   - Test: Rerun with an alternative ephemeris (for example DE440) and a varied force model. Inject a deliberate engine error and confirm the comparison detects it. Confirm the engine solutions were re-solved independently.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 18871 out 14325, cost $0.0799 of $1.00 cap
