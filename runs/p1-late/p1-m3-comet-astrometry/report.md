Simulated critique, not expert opinion.

# Kill Swarm check: p1-m3-comet-astrometry (lean, claude-opus-5-5)

## Objections, most serious first
1. The 5-7 arcsec offsets may be an artefact of the comparison setup rather than orbit error. Possible causes: geocentric instead of topocentric predictions (Rubin site X05; diurnal parallax is several arcsec at 1-2 au), a UTC/TT or exposure-midpoint timing mismatch, or a mismatch between the astrometric frame and the light-time convention.
   - Cause: our_error (severity 5 of 5)
   - Test that would settle it: Recompute predictions with JPL Horizons and Miriade for observer code X05 at the exposure-midpoint TT, using astrometric RA/Dec. The objection holds if the offsets drop below about 1 arcsec.
2. Miriade's comet elements may be stale or lack nongravitational parameters. The newest JPL/MPC solution, already updated with recent observations from other stations, may already predict the Rubin positions. If so, the offset reflects an old orbit, not a needed correction.
   - Cause: prior_art (severity 4 of 5)
   - Test that would settle it: Compare against the latest JPL SBDB solution, including its A1/A2 nongravitational terms and solution date, and against the latest MPC orbit. The claim passes only if offsets of at least 5 arcsec persist against both.
3. For extended sources, centroids from difference imaging in alerts can be biased by coma or tail asymmetry. That would produce a systematic offset along the sunward or antisunward direction, which also explains why the offset direction is consistent across nights. The measured photocentre then need not mark the nucleus.
   - Cause: identifiability (severity 4 of 5)
   - Test that would settle it: Check whether the offset vector aligns with the projected Sun-comet position angle or the velocity vector. Remeasure centroids on the calibrated exposures, not the difference images, using a nucleus-fitting or small-aperture method.
4. Rubin/LSST submits its moving-object astrometry to the MPC as routine. The MPC/JPL orbit updates would absorb these detections without any separate claim, so the 'would correct orbits' framing is not a new result.
   - Cause: routine_unpublished (severity 3 of 5)
   - Test that would settle it: Query the MPC observation database for X05 observations of 357P and 218P on the same dates. If they are present and already used in current orbits, the claim is not new.
5. The alert astrometric uncertainties for extended, possibly faint comets may be underestimated. With only 3 detections for 218P, the case for a refit within 1 arcsec is weak.
   - Cause: error_calibration (severity 3 of 5)
   - Test that would settle it: Fit a refined orbit using Find_Orb or the JPL tool, including the Rubin points plus archival data. Report the residuals and the chi-square relative to the stated uncertainties, and check that it beats the residuals of other observers.

---

Forecast (unvalidated, not registered): p_kill = 0.60 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Cost
- calls 1, tokens in 1126 out 1514, cost $0.0348 of $0.50 cap
