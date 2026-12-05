Simulated critique, not expert opinion.

# C10 (panel)

## Forecast
- p_kill: 0.30
- causes: our_error 0.25, determinism 0.23, prior_art 0.15, identifiability 0.10, routine_unpublished 0.08, statistics 0.07, error_calibration 0.07, other 0.05

## Objections, ranked
1. [determinism, severity 4, raised by 8] Only a single optimiser run is reported. There is no multi-start, seed, grid-resolution or tolerance study. 108.3 m/s may be a local optimum or a grid artifact. Because the DE421 run used the same grid and settings, that artifact would reproduce on both ephemerides.
   - Test: Run at least 50 random starts on DE442, with the survey grid halved, doubled and offset, plus a second optimiser or propagator. Report the distribution of delta-v and altitude. The claim holds only if the best basin stays within 108.3±0.5 m/s and 124±10 km, and the optimum does not sit on a search boundary.
2. [our_error, severity 4, raised by 6] Identical 108.3 m/s on DE421 and DE442 is suspicious. The DE442 kernel may never have been loaded, for example through a stale meta-kernel, a hard-coded path, a cached result or a copied log. In that case the DE442 result is not an independent run. Kernel identity and versions are not recorded.
   - Test: In fresh processes, log the loaded kernel names and checksums (furnsh/kdata) for each run. Difference the body states (Earth, Moon, Sun, others) at the flyby epoch between the two kernels and confirm sub-km but nonzero differences. Rerun the full optimisation on each ephemeris with the cache cleared and report delta-v and altitude to full precision.
   - Citations: 10.3847/1538-3881/abd414
3. [prior_art, severity 3, raised by 8] The Sarin window paper may already report this 2035 optimum, saving and flyby geometry. If so, the result is a restatement and the only novelty is the ephemeris swap. The prior-art search, including other DE442-based studies, is incomplete.
   - Test: Tabulate the Sarin paper's 2035 delta-v and flyby altitude under matched assumptions and compare them with 108.3 m/s and 124 km. Search ADS and arXiv for DE442 combined with this window. A match within tolerance means the result should be reframed as a reproduction.
4. [error_calibration, severity 3, raised by 5] No error budget is given. The ±0.5 m/s and ±10 km figures are tolerances, not propagated uncertainties from solver convergence, integrator tolerance, ephemeris or force-model parameters. A loose solver stop could move the result by more than the tolerance.
   - Test: Report the KKT or gradient residual. Tighten the solver and integrator tolerances by 100x and vary the force-model parameters, then reoptimise. Check whether delta-v or altitude moves by more than 0.5 m/s or 10 km.
5. [identifiability, severity 3, raised by 2] Delta-v may be flat in flyby altitude, or degenerate with launch or arrival date. If so, 124 km is not uniquely identified and the altitude part of the pass test is ill-posed.
   - Test: Map delta-v against altitude, re-optimising the other variables at each altitude. If the region within 0.5 m/s of the minimum spans more than about 10 km, report altitude as a range.
6. [identifiability, severity 2, raised by 4] Agreement between DE421 and DE442 is a near-null test. The result is insensitive to the ephemeris, so the agreement does not confirm the number or distinguish the full model from reduced models, for example ones without minor-body perturbations.
   - Test: Perturb the Earth and Moon states by 1 km and 10 km, and separately ablate the asteroid perturbations. Reoptimise and check the sensitivity of delta-v and altitude against the tolerances.
7. [routine_unpublished, severity 2, raised by 3] Full-model optimisation on a current JPL ephemeris via SPICE is routine mission-design practice. A single optimum number is a work product, not a discovery.
   - Test: Survey mission-design practitioners or the literature on whether this workflow and output are routine and unpublished. If they are, reframe the claim as a validation or example.
8. [statistics, severity 2, raised by 2] The result rests on a single configuration. Stability across the 2035 window, and the global minimality of the optimum over neighbouring dates, are not shown.
   - Test: Optimise over departure dates ±5 days in 1-day steps. Confirm smooth variation and that the claimed point is the window minimum.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 20764 out 17759, cost $0.0919 of $1.00 cap
