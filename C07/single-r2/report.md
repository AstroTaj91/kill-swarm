Simulated critique, not expert opinion.

# C07 (single)

## Forecast
- p_kill: 0.27
- causes: determinism 0.23, routine_unpublished 0.22, our_error 0.20, error_calibration 0.10, prior_art 0.10, identifiability 0.06, other 0.05, statistics 0.04

## Objections, ranked
1. [determinism, severity 4, raised by 1] Lunar flyby altitude is highly sensitive to the state at departure. A sub-km match may hold only at one GMAT integrator setting and tolerance. Changing the propagator (RK89 vs PD78), the step tolerance or the GMAT version could push one window past 0.8 km.
   - Test: Re-fly all four windows in GMAT with at least two integrators, tolerances from 1e-9 to 1e-13, and two GMAT releases. The claim passes only if the maximum altitude difference stays at or below 0.8 km in every configuration.
2. [our_error, severity 3, raised by 1] 'Same force model' may not really be identical. Differences in time scale (TDB vs TT/UTC), frame (ICRF vs EME2000 vs MJ2000Eq), Earth or lunar gravity degree, SRP and third bodies could produce offsets that are hidden or that partly cancel. Agreement could be coincidental, or the claimants may have misconfigured one tool.
   - Test: Export the full GMAT script and the engine configuration. Check the initial-state epoch and frame conversion to the millimetre level. Run a force-model ablation that toggles each perturbation and confirm the residual stays below 0.8 km.
3. [routine_unpublished, severity 3, raised by 1] Cross-checking a custom trajectory engine against GMAT is standard verification practice in mission design and rarely counts as a new result.
   - Test: Survey mission-design validation reports, such as GMAT acceptance tests and published engine validations, for equivalent GMAT re-fly comparisons of flyby trajectories.
4. [identifiability, severity 3, raised by 1] Agreement may come from GMAT being re-targeted to the engine's flyby conditions, rather than from a pure propagation of the engine's initial state. That would make the match close to tautological.
   - Test: Confirm that GMAT propagates the engine's departure state open loop, with no differential corrector, and report the altitude difference from that run.
5. [prior_art, severity 2, raised by 1] The Sarin window paper or GMAT documentation may already report GMAT-verified flyby altitudes for these same windows.
   - Test: Check whether the Sarin paper's supplementary material includes GMAT or other independent-tool verification of the flyby altitudes for these four windows.
6. [error_calibration, severity 2, raised by 1] The 0.8 km threshold may have been chosen after the differences were seen. The claim also does not state the expected error budget, such as targeting-convergence tolerance and ephemeris interpolation error.
   - Test: Derive the threshold independently from the engine's targeting tolerance and the GMAT propagation error, using a backward-forward propagation consistency test. Compare the reported differences against that budget.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 1, tokens in 996 out 1385, cost $0.0317 of $1.00 cap
