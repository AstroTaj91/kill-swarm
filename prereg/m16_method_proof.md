# Mission 16: method proof and reporting rules (written 8 Dec 2026, before any bolide was matched to any Space-Track record)

The card (p1-m16-glm-contamination, c6734d0) names the Artemis II capsule as the method proof "if it is in the catalogue or GLM L2 data". It is not in the catalogue (0 events, 10 Apr 2026 23:00 to 11 Apr 01:00 UTC). This note fixes the replacement before any match is run. The card's pass mark is unchanged.

## Injection method proof (must pass before the census result is read)
- Draw 200 final-TIP objects at random (seed 20261208) among those whose last element set propagates with SGP4 at the TIP epoch.
- For each, place one synthetic event at a time drawn uniformly within the matching window (TIP epoch ± max(WINDOW, 15) min), at the SGP4 ground-track point for that time, displaced by a random distance of 0 to 250 km in a random direction.
- Pass: at least 95% of the 200 synthetic events are matched to their own object; and the same 200 events shifted by +7 days match their own object in at most 5%.
- Report the recovery rate, the shifted false-match rate, and the count of unpropagable objects.

## Reported alongside the census (information only; the card's pass mark is unchanged)
- Control counts for all 20 shifts (mean, spread) and the Poisson probability of the observed count given the control mean.
- Reruns with 150 km and 500 km buffers.
- For each match: object name and type, time offset from the TIP epoch, distance to the track, GLM event duration and detecting satellite(s).
- Matched event ids and NORAD ids, catalogue download time and code. Space-Track records stay private.
