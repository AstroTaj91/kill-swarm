# Mark 1 test specification and p_hold: p1-elevator-crossing-method-proof (14 Dec 2026)

Written before the brute-force (stepping) counter was written or run. Mark 1 of the card says: a brute-force crossing counter agrees within 5% with an independent analytic count on a planted synthetic population of circular equatorial and inclined orbits. This file fixes the details. They are my operational choices, not Taj's; Taj can veto before the run.

What had been run before this file: the analytic counter only, once, on a 1,200-object sizing population (400 per shell, seed 1, 60 days, corridor 10 km, anchor 37 degrees) to choose population sizes. It gave 297 events (LEO), 42 (MEO), 5 (HIGH) for inclined orbits. The stepping counter did not exist yet.

## Definitions
- Tether: radial line on the equatorial plane from 6,378.137 km to 100,000 km, rotating with Earth at 7.2921159e-5 rad/s, inertial angle L0 + w_E t.
- Corridor: cylinder of radius d = 10 km around the tether line.
- Event: one entry into the corridor (object outside at one step, chord of the next step comes within d). Objects that start inside are not counted for that first pass.
- Orbits: Keplerian two-body, circular. No J2, no drag. Anchor L0 = 37 degrees (main), 250 degrees (robustness).
- Span: 60 days from t = 0.

## Planted population (seed 20261214)
| Shell | Semi-major axis (km) | Inclined objects | Equatorial objects |
|---|---|---|---|
| LEO | 6,800 to 8,400 | 600 | 60 |
| MEO | 10,000 to 35,000 | 3,500 | 200 |
| HIGH | 36,000 to 90,000 | 20,000 | 300 |
| GEO-eq (reported only) | 42,164 x (1 +/- U[0.0005, 0.01]) | 0 | 150 |

Inclined: cos(i) uniform in [-0.94, 0.94] (20 to 160 degrees); RAAN and argument of latitude uniform. Equatorial: half prograde (i = 0), half retrograde (i = 180); random phase.

## Two counters
- Brute force (C, OpenMP): step in time with a per-object step dt = 0.003 / (n + w_E) rad, solve Kepler, rotate to the Earth-fixed frame, count entries by exact closest distance of each step's chord to the tether segment.
- Analytic (Python, written separately): inclined orbits by closed-form equatorial node times, node-to-tether angle, and a local straight-line cross-section test of the minimum distance, |l v_z| / sqrt(v_lat^2 + v_z^2) < d; equatorial orbits by counting integer crossings of the entry phase. Shared conventions (same constants, same frames) are the main risk of agreeing for the wrong reason, and the analytic cross-section is a straight-line approximation.

## Pass marks (all three needed for mark 1 to pass)
- P1a: inclined objects, all shells with at least 200 analytic events pooled: total brute-force count within 5% of the total analytic count, at L0 = 37 degrees.
- P1b: each of the shells LEO, MEO, HIGH that has at least 200 analytic inclined events on its own: within 5% on its own. A shell with fewer than 200 is reported but not scored (decided now, before any brute-force result).
- P1c: equatorial objects, pooled: within 5%.
- P1d: halving the step (0.0015 rad) changes the brute-force total by less than 1%.

Reported but not scored: per-object exact agreement, the L0 = 250 degree run, the GEO-eq group, run times.

## Failure and reruns
- Mark 1 fails if any of P1a to P1d is missed. Under the card, a failed mark 1 is a kill.
- If the first run fails, I may inspect the disagreeing objects and fix a code bug. Every run stays in the record, the first failure is not deleted, and the pass marks are not changed. A second failure is a kill. A fix to the analytic approximation counts as a code fix only if it removes a mathematical error; replacing it with a different approximation to obtain agreement is not allowed.

## p_hold for mark 1 (calibration-coach)
- Reference class: our own method proofs. Passed: M16 (200 of 200), M14 (Shenzhou-15), M23 harness. Failed: M21 known-event test (0 of 4), M22 SPHEREx proofs (both below 80%). That is 3 of 5; shrunk toward the all-mission rate of 4 of 11 (36%) with 3 pseudo-cases, starting odds (3 + 1.09) / (5 + 3) = 0.51. (The 4 of 11 comes from the published hit-rate note; the 5 method proofs are from the project docs, not the calibration log.)
- +0.20: an exact analytic target exists, both counters are mine and run on identical objects, no external data.
- -0.06: shared-convention risk, and the straight-line cross-section approximation at high orbits.
- -0.05: a 5% tolerance is tight on a few hundred events per shell.
- Final p_hold (mark 1 passes as defined) = 0.60. This is separate from the card's 0.30.

AI help: Claude (Anthropic).
