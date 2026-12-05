Simulated critique, not expert opinion.

# C06 (panel)

## Forecast
- p_kill: 0.65
- causes: prior_art 0.50, routine_unpublished 0.13, our_error 0.12, identifiability 0.07, statistics 0.05, determinism 0.05, error_calibration 0.04, other 0.04

## Objections, ranked
1. [prior_art, severity 5, raised by 8] The novelty rests on an ADS/arXiv-only search with no specific references, query strings or date range. Lunar gravity-assist and Earth-Moon departure trajectories for interplanetary and Mars launches are a known technique class, studied since at least the JPL mission-design era. Much of that work sits in AIAA/AAS/IAC proceedings, NTRS and agency reports that ADS and arXiv index poorly. 'No equivalent prior result exists' is therefore unsupported, and the 2035 case is likely at most a specific instance of a known technique.
   - Test: Run a documented search with fixed strings ('lunar gravity assist', 'lunar swingby', 'Earth-Moon gravity assist', 'Mars departure', 'C3 reduction'). Cover ADS, Scopus/WoS, Google Scholar, NTRS, AIAA/AAS/IAC proceedings and theses, and chase citations backward and forward from the closest hits. The claim fails if any prior work reports a pre-Mars-departure lunar flyby with a quantified delta-v or C3 saving.
   - Citations: Belbruno E., Miller J., 'Sun-perturbed Earth-to-Moon transfers with ballistic capture', J. Guidance, Control, and Dynamics, 1993; Sergeyevsky A.B., Snyder G.C., Cunniff R.A., 'Interplanetary Mission Design Handbook', JPL Publication 82-43, 1983
2. [our_error, severity 4, raised by 5] The headline figures may be inconsistent or tied to an unstated reference. A 108.3 m/s delta-v saving does not obviously correspond to a 24% reduction in launch energy (C3 = v_inf^2). The two numbers may refer to different quantities: parking-orbit delta-v, C3, or total mission delta-v.
   - Test: From the same saved trajectory, report v_inf, C3, parking-orbit departure delta-v and total delta-v for the baseline and flyby cases. Verify that 24% equals (C3_base - C3_flyby)/C3_base and that the 108.3 m/s figure uses the same reference. Correct the claim on any mismatch.
3. [routine_unpublished, severity 3, raised by 4] Mission designers routinely screen Earth-Moon flyby options for interplanetary departures without publishing them. If so, the result is a routine computation rather than a discovery.
   - Test: Check mission-design reports, GMAT/Copernicus example scripts and trajectory-group practice for Mars departure studies that include a lunar flyby option. If the option is standard, reframe the claim as a 2035 case study.
4. [identifiability, severity 3, raised by 4] The saving may not be attributable to the flyby. The no-flyby baseline may be suboptimal, or it may have different free parameters, epochs or constraints, and the comparison may not include the cost of the extra Earth-Moon leg.
   - Test: Re-optimise the direct departure over the same 2035 window with the same constraints, free launch date and free coast, using many starts. Also run a control with the flyby node disabled. The saving should persist against the optimised baseline.
5. [statistics, severity 3, raised by 4] 'Similar savings found for other windows' gives no table, no count of windows and no spread. Windows may have been selected after the 2035 result was known, and the headline value may be a selected maximum.
   - Test: Pre-specify every Earth-Mars window from 2031 to 2040 and run the same optimisation on each. Report the full table, including failures, with savings and their spread across multi-start runs.
6. [determinism, severity 2, raised by 7] The result may depend on the initial guess, the optimiser or solver settings, or on GMAT as a single tool. The 108.3 m/s figure may be a local optimum rather than a robust value.
   - Test: Run at least 20 random starts with at least two independent optimisers or propagators. The saving should be reproduced within a stated tolerance and should not change sign.
7. [error_calibration, severity 2, raised by 6] DE421 is an older ephemeris, and the lunar gravity and force-model choices are unspecified. The flyby geometry is sensitive to lunar position, so the saving could shift by tens of m/s under a different model.
   - Test: Rerun with DE440/DE441 and with point-mass versus higher-degree lunar gravity fields. Run a Monte Carlo over the lunar state uncertainty, and report the change in savings and flyby geometry.
8. [other, severity 2, raised by 2] The novelty test is not operationalised: what counts as an 'equivalent' result is undefined. Savings that recur across windows also suggest a generic property of the method, which undercuts the 2035-specific framing.
   - Test: Define the equivalence criterion before searching, for example any prior lunar-flyby Mars departure with a quantified saving. Report a binary find or no-find against that criterion, and drop the 2035-specific wording if savings are similar across windows.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Belbruno E., Miller J., 'Sun-perturbed Earth-to-Moon transfers with ballistic capture', J. Guidance, Control, and Dynamics, 1993: no identifier
- Sergeyevsky A.B., Snyder G.C., Cunniff R.A., 'Interplanetary Mission Design Handbook', JPL Publication 82-43, 1983: no identifier

## Cost
- calls 9, tokens in 21527 out 20571, cost $0.1014 of $1.00 cap
