# Interim evidence for p1-m14-coverage-census (NOT resolved)

Run 8 Dec 2026 by a Sonnet census agent; lead spot-checked the qualifying counts from coverage_census.csv.
- Strict reading (official location retrieved as coordinates or a named place from Aerospace): 7 qualifying events (pass mark 10).
- 54 more events pass mass and stations at GCAT's coordinates, but their official location (Space-Track TIP) could not be loaded without a login.
- Under the house rule "a run that could not load its inputs is VOID, never FAIL", the census is INCOMPLETE, not killed. It is settled by a Space-Track TIP pull for the 54 Tier-B events plus the 140 events with no GCAT coordinates.
- R3: waveform requests show station metadata overstates usable data (e.g. Cabo San Lucas 1 of 14 nearest stations returned data).

## Final result (8 Dec 2026): SURVIVED
Official post-event locations were pulled from Space-Track TIP messages (Taj's account, 8 Dec ~03:50 UTC) for 174 of the 198 open candidates (155 have a final message, NEXT_REPORT 0). Counting stations within 500 km of each final TIP location at its decay time, by the card's rules unchanged: **60 events qualify** (plus the 7 strict Aerospace-located events from the first pass). Pass mark 10 -> claim holds.
- tip_recount_derived.csv holds only derived values (station counts, flags, decay date). Raw TIP messages (times, coordinates) are NOT committed, to respect Space-Track's terms on redistribution; they are kept privately.
- Caveat (R3): station counts are metadata-based upper bounds; waveform checks earlier showed real availability is lower. With 60 events, many at hundreds of stations, the pass does not hinge on this.
- Side note (T1, not part of the test): Shenzhou-15's final TIP puts its reentry about 6 minutes before, and thousands of km up-track of, the southern California sonic booms that Fernando & Charalambous recorded; its final location has 0 open stations within 500 km. The card's "official location" rule therefore drops events where the official location itself is wrong, a selection bias for the audit.
