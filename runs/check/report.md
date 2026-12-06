Simulated critique, not expert opinion.

# Kill Swarm check: check-m11-paper-wording (lean, claude-opus-5-5)

## Objections, most serious first
1. Statement (2) says recovery reaches 'at least 80%' in the 30-67 yr multi-year cell. That cell is 13/15 (87%). The 95% Wilson lower bound is about 62%, so the true rate could be well under 80%. Writing 'at least 80%' presents a point estimate from n=15 as a floor.
   - Cause: statistics (severity 4 of 5)
   - Test that would settle it: Compute Wilson or Clopper-Pearson intervals for every green cell. Then either reword to 'X/n recovered (95% CI ...)' or rerun with n>=40 per cell. The claim fails if the lower bound in any cited cell falls below 0.8 while the text still says 'at least 80%'.
2. Statement (6) calls an old-launch sweep 'feasible'. The evidence is synthetic only, with one A/m value and a shared force model. The method proof on real stages met only 1 of 3 targets. Leaving these limits out of the wording changes what 'feasible' means, and that is a kill condition.
   - Cause: other (severity 4 of 5)
   - Test that would settle it: Check whether the preprint text next to statement (6) explicitly states the single A/m, the shared truth/test model, and the 1/3 real-stage result. If it does not, the claim is killed. Alternatively, backtrack 2020 SO, J002E3 and 2005 VL1 with the pipeline and require recovery of the known launch dates.
3. Statement (3), that recovery collapses without radiation pressure, is partly true by construction. The truth orbits were generated with SRP at a single A/m of 0.01 m2/kg, so a gravity-only fit must fail. This shows model mismatch inside the simulation, not that real stages need SRP to be traced.
   - Cause: identifiability (severity 3 of 5)
   - Test that would settle it: Inject truths with a different or missing SRP model, a range of A/m values (0.001-0.05), and other non-gravitational terms (outgassing, Yarkovsky-like). Recompute recovery for gravity-only and SRP-fitted modes. The claim survives if gravity-only still fails for realistic A/m and SRP-fitted still succeeds when truth and test force models differ.
4. The novelty claim may be covered already. Battle et al. traced 2020 SO back to its Centaur launch with SRP. Spada refit 2005 VL1 with a non-gravitational term. ESA ASIPS does systematic identification of artificial objects. Each demonstrates SRP-dependent backward traceability of stages, although none may give a systematic recovery-versus-age map.
   - Cause: prior_art (severity 3 of 5)
   - Test that would settle it: Do a literature review of these and related papers (including J002E3 and the Apollo stage identifications) for any recovery-fraction-versus-elapsed-time or arc-length map. The novelty wording is killed if such a map exists.
   - Citations (check them): Battle et al. 2024 PSJ 5, 96; Spada 2025 RNAAS 9, 58; Pallares Chamorro et al. 2025 ESA SDC9 paper 74
5. Statement (5) says results are 'reported at T2'. About 20% of clone runs timed out, and both control misses were timeouts. Timeouts may correlate with close encounters, which are exactly the trajectories that decide recovery. Agreement 'within one object' may then hide systematic dropout.
   - Cause: determinism (severity 3 of 5)
   - Test that would settle it: Rerun T3 with no wall-clock limit, or with adaptive tolerance. Recompute the control score (requires 24/25) and the key-cell agreement. Check whether the timed-out clones are concentrated near Earth encounters.
6. In statement (4), the 1,190 decoys are not independent: there are 10 dates per object, and they share clones and orbits. The false-positive rate per object is therefore loosely bounded, and '0 of 1,190' overstates how tightly it is constrained.
   - Cause: statistics (severity 2 of 5)
   - Test that would settle it: Report the false-positive bound per object rather than per decoy (60 objects gives roughly a 5% upper bound). Optionally add calendar-shift decoys that sample dates near Earth-resonant returns.
7. Statement (1) uses 646 departures against the CAD. CAD lists only discovered NEOs, so selection biases the matching. The non-excess result may simply reflect the coverage of the catalogue, not an absence of stages.
   - Cause: identifiability (severity 2 of 5)
   - Test that would settle it: Inject the synthetic discovered stages into a mock CAD and check whether the T1 screen detects the excess at the realistic count. If it lacks power, statement (1) must state that limit.

---

Forecast (unvalidated, not registered): p_kill = 0.42 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Run notes
- Unverified citation: Battle et al. 2024 PSJ 5, 96: no identifier
- Unverified citation: Spada 2025 RNAAS 9, 58: no identifier
- Unverified citation: Pallares Chamorro et al. 2025 ESA SDC9 paper 74: no identifier

## Cost
- calls 1, tokens in 2045 out 2205, cost $0.0523 of $0.50 cap
