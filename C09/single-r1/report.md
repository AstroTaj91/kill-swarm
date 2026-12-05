Simulated critique, not expert opinion.

# C09 (single)

## Forecast
- p_kill: 0.55
- causes: prior_art 0.32, our_error 0.20, determinism 0.15, identifiability 0.12, routine_unpublished 0.12, statistics 0.03, error_calibration 0.03, other 0.03

## Objections, ranked
1. [prior_art, severity 4, raised by 1] This is a confirmation of Jah et al. (1999), not a new finding. Lunar-flyby plane changes are already documented in the literature and were flown operationally, for example in the HGS-1 (AsiaSat-3) rescue. So the claim mainly re-establishes known results.
   - Test: Search for post-1999 studies that compare lunar-flyby and direct or bi-elliptic plane-change delta-v across the same inclination range, including Choi et al. 2021. If they already report the same ordering, the novelty claim fails.
   - Citations: Jah, Potterveld, Rustick & Madler 1999; Choi et al. 2021
2. [identifiability, severity 4, raised by 1] The verdict depends on what counts as the 'best direct transfer'. A three-impulse or bi-elliptic transfer with the plane change made at a high apogee costs almost the same as a lunar flyby. At low inclination change (the 28.5 deg case) the direct option may win. One loss out of five fails the stated all-five test.
   - Test: In GMAT, optimise both of the following for each case and compare total delta-v: (a) combined-plane-change Hohmann, and (b) bi-elliptic or three-impulse with apogee up to lunar distance. The claim fails if any case has the direct optimum at or below the flyby total.
3. [our_error, severity 3, raised by 1] The flyby total depends on how the delta-v is accounted. Important items are TLI, the return circularisation burn, and any correction burns. If the return circularisation is omitted, or aerobraking is assumed, the flyby looks artificially cheap. A bad starting orbit or boundary condition will skew all five cases the same way.
   - Test: Audit the delta-v budgets so that both architectures start and end in identical orbits, specified by a, e, i and RAAN. Recompute the totals and check whether the ordering survives.
4. [determinism, severity 3, raised by 1] Flyby performance depends on epoch, lunar declination and the RAAN geometry. Fixed epochs may favour the flyby case, while other epochs or other optimiser starting guesses may change the result.
   - Test: Rerun each case across a lunar month of departure epochs and several random optimiser initialisations. Report the fraction of epochs in which the flyby beats the direct transfer. The claim fails if that fraction is well below 100%.
5. [routine_unpublished, severity 2, raised by 1] Mission designers routinely do trade studies of lunar-assisted versus direct plane changes, for example for GEO launches from high latitudes, without publishing them. This lowers the novelty of the result.
   - Test: Survey mission design reports and conference papers (AAS/AIAA) for lunar-assist plane-change trades. If routine use is found, the claim adds no new knowledge.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Jah, Potterveld, Rustick & Madler 1999: no identifier
- Choi et al. 2021: no identifier

## Cost
- calls 1, tokens in 1033 out 1686, cost $0.0379 of $1.00 cap
