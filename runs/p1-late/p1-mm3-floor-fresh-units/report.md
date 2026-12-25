Simulated critique, not expert opinion.

# Kill Swarm check: p1-mm3-floor-fresh-units (lean, claude-opus-5-5)

## Objections, most serious first
1. Latitude-dependent shallowing of Martian craters, including fresh-appearing ones, is already documented. Boyce et al. 2005 and Stewart and Valiant 2006 report it. Cintala and Mouginis-Mark 1980 is also cited for a latitude trend. Controlling for SIM 3292 unit and diameter bin is a refinement and may not count as a new result.
   - Cause: prior_art (severity 4 of 5)
   - Test that would settle it: Compare the reported Delta and its sign against the latitude depth-diameter offsets in Boyce et al. 2005 and Stewart and Valiant 2006, converted to log10 residuals. If the within-unit Delta is not distinguishable from their pooled offset, the novelty reduces to the unit control.
   - Citations (check them): doi:10.1029/2004JE002328; Stewart and Valiant 2006, Meteorit. Planet. Sci. 41, 1509
2. Only 520 craters at 40 to 75 degrees are spread over 28 cells. Many cells may sit near the minimum of 5 craters per side. With 10 by 10 degree blocks, the number of effective independent high-latitude blocks may be small. The 95% interval could then be too narrow or unstable.
   - Cause: statistics (severity 3 of 5)
   - Test that would settle it: Report the number of distinct high-latitude blocks per cell. Rerun the bootstrap with 20 by 20 degree blocks and with leave-one-unit-out. The claim fails if the upper 95% bound crosses zero.
3. The 2012 rim and floor state codes come from human classification on THEMIS or CTX imagery. Image quality differs systematically with latitude because of frost, haze and illumination. 'Fresh' at 40 to 75 degrees may therefore admit more modified craters, biasing depths shallower.
   - Cause: identifiability (severity 3 of 5)
   - Test that would settle it: Blind re-classify a random sample of ~100 state-4 craters from each latitude band using CTX. Recompute Delta on the agreed-fresh subset.
4. Shallower depths at mid-latitudes in rim and floor state 4 craters may reflect thin ice-rich mantle or subsurface ice. They may also reflect target volatile content, or limits of MOLA gridded depths and resolution at high latitude. The data cannot attribute Delta to any single mechanism.
   - Cause: identifiability (severity 2 of 5)
   - Test that would settle it: Repeat using only craters ≥7 km, where MOLA depth error is relatively small. Also stratify by mapped latitude-dependent mantle presence. Check whether Delta persists in mantle-free cells.
5. The join between the 2012 and 2020 catalogues by position and diameter, and the point-in-polygon unit assignment, may mis-assign craters near polygon boundaries or projection seams at high latitude. The fixed depth-diameter curve may also be mis-specified for simple versus complex craters. Either could produce a spurious offset.
   - Cause: our_error (severity 2 of 5)
   - Test that would settle it: Vary the join tolerance and use an alternative depth-diameter curve, for example a piecewise simple/complex fit. Exclude craters within 1 crater diameter of unit boundaries. Delta should remain ≤ -0.05 dex.
   - Citations (check them): doi:10.1029/2011JE003967

---

Forecast (unvalidated, not registered): p_kill = 0.42 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Run notes
- Unverified citation: Stewart and Valiant 2006, Meteorit. Planet. Sci. 41, 1509: no identifier

## Cost
- calls 1, tokens in 1737 out 1611, cost $0.0392 of $0.50 cap
