Simulated critique, not expert opinion.

# Kill Swarm check: p1-m3-491p-activity (lean, claude-opus-5-5)

## Objections, most serious first
1. The control sample is mismatched. The 80 asteroid controls are low signal-to-noise, while the comet detections are at S/N about 75–80. A ring-to-core statistic usually grows with S/N, because wings rise above the noise and bright difference-image residuals and slight PSF mismatch add flux. So the apparent excess may be an S/N artifact rather than coma.
   - Cause: our_error (severity 5 of 5)
   - Test that would settle it: Recompute the ring statistic for stars and asteroids at S/N 60–100 in the same visits and CCDs, in z band and at matching seeing. If the comet values of 1.81–1.82 fall within the distribution of these matched point sources, the activity claim fails.
2. Alert stamps are difference images. Extended residuals can come from template subtraction, from the comet or a background source sitting in the template, from trailing during the exposure, or from PSF-matching errors. These can mimic a coma-like profile.
   - Cause: identifiability (severity 4 of 5)
   - Test that would settle it: Measure the profile on calibrated science images (calexp) rather than difference stamps. Compare it with a trailed PSF model built from the comet's motion rate. If no significant excess remains after the trail-convolved PSF is fit, the claim fails.
3. Activity near 4.75 au may already be recorded. Numbered periodic comets are often discovered or recovered while active at large distances. MPC observation records include total-magnitude (T) and nuclear-magnitude (N) flags and coma notes, and discovery or recovery MPECs/CBETs may already describe 491P as diffuse at similar distances.
   - Cause: prior_art (severity 4 of 5)
   - Test that would settle it: Search MPECs, CBETs, MPC observation remarks, the COBS database, Seiichi Yoshida's comet pages, and ADS for 491P. Check its activity history versus heliocentric distance. Any report of coma at r ≳ 4.5 au would refute the novelty claim.
4. Activity of known comets at 4–5 au is routinely flagged by surveys and amateur or citizen projects such as Rubin Comet Catchers. That kind of activity is generally not considered newsworthy, especially for Jupiter-family comets near aphelion or on inbound legs.
   - Cause: routine_unpublished (severity 3 of 5)
   - Test that would settle it: Check Rubin Community Forum and Comet Catchers threads, and ZTF/ATLAS reports, for 491P in the same apparition. If 491P was already flagged as active there, novelty is negated.
5. There are only two detections, possibly from the same night. The 1.0–1.1 arcsec offset from prediction leaves room for misassociation or for blending with a background source.
   - Cause: statistics (severity 2 of 5)
   - Test that would settle it: Confirm that the motion rate between the detections matches the 491P ephemeris. Check pre- and post-epoch templates for a static source at those positions.

---

Forecast (unvalidated, not registered): p_kill = 0.72 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Cost
- calls 1, tokens in 1222 out 1465, cost $0.0342 of $0.50 cap
