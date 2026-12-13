# p1-elevator-crossing-method-proof, mark 1 result (14 Dec 2026)

Label: T0 method proof of the counting code. No discovery, no catalogue data, no collision probability. AI help: Claude (Anthropic). Pre-registration: prereg/elevator-crossing-mark1-spec-2026-12-14.md (commit d0c0dbe) and prereg/elevator-crossing-A2-2026-12-14.md.

## Result: mark 1 MET on every pre-registered pass mark
Planted circular population (seed 20261214, 24,810 objects), 60 days, corridor 10 km, tether 6,378 to 100,000 km, anchor 37 degrees.

| Group | Stepping counter | Analytic count |
|---|---|---|
| Inclined, all shells | 1,087 | 1,087 |
| LEO inclined (528 events) | 528 | 528 |
| MEO inclined (354) | 354 | 354 |
| HIGH inclined (205) | 205 | 205 |
| Equatorial, pooled | 113,767 | 113,767 |

- P1a, P1b, P1c: difference 0.0% (limit 5%). All three shells reached the 200-event bar, HIGH only just (205).
- P1d: halving the step (0.0015 rad) changed no count at all (0.0%, limit 1%).
- Not scored: every one of the 24,810 objects matched exactly in all three runs; second anchor (250 degrees) also exact (inclined 1,113 and 1,113, equatorial 113,815 and 113,815); near-GEO equatorial group 8,215 and 8,215.
- Run time: about 110 s per pass on 2 cores.

## What had been run before, and what happened after
- Before the spec: the analytic counter alone, once, on a 1,200-object sizing population (297, 42, 5 events) to set sizes.
- After the spec, before the registered run: one development smoke test of both counters (seed 999, 5 days, 990 objects; both gave the same counts for every object). It was not the registered run and moved no pass mark.
- Post-hoc, not a pass mark: for the 710 equatorial objects the stepping count differs from the plain synodic expectation |s n - w_E| T / 2 pi by at most 0.96, as it should (within 1).

## What this does and does not show
- It shows the stepping counter (Kepler, frame rotation, closest-distance of each step to the tether segment) and the closed-form node counter agree. That rules out step-skipping, double counting and distance-calculation bugs.
- Exact agreement on all objects is a reason for care, not a medal. Both counters use my constants and frame conventions (tether rotating at 7.2921159e-5 rad/s, Earth-fixed x axis along the tether). A mistake common to both would not show. The follow-up check is a second tool (GMAT or an independent propagator) on a few objects, at loop step 8.
- Keplerian circular orbits only: no J2, drag, eccentricity or real catalogue. Mark 3 (anchor-longitude spread on the catalogue) and mark 4 (GEO band) still need the 9 Dec snapshot, whose source and licence are unconfirmed and which is not in this workspace.
- Marks 2, 3 and 4 are not run.

Files: elev_analytic.py (analytic counter), planted.py (population generator), elev_step.c (stepping counter; gcc -O3 -march=native -fopenmp), mark1_results.json (all numbers above). The per-object counts file (2.3 MB) is not committed.
