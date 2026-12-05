Simulated critique, not expert opinion.

# C07 (panel)

## Forecast
- p_kill: 0.38
- causes: our_error 0.30, determinism 0.16, routine_unpublished 0.12, identifiability 0.10, error_calibration 0.10, prior_art 0.10, statistics 0.08, other 0.04

## Objections, ranked
1. [our_error, severity 4, raised by 8] The claim text says 'lunar flyby altitude', but the windows are described as 'four published Mars windows'. The flyby body, reference radius and altitude definition are unclear, so the 0.8 km pass criterion is not tied to a defined quantity. This may be a mislabel or a wrong input.
   - Test: For each of the four windows, take the flyby body, epoch and altitude definition from the Sarin paper and the engine outputs. Recompute closest-approach altitude in both tools with one shared reference radius and frame. Report the per-window differences.
2. [determinism, severity 4, raised by 7] The altitude difference may depend on numerical settings rather than physics: integrator type, step control, tolerance, the event-location algorithm, GMAT version, and the initial guess for the differential corrector. Any of these could move the result across the 0.8 km bound.
   - Test: Re-run all four windows over integrator tolerances from 1e-10 to 1e-13, at least two integrators, two GMAT versions, and perturbed corrector initial guesses, with the DE421 file and the engine commit pinned. The claim fails if any configuration exceeds 0.8 km.
3. [our_error, severity 4, raised by 4] 'Same ephemeris and force model' is asserted but not shown. Gravity degree and order, third-body list, SRP, relativity, constants such as GM_Moon, frames, time scale (TDB vs TT) and light-time settings may differ between the tools. Any unmatched term could produce offsets above 0.8 km.
   - Test: Export both tools' force-model and frame/time configurations and diff them line by line. Toggle each term in turn and measure the altitude change. Compare state vectors at an epoch before the flyby to isolate any mismatch.
4. [error_calibration, severity 3, raised by 7] The 0.8 km threshold has no stated justification or uncertainty budget. It is not tied to integrator error, DE421 uncertainty or a mission requirement, and may have been chosen post hoc. No per-window table of altitudes and differences is given.
   - Test: Derive the tolerance a priori from a combined integrator, interpolation and ephemeris error budget. Monte Carlo the initial states and publish a per-window table of engine altitude, GMAT altitude, difference and settings. Check that 0.8 km exceeds the numerical spread.
   - Citations: Folkner, W.M. et al. 2009, The Planetary and Lunar Ephemerides DE421, JPL IPN Progress Report 42-178
5. [routine_unpublished, severity 3, raised by 6] Cross-tool re-flying of trajectories is routine flight-dynamics verification that is usually not published, so this reads as a verification step rather than a discovery.
   - Test: Ask flight-dynamics groups whether they routinely cross-check trajectories in GMAT and record it only in internal V&V. If they do, reframe the claim as a verification note.
6. [statistics, severity 3, raised by 5] Four windows is a tiny sample for an 'every window' extreme-value claim. No negative controls show that the comparison would reject a wrong match.
   - Test: Extend to 20 or more windows or a launch-date grid around each window and report the difference distribution with confidence intervals. Apply perturbed controls (epoch shifted 1 min, velocity perturbed 1 m/s, point-mass gravity), which should fail the 0.8 km criterion.
7. [identifiability, severity 3, raised by 4] Because both tools share the ephemeris and force model, agreement tests only the propagator implementation. Shared assumptions or a common altitude definition could produce a match that the data cannot tell apart from correct replication.
   - Test: Vary the altitude definition and the ephemeris (DE430 or DE440). Add a third independent tool. Check whether the agreement survives only under the correct definition.
8. [prior_art, severity 3, raised by 4] An equivalent engine-vs-GMAT flyby comparison may already appear in the Sarin paper's validation section or in the GMAT validation and tool-comparison literature.
   - Test: Search the Sarin paper, NASA NTRS, AAS/AIAA proceedings, ADS and arXiv for GMAT cross-tool flyby comparisons on these windows. If a comparable agreement is already reported, the claim is not new.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Folkner, W.M. et al. 2009, The Planetary and Lunar Ephemerides DE421, JPL IPN Progress Report 42-178: no identifier

## Cost
- calls 9, tokens in 20617 out 16736, cost $0.0915 of $1.00 cap
