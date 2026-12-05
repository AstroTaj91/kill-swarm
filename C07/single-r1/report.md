Simulated critique, not expert opinion.

# C07 (single)

## Forecast
- p_kill: 0.30
- causes: routine_unpublished 0.25, our_error 0.25, determinism 0.25, error_calibration 0.10, statistics 0.05, identifiability 0.05, prior_art 0.05

## Objections, ranked
1. [determinism, severity 4, raised by 1] Lunar flyby altitude is extremely sensitive to the initial state. Small differences in integrator tolerance, step control, Earth/Moon gravity field degree and order, and time-system conversion (TDB vs UTC, leap seconds) can change periapsis altitude by kilometres. Agreement within 0.8 km may depend on the specific GMAT settings chosen.
   - Test: Re-fly all four windows in GMAT with two integrators (RKF89 and PrinceDormand78) at tolerances 1e-10 to 1e-13, and with gravity degree/order varied. Report the spread in flyby altitude. The claim holds only if the maximum difference stays at or below 0.8 km across all settings.
2. [our_error, severity 3, raised by 1] 'Same force model' may hide mismatches: the GMAT DE421 versus DE430 default, non-spherical lunar gravity, solar radiation pressure, or the frame and epoch used to hand the state over. A handoff error, or tuning GMAT until it matched, would make the agreement an artifact.
   - Test: Publish the GMAT scripts and the exact initial states, with epoch in TDB and frame stated. Have an independent person run them unmodified and confirm the reported differences.
3. [routine_unpublished, severity 2, raised by 1] Cross-validating a trajectory tool against GMAT is standard verification practice. It confirms the engine but is not a new finding.
   - Test: Survey mission-design verification reports for engine-versus-GMAT/STK cross-checks. If such checks are routine, recast this claim as validation rather than a result.
4. [error_calibration, severity 2, raised by 1] With only four windows, a 0.8 km threshold that was chosen after seeing the results is weak evidence. It may also lack an uncertainty budget, for example from the truncation error of each tool.
   - Test: Pre-specify the threshold from an integration-error budget. Estimate each tool's self-consistency by running forward-backward propagation, and check that the differences between tools exceed those self-errors.
5. [our_error, severity 2, raised by 1] If periapsis is defined differently in the two tools, the comparison is not like-for-like. Examples are altitude above a 1737.4 km mean sphere versus a reference ellipsoid, or a periapsis found by event detection versus one sampled at output steps.
   - Test: Compute the altitude in both tools using the same lunar radius and a root-found periapsis event, then recompare.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 996 out 1049, cost $0.0250 of $1.00 cap
