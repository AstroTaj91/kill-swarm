# Amendment A1 to p1-elevator-crossing-method-proof (13 Dec 2026)

Written before any run, data pull or SciX/Scholar search for this card. Approved by Taj Sarin, 13 Dec 2026. The card file is not edited; this amendment is appended.

Reason: from reasoning only (not a result), a tether fixed to the rotating Earth sweeps every longitude, so crossing counts for LEO and MEO objects probably do not depend on anchor longitude. Longitude should matter near GEO, where objects sit at fixed longitudes. The claim is therefore tested in two parts.

## Added pass mark 4 (GEO band)
Define the GEO band as objects with a semi-major axis within 300 km of the geostationary radius (42,164 km) and inclination below 15 degrees. In this band, the number of objects whose longitude at the tether crossing altitude falls within the tether's keep-out width, counted per anchor longitude on a 1-degree grid, varies across longitude by more than 3 times the snapshot and propagation spread. Mark 3 is now tested on the non-GEO objects (all other shells) separately from mark 4.

## Outcome reading, fixed in advance
- Mark 4 passes and mark 3 fails on non-GEO: the claim narrows to "anchor longitude matters only in the GEO band". This counts as held, narrowed.
- Both fail: killed under K2.
- Mark 3 passes on non-GEO: unexpected, re-check the method proof before believing it.
- Mark 4 fails: killed for the GEO claim.

## Unchanged
Method proof marks 1 and 2, kill criteria K1 to K4, p_hold 0.30 (set before this amendment; not re-set). Geometric crossings only, called possible; no collision probability. AI help: Claude (Anthropic).
