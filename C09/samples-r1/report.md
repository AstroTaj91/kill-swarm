Simulated critique, not expert opinion.

# C09 (samples)

## Forecast
- p_kill: 0.42
- causes: prior_art 0.30, determinism 0.17, identifiability 0.16, our_error 0.13, statistics 0.08, other 0.07, routine_unpublished 0.06, error_calibration 0.03

## Objections, ranked
1. [prior_art, severity 4, raised by 8] The claim restates the published conclusion of Jah et al. (1999), and possibly Choi et al. (2021). Running five modern cases with DE442 and GMAT is a replication unless the cases or outcomes differ materially from the published ones.
   - Test: Tabulate the inclination, epoch, departure orbit and cost for every case in Jah et al. (1999) and Choi et al. (2021) against the five new cases. Count as new only cases outside the prior parameter range, or cases whose results differ materially. If all five overlap and match, relabel the claim a replication.
2. [determinism, severity 4, raised by 8] The flyby-versus-direct ranking may depend on optimiser seeds, initial guesses, solver settings, launch epoch, ephemeris version, integrator tolerance, GMAT version or parking-orbit choices. Lunar-flyby solution spaces are multimodal, so a single run per case could flip the ranking.
   - Test: Rerun each case with 20 or more random starts and two optimisers, across launch epochs spanning a lunar cycle, two tolerance settings and two GMAT versions. The claim fails if the sign of the flyby-minus-direct difference flips in any case.
3. [our_error, severity 3, raised by 8] There may be errors in the DE442-to-GMAT pipeline, such as frames, epochs, units or the lunar GM value. The single three-body check against one published solution does not validate the flyby geometry or the delta-v accounting across all five cases.
   - Test: Recompute all five cases in an independent propagator (Orekit or a patched-conic code) using DE442 directly, and reproduce at least two published lunar-flyby plane-change benchmarks. Require agreement within about 1 m/s.
4. [identifiability, severity 3, raised by 5] 'Best direct transfer' is not defined. It could be an apogee plane change, a combined perigee manoeuvre, or a multi-burn or finite-burn optimum. If the direct case is not globally optimised with the same freedoms as the flyby, the win may be an artefact of the baseline choice or the search quality.
   - Test: Fix the baseline definitions explicitly and globally optimise each one with many random starts and a second, global method. The claim survives only if the flyby beats every baseline in all five cases.
5. [identifiability, severity 3, raised by 4] The ranking may reflect the cost metric or model mismatch rather than the physics. Possible causes are delta-v only versus counting time of flight and phasing, or the flyby being optimised in a three-body or patched-conic model while the direct transfer is evaluated in a different force model.
   - Test: Evaluate both solutions in the same high-fidelity GMAT force model with identical burn accounting. Repeat under delta-v-only and time-penalised cost definitions, and report whether the ranking holds in every case.
6. [statistics, severity 2, raised by 7] Five cases with an all-or-nothing criterion and no reported margins carry little weight. A single near-tie decides the outcome, and the cases may not represent the full inclination range.
   - Test: Report the flyby-minus-direct margin per case with a spread from the seed and epoch sweep. Sweep inclination densely from 28.5 to 80 degrees in steps of 2 to 2.5 degrees and check that the sign of the margin is stable throughout.
7. [routine_unpublished, severity 2, raised by 2] Lunar-flyby versus direct plane-change trade studies are routine in mission design, so the comparison may be standard practice rather than a new finding.
   - Test: Survey mission-analysis documentation and flight-dynamics handbooks for such trade studies at the stated inclinations, and count how many of the five cases they already cover.
8. [error_calibration, severity 2, raised by 1] No margin or uncertainty is attached to the totals. A flyby advantage smaller than the ephemeris and model uncertainty would not be a robust win.
   - Test: Run a Monte Carlo over ephemeris and model perturbations, and require the flyby advantage to exceed the resulting spread in all five cases.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 18415 out 15254, cost $0.0814 of $1.00 cap
