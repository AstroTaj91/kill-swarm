Simulated critique, not expert opinion.

# C09 (single)

## Forecast
- p_kill: 0.55
- causes: prior_art 0.35, our_error 0.20, routine_unpublished 0.12, identifiability 0.10, determinism 0.08, other 0.08, error_calibration 0.04, statistics 0.03

## Objections, ranked
1. [prior_art, severity 4, raised by 1] This is not new. Lunar-flyby plane changes are long established in mission design. Jah et al. 1999 already made this comparison. The HGS-1 (AsiaSat-3) rescue in 1998 used lunar flybys for exactly this purpose. Re-running five cases mostly re-confirms known results rather than producing a new finding.
   - Test: Search the literature (AAS/AIAA, JGCD, Acta Astronautica) for lunar-flyby versus direct plane-change ΔV comparisons covering 28.5 to 80 degrees. If published tables already cover the same cases, the claim is not new.
   - Citations: Jah, Potterveld, Rustick & Madler 1999
2. [our_error, severity 4, raised by 1] The result depends on the starting orbit, and the claim does not say which one. For LEO-to-LEO, a lunar round trip costs roughly 6 km/s (TLI plus return capture) without aerobraking. A direct 28.5 deg change at LEO costs about 3.8 km/s. So at the low-inclination end the flyby probably loses, and the 'all five cases' criterion would fail.
   - Test: State the initial and final orbits for each case. Compute flyby total ΔV and direct ΔV for LEO-to-LEO at 28.5 deg. The criterion fails if flyby ΔV exceeds direct ΔV.
3. [identifiability, severity 4, raised by 1] The direct baseline may be too weak. 'Best direct transfer' must include bi-elliptic transfers that do the plane change at high apogee, and optimally split combined burns. Leaving these out inflates the advantage of the flyby.
   - Test: Re-optimise the direct baseline with bi-elliptic transfers (apogee up to lunar distance) and split plane changes in GMAT. Check whether the flyby still wins all five cases.
4. [determinism, severity 3, raised by 1] Flyby solutions are sensitive to optimiser initial guesses, launch epoch and lunar phase. Finding a local optimum in one case can flip the ranking near break-even inclinations.
   - Test: Run a multi-start optimisation over epochs spanning one lunar month for each case. Report the spread of ΔV and whether the ranking is consistent across starts and epochs.
5. [our_error, severity 2, raised by 1] The flyby solution comes from three-body optimisation, but the pass/fail check is done in GMAT with a different force model. A mismatch between the two could hide extra correction ΔV.
   - Test: Propagate the optimised flyby trajectories in GMAT with the full DE442 ephemeris plus J2. Include the trajectory-correction ΔV in the flyby total before comparing.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Jah, Potterveld, Rustick & Madler 1999: no identifier

## Cost
- calls 1, tokens in 1033 out 1589, cost $0.0359 of $1.00 cap
