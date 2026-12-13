# Elevator card, mark 2 (A3 run) - 14 Dec 2026

RESULT: FAIL under the pre-registered rule (A3). Not void.

Snapshot: OTC repo commit 8938a4b, gp.json, CelesTrak GP fetched 2026-12-09T21:10:39Z, 19,610 rows, sha256 f9bb0e19c131083ae8be75e7586c4317c38a94ae64f89a55214c5a7750aa213c.
Run: A3 spec, 10 s sampling, 36 longitudes, 749 objects passed the prefilter, 0 dropped by SGP4 error.

Statistic (median over longitudes of total / 19,610):
- 5 km: 0.00015 (pass band 0.043 to 0.39)
- 10 km: 0.00041 (pass band 0.097 to 0.87)
Best single longitude: 10 km rate 0.0020. Every longitude is about 50 times or more below the band floor, the median about 240 times.

Step gate (A3): as run, 10 km total at 60 deg was 8 at 10 s and 10 at 5 s (25%, limit 2%): FAILED as written.
Diagnosis: the two extra 5 s events are repeats of one encounter each (object 9247, 2.35 km and 2.44 km, minima 12 s apart on a very flat distance curve). The A3 counting rule did not say how to treat repeats.
Fix (made after seeing the diagnosis, applied identically to both runs, disclosed): merge minima of one object at one longitude within 60 s, keep the smallest. After the merge: 10 s = 8, 5 s = 8 at 10 km; 6 and 6 at 5 km. Gate passes. The merge lowers the main-run totals (455 events to 361); the raw numbers are kept in mark2_summary.json. The FAIL does not depend on it.
A 2 s run at 60 deg was also started for the record (tag gate2_L60); it is not part of the verdict.

Process slip: the per-longitude totals were printed and commented on before the gate result was in. A3 said the gate comes first. The verdict does not depend on the order.

Post-hoc, hypothesis only, NOT tested: Alpha 2002's 2,410 hits cannot come from about 750 reachable objects on a radial line fixed in the Earth frame. Their geometry or counting rule probably differs. Any alternative geometry is exploratory and cannot rescue mark 2.

Consequence: the card is not "held" by its own definition (needs mark 1 and mark 2 both). This is not K3. Whether to close, pivot or explore is Taj's decision.
Large npz files are not committed (kept in the work folder).

## Exploratory follow-up (post-hoc, NOT part of mark 2, cannot change the FAIL)
Hypothesis chosen after seeing the target and the failure: Alpha's "non-rotating" tether is held fixed in inertial space instead of turning with Earth.
Run: same 749 objects and A3 settings except the tether line fixed in the inertial (TEME) frame at one orientation (angle 0), 30 days, 10 s, 60 s merge of repeats. Script: mark2_run_inertial_EXPLORATORY.py.
Result: 4,802 close approaches within 10 km (rate 0.245 per row) and 3,160 within 5 km (0.161), from 242 objects. Alpha Table 2 (Tether 3): 0.29 and 0.13.
Reading: within about 25% of Alpha on both, on one orientation, one hypothesis tried. This is a coincidence-or-clue, T0/T1 at most, and it was found with the target in view. Alpha's own description (24 h period, gravity-gradient) could also mean an Earth-co-rotating line, so it is not established that Alpha held the line inertially. Needs Alpha's method text, other orientations and a second propagator before any claim.
