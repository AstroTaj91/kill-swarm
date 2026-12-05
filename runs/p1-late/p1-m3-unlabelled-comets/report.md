Simulated critique, not expert opinion.

# Kill Swarm check: p1-m3-unlabelled-comets (lean, claude-opus-5-5)

## Objections, most serious first
1. With a 20 arcsec match radius in dense alert fields, chance coincidences with unrelated transients, variables or subtraction artifacts can be common, especially for the low-SNR (5 to 7) detections. The 90% confirmation threshold may fail.
   - Cause: identifiability (severity 4 of 5)
   - Test that would settle it: Repeat the cone search at the same radii around positions shifted by plus or minus 1 to 5 degrees along each comet's track, or time-shifted by days, and estimate the false-match rate. Then inspect the cutouts. Fewer than 55 of the 61 detections surviving as the comet (consistent motion, not a static source) kills the claim.
2. The labelling explanation may be wrong. Rubin/MPC association (ssSource/diaSource linkage) may use a different radius or rely on orbits that were stale at processing time. Comets may also be excluded from the predicted-position list because of non-gravitational terms, or the association may happen later than the alert. In that case the '1 arcsec' rule is not the cause.
   - Cause: our_error (severity 3 of 5)
   - Test that would settle it: Check the Rubin DM documentation or code (ap_association / solar-system prediction step) for the actual matching radius and for whether comets are included. Compare observed offsets with that radius. If labelled comets exist with offsets over 1 arcsec, or comets are excluded outright, the stated mechanism fails.
3. Missing association of extended or poorly predicted comets is likely already known to the Rubin solar-system team and to community brokers such as Fink and Comet Catchers. It may already be documented in release notes or community forum posts.
   - Cause: routine_unpublished (severity 3 of 5)
   - Test that would settle it: Search the Rubin Community Forum, Data Preview and alert-production release notes, and Fink solar-system documentation for statements about comet association failures or radius limits.
4. Prediction errors from Miriade for comets (non-gravitational forces, outdated orbit epochs, nucleus vs photocentre offset for active comets) can produce systematic offsets. Unrelated sources at shifted positions could then be misread as consistent multi-night offsets.
   - Cause: error_calibration (severity 2 of 5)
   - Test that would settle it: Compare Miriade positions with JPL Horizons predictions that include non-grav parameters and with MPC observations from the same nights. Check that the measured offsets fall within the predicted uncertainty ellipses.
5. The counts (61 detections, 21 comets) depend on the exposure selection, the 20 arcsec radius, and the snapshot of the alert database. Small changes may alter the numbers, and many comets may have only one detection each.
   - Cause: statistics (severity 2 of 5)
   - Test that would settle it: Report the count distribution per comet and rerun with 10 and 30 arcsec radii and an updated alert snapshot. Single-detection comets lacking multi-night confirmation should be excluded from the confirmed count.

---

Forecast (unvalidated, not registered): p_kill = 0.50 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Cost
- calls 1, tokens in 1149 out 1100, cost $0.0266 of $0.50 cap
