Simulated critique, not expert opinion.

# Kill Swarm check: p1-m3-99p-activity (lean, claude-opus-5-5)

## Objections, most serious first
1. The evidence does not meet the claim's own threshold. The joint chance probability is about 0.6%, against a stated pass criterion of below 0.1%. That 0.6% also assumes the two detections are independent. If both detections share the same night, field, seeing or processing, the effective chance is closer to 7.5%. The empirical tail rests on only about 6 of 80 controls, so the 7.5% figure carries large Poisson uncertainty (roughly 3–15%).
   - Cause: statistics (severity 4 of 5)
   - Test that would settle it: Stack all further Rubin epochs of 99P through late 2026. Compute ring excess against at least 500 control asteroids matched in SNR, seeing, airmass and night. Pass only if the stacked chance probability is below 0.1%.
2. Distant activity of 99P/Kowal 1 is already documented. The comet was discovered active near 5 au and has a low-eccentricity orbit at roughly 4.7–7 au, with repeatedly reported activity far from the Sun. Activity at 6.64 au may therefore not be a new result, only a routine status update.
   - Cause: prior_art (severity 4 of 5)
   - Test that would settle it: Search the literature (MPECs, ATels, CBETs, archival Pan-STARRS/ZTF/DECam papers) for 99P activity reports at heliocentric distances of 6 au or more. If any exist, the claim is not novel.
3. The controls are not matched in apparent motion. A comet at about 6.6 au moves much more slowly than typical main-belt asteroids, which trail more during the exposure. Trailing, PSF variation across the focal plane, background stars or difference-image residuals could all produce or mask a ring excess without any coma being present.
   - Cause: identifiability (severity 3 of 5)
   - Test that would settle it: Recompute ring excess for slow-moving controls only (Jupiter Trojans and distant Hildas/Centaurs at similar rates and SNR). Use the PSF measured from nearby stars in the same CCD and visit, and check whether 99P still lies above the 99th percentile of that control set.
4. The ring-excess statistic may be miscalibrated. It may depend on alert-cutout normalisation, template subtraction and SNR estimation in the Fink stamps, which are small and may truncate an extended profile. In that case, apparent excesses of 0.49–0.80 could reflect noise mis-estimation rather than coma.
   - Cause: error_calibration (severity 3 of 5)
   - Test that would settle it: Inject point sources and synthetic comae of known brightness into the same Rubin difference images. Measure the ring-excess distribution and its false-positive rate at SNR about 9.
5. Two detections may be contaminated by blending or misidentification. The ephemeris offset from Miriade, a nearby star or galaxy, or an artefact could inflate the outer annulus flux.
   - Cause: our_error (severity 2 of 5)
   - Test that would settle it: Inspect the science, template and difference stamps for both epochs. Verify the ephemeris match to within 1 arcsec and check catalogs (Gaia, Legacy Survey) for sources within 5 arcsec.

---

Forecast (unvalidated, not registered): p_kill = 0.62 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Cost
- calls 1, tokens in 1103 out 1575, cost $0.0359 of $0.50 cap
