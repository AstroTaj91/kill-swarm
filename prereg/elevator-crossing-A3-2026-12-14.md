# Amendment A3 to p1-elevator-crossing-method-proof (14 Dec 2026)

Written before any real-object propagation or crossing count. Requested by Taj Sarin, 14 Dec 2026 ("Write amendment Alpha 3, A3"). The card file is not edited. A3 covers MARK 2 ONLY. Marks 3 and 4 (a year of anchor-longitude counts) need their own amendment (A4): a single SGP4 element set is not trusted for a year, and that choice is left open on purpose.

## What I have and have not seen of the catalogue
Seen: the header and counts of the snapshot (19,610 rows; 18,815 LEO, 210 MEO, 540 in the GEO belt by the file's own tags) and two example rows. Not done: no propagation, no distance to any tether, no crossing count, no rate. This is written blind to the result.

## Correction to A2 (arithmetic, stated before any run)
A2 gives the rule "within a factor of 3" and then lists bands. The 10 km band in A2 ("0.097 to 0.39") has a slip: 0.29 / 3 = 0.097 and 0.29 x 3 = 0.87. The rule governs; the bands are derived from it:
- within 5 km: per-object rate between 0.043 and 0.39 (target 0.13)
- within 10 km: per-object rate between 0.097 and 0.87 (target 0.29)
Both must hold. This widens the 10 km upper limit from 0.39 to 0.87. It is made before any run and is Taj's to reject; if he rejects it, the A2 bands stand as printed.

## Data
- Catalogue: repo AstroTaj91/orbital-traffic-control, commit 8938a4b, file public/data/gp.json. Source field "CelesTrak GP", fetchedAt 2026-12-09T21:10:39Z, 19,610 rows. The file's sha256 is recorded in the results README at run time.
- Row fields: NORAD id, name, epoch (UTC, ISO), mean motion (rev/day), eccentricity, inclination, node, argument of perigee, mean anomaly (degrees), BSTAR, two zero placeholders (ndot, nddot, not used by SGP4), layer tag, type tag. Elements are rounded as stored by the OTC app (angles to 4 decimals, about 0.01 km at LEO radius). Rounding is accepted.
- K4: CelesTrak's usage page states no formal licence terms and no limit on derived results. Not triggered. CelesTrak is credited in any paper. No new download from CelesTrak is made.

## Method
1. Propagator: Python sgp4 2.27, WGS72 constants, default mode, each object from its own epoch. Mean motion converted from rev/day to rad/min as the Kozai value. An object for which SGP4 returns an error inside the window is dropped from that run, listed by id, and counted. Dropped objects stay in the denominator.
2. Frame: TEME to Earth-fixed by one rotation about the z axis by GMST at each time. No polar motion, no nutation, no light-time.
3. Tether (from A2): equatorial, radial, at Earth-fixed longitude L, from radius 18,626 km to 65,626 km (42,126 km plus or minus 23,500 km), fixed in the Earth-fixed frame (24 h, co-rotating). Distance is the 3D distance from the object to the centre line segment. The 30 m diameter is not subtracted.
4. Window: starts 2026-12-09T21:10:39Z (the snapshot fetch time), 30.0 days.
5. Longitude grid: L = 0, 10, ..., 350 degrees (36 values), as A2.
6. Prefilter (rigorous, cheap): an object is skipped, counted as zero close approaches and kept in the denominator, only if its Keplerian apogee radius is below 18,526 km or its perigee radius is above 65,726 km (100 km margin). No filter on inclination. Number skipped is reported.
7. Sampling and counting: positions every 10 s. A sample k is a candidate if its distance is a local minimum of the sampled sequence and below 200 km. Each candidate is refined by golden-section search between its neighbours to 0.05 s. One close approach is one refined local minimum below the threshold (5 km or 10 km); a minimum on the first or last sample is not counted. One object can contribute several close approaches.
8. Step gate (computed on counts only, before the rate is compared with any target): rerun all prefiltered objects at 5 s sampling for the median longitude. If the 10 km total differs from the 10 s run by more than 2%, the gate fails and the sampling is fixed (a documented change, with both runs kept) before the rate is read against the targets.
9. Rates: primary denominator is ALL 19,610 rows in the snapshot, because Alpha's per-object rate is counts divided by their whole catalogue of about 8,200 (A2). Statistic per threshold: median over the 36 longitudes of (total close approaches / 19,610). Minimum and maximum over longitude also reported.

## Pass mark for mark 2 (A2 as corrected above)
PASS only if the 5 km median rate is in [0.043, 0.39] AND the 10 km median rate is in [0.097, 0.87]. Anything else is FAIL, reported as a fail, not void. No redefinition after the run.

## Reported only (not scored, not used to rescue a fail)
- Rates with the denominator set to objects that pass the prefilter.
- Counts split by the file's layer and type tags (for example Starlink, debris, GEO belt), to show whether the catalogue mix explains any miss.
- A 7-day run scaled by 30/7, to mimic Alpha's 1-day and 7-day scaling.
- Dropped and skipped object counts.

## Failure rule
A code bug may be fixed and the run repeated once, with every run kept in the record. A second failure, or any change made to move a number toward the target, ends mark 2 as FAIL. SGP4 over 30 days from an old epoch is a known weakness; it is disclosed and accepted for an order-of-magnitude check (the pass window spans a factor of 9).

## p_hold for mark 2 (calibration-coach, set before the run)
- Reference class: own method proofs, 3 held (M16, M14, M23) of 5, shrunk toward the project rate with 3 pseudo-cases: 0.51 (as for mark 1 on 14 Dec).
- Adjustments: the target comes from a 2002 table whose own formula did not reproduce, and Alpha's counting rule is unstated (-0.07); the 2026 catalogue is 57 percent Starlink in LEO, which can inflate the denominator against a 2001 catalogue (-0.05); a wide window, a factor of 9 end to end (+0.08).
- Final p_hold = 0.47. "Held" means the mark 2 pass rule above is met. Resolved prospective claims: about 10 of 20 needed for a score. No skill claim.

## Unchanged
Marks 1 (held 14 Dec, commit da46b12), 3 and 4 (as amended by A1), kill criteria K1 to K4, card p_hold 0.30. Geometric crossings only, called possible; no collision probability. AI help: Claude (Anthropic).
