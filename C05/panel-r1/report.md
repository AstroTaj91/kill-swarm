Simulated critique, not expert opinion.

# C05 (panel)

## Forecast
- p_kill: 0.55
- causes: our_error 0.23, identifiability 0.20, error_calibration 0.20, statistics 0.15, determinism 0.09, routine_unpublished 0.05, prior_art 0.04, other 0.04

## Objections, ranked
1. [error_calibration, severity 5, raised by 8] The offset may be an artefact of rounding in the printed tables. With v_inf near 3 km/s, a rounding error of 0.005 km/s gives a C3 error of about 0.03 km²/s². A shift of 2 to 3 units in the last printed digit is what quantisation would produce. The card states neither the printed precision nor any error budget for the reproduction.
   - Test: Record the printed precision of each column. Run a Monte Carlo or interval propagation over the rounding range of every printed input (v_inf, state, epoch, radius). Check whether the monograph C3 falls outside the 95% interval for the 9 offset rows. Separately, recompute C3 from the printed v_inf and from the printed state vectors and compare the two.
2. [statistics, severity 4, raised by 8] Only 9 of 18 matched rows show the offset, out of 26 rebuilt transfers. The other 9 agree with the monograph and 8 transfers are unmatched with no stated reason. A half-and-half split does not support 'systematic'. The same-sign claim is not tested against a null. The matching was done after seeing residuals, with no pre-registered threshold and no multiple-comparison control. The deviant rows may cluster by epoch, transfer class or table page.
   - Test: Publish signed C3 residuals for all 26 transfers, using a matching rule stated in advance. Run a sign test and a bootstrap confidence interval for the mean residual. Use permutation or Fisher tests to check whether the deviant rows cluster by epoch, class or page. Keep the word 'systematic' only if zero offset is rejected on the full pre-registered set.
3. [identifiability, severity 4, raised by 7] Several rival model explanations fit the data equally well. The monograph may have used a different ephemeris (pre-DE421 or another version), different Earth and Moon GM values or mass ratio, a different time scale or frame, or a different central body. Any of these would give a same-sign offset, so the card cannot attribute the difference to an error in the monograph.
   - Test: Run a factorial over ephemeris (DE405/DE421/DE440), GM set, time scale and centre (Earth vs EMB). Regress the residuals on each setting. If the monograph's documented constants remove the offset, the claim fails.
   - Citations: Parker, J. S. and Anderson, R. L., Low-Energy Lunar Trajectory Design, JPL/Wiley, 2014; Folkner, W. M. et al., The Planetary and Lunar Ephemerides DE421, JPL IPN Progress Report 42-178, 2009; Folkner, W. M. et al., The Planetary and Lunar Ephemerides DE430 and DE431, JPL IPN Progress Report 42-196, 2014
4. [our_error, severity 4, raised by 6] A single error in the claimants' own pipeline could produce the same-sign offset. Candidates include a transcription mistake, a units slip (km vs m, days vs s), a wrong epoch scale, or a frame-conversion bug. No independent second transcription or audit of conversions is described.
   - Test: Have a second person transcribe all 26 rows blind and diff the result. Unit-test every conversion. Check one transfer by hand against both tools. If fixing one shared input removes the offset, the claim is withdrawn.
5. [determinism, severity 3, raised by 7] The offset may depend on integrator tolerance, step control, the Lambert or targeting solver, or the force-model options (SRP, light-time). For multi-day lunar transfers these can shift C3 at the 0.01 km²/s² level.
   - Test: Re-run all 26 transfers in Python and GMAT over tolerances from 1e-10 to 1e-14, at least two integrators, several step settings and the force-model variants. The offset must stay within a small fraction of its size across the grid.
6. [other, severity 3, raised by 6] The GMAT pass criterion is weak and not independent. GMAT takes the same transcribed inputs and possibly the same constants, so agreement between GMAT and Python cannot show the monograph is wrong. It is also unclear whether the GMAT run has been done at all.
   - Test: Restate the criterion: the offset must exceed the propagated rounding uncertainty and persist across the ephemeris and integrator grids. Run GMAT using independently sourced states, for example from Horizons, and report per-row GMAT-minus-Python and monograph-minus-GMAT differences.
7. [identifiability, severity 3, raised by 4] The card may be comparing different quantities. C3 can be defined at different reference radii, from the parking orbit or as Earth-centred versus Moon-centred energy, and the monograph's definition is likely documented there or already known to practitioners.
   - Test: Extract the monograph's stated C3 definition and frame, and recompute all rows under each candidate definition. If one definition makes all 18 matched rows agree, the offset comes from a convention mismatch. Also check the monograph errata.
   - Citations: Parker, J. S. and Anderson, R. L., Low-Energy Lunar Trajectory Design, JPL/Wiley, 2014
8. [routine_unpublished, severity 2, raised by 3] Reconciling tabulated C3 values against modern ephemerides and tools is routine in mission design teams. Offsets of this size are usually treated as known ephemeris-version effects, so the result may not be new.
   - Test: Search the lunar-transfer literature and ask mission-design practitioners for reconciliations of these tables. If the offset is already attributed to an ephemeris or constant change, the claim is not new.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Parker, J. S. and Anderson, R. L., Low-Energy Lunar Trajectory Design, JPL/Wiley, 2014: no identifier
- Folkner, W. M. et al., The Planetary and Lunar Ephemerides DE421, JPL IPN Progress Report 42-178, 2009: no identifier
- Folkner, W. M. et al., The Planetary and Lunar Ephemerides DE430 and DE431, JPL IPN Progress Report 42-196, 2014: no identifier
- Parker, J. S. and Anderson, R. L., Low-Energy Lunar Trajectory Design, JPL/Wiley, 2014: no identifier

## Cost
- calls 9, tokens in 23330 out 21147, cost $0.1105 of $1.00 cap
