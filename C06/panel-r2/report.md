Simulated critique, not expert opinion.

# C06 (panel)

## Forecast
- p_kill: 0.60
- causes: prior_art 0.52, routine_unpublished 0.13, our_error 0.10, identifiability 0.07, other 0.06, statistics 0.05, determinism 0.05, error_calibration 0.02

## Objections, ranked
1. [prior_art, severity 5, raised by 8] The literature search covers only ADS and arXiv. Lunar gravity-assist and lunar-swingby Earth departures, including Mars-bound cases, are long studied in AIAA/AAS/IAC proceedings, journals such as JGCD, JSR and Acta Astronautica, and NASA/ESA/JPL technical reports. Those venues are poorly indexed in the two databases searched. The card's own prior_work list names this literature, so the pass criterion 'no equivalent prior result exists' is very unlikely to hold.
   - Test: Run a documented search of Scopus/Web of Science, AIAA ARC, the IAC archive, NTRS, ESA/JPL reports and Google Scholar. Use terms such as 'lunar swingby Mars departure', 'lunar gravity assist C3 reduction' and 'Earth-Moon-Mars transfer', and record the query strings and date range. Any prior study that quantifies a lunar-flyby departure saving for a Mars window falsifies the claim.
   - Citations: Belbruno, E., Fly Me to the Moon, Princeton University Press, 2007
2. [our_error, severity 4, raised by 4] The two headline figures do not reconcile. A 108.3 m/s delta-v saving is presented as about 24% less launch energy, but C3 is v_inf squared and is not linear in delta-v. The baseline and the energy metric are not defined, so the 24% figure may be a bookkeeping error.
   - Test: Recompute v_inf and C3 for the direct and flyby cases at the same DE421 epoch and state the formula used. Confirm that 108.3 m/s and 24% follow from the same reference. If they do not, the figure is an error.
3. [identifiability, severity 4, raised by 4] The saving may come from a weak or mismatched baseline rather than from the flyby. The direct case may not be optimised over departure date, parking orbit or asymptote, or may use different constraints. The data cannot separate 'the flyby helps' from 'the baseline is suboptimal'.
   - Test: Fully optimise the direct departure with the same free variables, constraints, ephemeris and force model as the flyby case. Attribute the saving to the flyby only if it persists against this matched baseline.
4. [statistics, severity 3, raised by 7] 'Similar savings for other windows' comes with no list of windows, no distribution and no uncertainty. The 2035 window may have been selected from many, and results from one optimiser are correlated rather than independent confirmation.
   - Test: Pre-define the set of windows (e.g. all Mars windows 2033-2037) and report the saving for each, including small or negative ones. Compare each against the spread from optimiser restarts.
5. [determinism, severity 3, raised by 6] The optimisation is multimodal and was run in a single tool with no multistart or cross-tool check. The 108.3 m/s may be a local optimum that depends on the initial guess, solver settings, tolerances or GMAT version.
   - Test: Run at least 100 randomised starts in GMAT and repeat in an independent second optimiser. Report the spread of the best saving. If it varies beyond a few m/s, the figure does not hold as stated.
6. [routine_unpublished, severity 3, raised by 5] Lunar-flyby departure options are a standard branch in professional Mars window trade studies and are available in tools such as GMAT, STK and Copernicus. The result may therefore be a routine, unpublished product of standard practice.
   - Test: Survey trajectory-design groups (JPL, ESOC, GMAT developers) and check the tool option sets and tutorials for lunar-swingby options in Mars window searches. If such options are standard, reframe the result as a worked example.
7. [determinism, severity 2, raised by 5] DE421 is superseded by DE440/DE441. Lunar ephemeris differences could shift the flyby geometry and the saving, so the result may depend on the ephemeris version.
   - Test: Repeat the 2035 optimisation with DE440/DE441 and compare the saving and flyby epoch against a tolerance set in advance (e.g. 5%).
8. [other, severity 2, raised by 3] The pass criterion 'no equivalent prior result' does not define what counts as equivalent, so the claim is not falsifiable as written.
   - Test: Restate the claim with an explicit window, baseline, saving tolerance, mechanism and ephemeris. Apply that criterion to each prior-art hit in a table.
9. [error_calibration, severity 2, raised by 1] The point values have no uncertainty or sensitivity analysis over launch date, ephemeris or settings.
   - Test: Sweep launch dates over ±15 days and apply ephemeris and settings perturbations. Report the saving with an interval.
10. [our_error, severity 2, raised by 1] There is no independent validation of the flyby implementation. A wrong lunar GM, sign error or unit error would produce a spurious saving.
   - Test: Check the flyby leg against a patched-conic turning-angle estimate or a published benchmark, and confirm energy conservation within the sphere of influence.

## Vague objections (no concrete test, not ranked)
None.

## Unverified citations
- Belbruno, E., Fly Me to the Moon, Princeton University Press, 2007: no identifier

## Cost
- calls 9, tokens in 22345 out 21379, cost $0.1074 of $1.00 cap
