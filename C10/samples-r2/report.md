Simulated critique, not expert opinion.

# C10 (samples)

## Forecast
- p_kill: 0.25
- causes: our_error 0.30, determinism 0.28, prior_art 0.12, identifiability 0.10, error_calibration 0.07, statistics 0.05, other 0.05, routine_unpublished 0.03

## Objections, ranked
1. [determinism, severity 4, raised by 8] The value comes from a single optimizer run on a fixed grid of a nonconvex problem. It may be a local optimum, or it may depend on the initial guess, tolerances, seed, grid resolution or software version. The 0.5 m/s band is tight for this.
   - Test: Run at least 20-50 randomised multi-start optimisations on DE442 with two solver tolerances and two grid resolutions, in a locked software environment. Claim holds if the best and typical solutions lie within 0.5 m/s of 108.3 m/s and within 10 km of 124 km, reached from a substantial fraction of starts, with no better optimum found.
2. [our_error, severity 4, raised by 7] DE421 and DE442 give an identical 108.3 m/s, which is suspicious. The DE442 kernel may never have been loaded (stale meta-kernel, hard-coded path, silent fallback or cached result), so the 'DE442' number may really be a DE421 number. Inconsistent SPICE kernel sets, LSK or toolkit versions between runs could also break the like-for-like comparison.
   - Test: Log the loaded SPK filenames and checksums (furnsh/ktotal) for each run. Confirm that Earth and Moon states at 2035 epochs differ between the kernels at the expected sub-km level. Rerun with the kernel path deliberately wrong and confirm the run fails. Perturb the DE442 Earth state by 1 km and confirm the output moves. Compare fresh-process DE421 and DE442 optima to more digits; claim fails if the ephemeris input is shown to be unused.
   - Citations: 10.3847/1538-3881/abd414
3. [identifiability, severity 3, raised by 6] A sub-km Earth/Moon difference does not bound the effect on the 2035 optimum. Planetary, asteroid and mass-parameter changes between DE421 and DE442 can shift the transfer and flyby geometry. The flyby altitude may move along a flat cost direction even while the delta-v stays fixed.
   - Test: Propagate the same optimal trajectory under DE421 and DE442 with fixed controls, then re-optimised. Report the delta-v change and closest-approach altitude change. Also compare Mars, Jupiter and major asteroid states over 2035. Claim survives if the changes are well within 0.5 m/s and 10 km.
4. [prior_art, severity 2, raised by 7] The 108.3 m/s saving and 124 km flyby may already be reported in, or derivable from, the cited Sarin window paper or other 2035 window literature, so novelty is unverified.
   - Test: Extract the 2035 delta-v and flyby altitude from the Sarin window paper's tables under matched model assumptions. Claim is not new if a published value matches within 0.5 m/s with the same geometry.
5. [error_calibration, severity 2, raised by 3] No uncertainty is attached to 108.3 m/s. The 0.5 m/s and 10 km pass bands are asserted rather than derived from model sensitivity to integrator tolerance, perturber set or time conversion.
   - Test: Vary integrator tolerance, perturber set, ephemeris choice and time conversion one at a time. Report the delta-v and altitude spread and check that it is smaller than the stated tolerances.
6. [statistics, severity 2, raised by 2] The survey grid may be too coarse to resolve flyby altitude to 10 km, so 124 km may reflect discretisation rather than the true optimum.
   - Test: Halve the survey grid spacing and rerun the survey and refinement. Check whether the delta-v or altitude moves beyond the stated tolerances.
7. [identifiability, severity 2, raised by 1] The DE421 agreement is a rerun of the same command and model, not an independent check of the optimum's correctness.
   - Test: Solve the same DE442 problem with an independent trajectory optimiser. Passes if it finds a delta-v within 0.5 m/s and the same flyby geometry.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 10, tokens in 19735 out 15546, cost $0.0805 of $1.00 cap
