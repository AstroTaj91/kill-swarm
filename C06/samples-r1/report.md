Simulated critique, not expert opinion.

# C06 (samples)

## Forecast
- p_kill: 0.68
- causes: prior_art 0.58, our_error 0.12, routine_unpublished 0.08, identifiability 0.06, other 0.06, determinism 0.04, statistics 0.03, error_calibration 0.03

## Objections, ranked
1. [prior_art, severity 5, raised by 8] Lunar gravity assists for Earth departure and interplanetary transfers, including Mars-bound trajectories, are an established topic. A 2035 lunar-flyby-before-Mars-departure is a specific instance of a known class. The card's own prior-work entry ('Lunar gravity assist departure literature') concedes the existence of this literature, so the novelty claim very likely fails.
   - Test: Run a systematic search of Scopus/Web of Science, Google Scholar, AIAA/AAS/IAF conference proceedings, NTRS, JPL/ESA reports, JGCD, Acta Astronautica and CMDA. Use 'lunar gravity assist' or 'lunar flyby' combined with 'Mars departure', 'Mars transfer', 'C3' or 'launch energy'. Any paper reporting a lunar flyby before Mars departure with comparable savings for a Mars window kills the claim.
2. [our_error, severity 4, raised by 8] The 24% launch-energy saving does not match a 108.3 m/s delta-v reduction. For a Mars v-infinity of about 3.5 to 4 km/s, a 0.108 km/s change alters C3 by only about 5 to 7%. Either the baseline and energy metric are undefined or mixed, or the figure is wrong.
   - Test: Recompute baseline and flyby C3 and v-infinity in GMAT with DE421 for the same epoch and parking orbit. Check whether (C3_base - C3_flyby)/C3_base is about 24% and whether 108.3 m/s is the departure delta-v difference. Correct the claim if not.
3. [prior_art, severity 4, raised by 4] The literature search is limited to ADS and arXiv. These index mission-design conference papers, agency reports and theses poorly, so the search is too weak to support a 'no equivalent prior result' pass.
   - Test: Repeat the search across the wider databases and record the exact query strings, dates and hit counts. Restate the claim as 'not found in ADS/arXiv' unless the broader search is also negative.
4. [other, severity 3, raised by 4] The measurable 'no equivalent prior result exists' is not operationalised. 'Equivalent' is undefined, so the claim can be reframed to pass or fail, and absence from searched databases does not establish absence from the field.
   - Test: Pre-register a definition of 'equivalent': same body sequence, same window, same energy metric and a saving within a stated tolerance. Pre-register the search protocol as well. Apply both to all candidate hits and report which ones match.
5. [determinism, severity 2, raised by 8] The optimised saving may depend on initial guesses, optimiser settings, flyby-altitude bounds or ephemeris version (DE421 versus DE440). 'Similar savings for other windows' is also asserted without a table and may be cherry-picked.
   - Test: Run at least 50 to 100 random starts per window for 2033 to 2037, with two altitude bounds, DE421 and DE440, and two optimisers. Report the spread of optimal delta-v and the fraction of windows showing a saving.
6. [routine_unpublished, severity 2, raised by 4] Mission designers may routinely evaluate lunar-flyby departure options in trade studies without publishing them, which would make the idea standard practice rather than new.
   - Test: Ask JPL, ESA or industry trajectory groups, and review past Mars campaign mission-design documents, to see whether lunar-flyby departure is a standard trade case.
7. [identifiability, severity 2, raised by 3] The saving is not clearly attributed to the lunar flyby itself. It could come from a different baseline, a relaxed constraint or extra degrees of freedom in the flyby case.
   - Test: Compare against a no-flyby optimum with identical constraints and degrees of freedom. Also run the flyby geometry with lunar gravity switched off; the saving should vanish.
8. [our_error, severity 2, raised by 2] Model setup errors could produce a spurious saving: frame or time-scale mismatches between DE421 and GMAT, an unstated force model, or wrong flyby constraints.
   - Test: Publish the GMAT script, validate it against a benchmark trajectory, and reproduce the result with an independent propagator. The saving should change by less than a stated threshold.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 19436 out 16896, cost $0.0895 of $1.00 cap
