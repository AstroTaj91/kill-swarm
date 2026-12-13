# Amendment A2 to p1-elevator-crossing-method-proof (14 Dec 2026)

Written before any run of the crossing counters. Approved by Taj Sarin, 14 Dec 2026 ("commit amendment A2 to the Kill Swarm repo"). The card file is not edited; this amendment is appended after A1.

## Why
Mark 2 of the card asked that our whole-tether crossing rate match a published ISEC 2010 or Alpha Technology 2002 rate within a factor of 3, "void if their inputs cannot be matched". The Alpha Technology 2002 report (NASA NTRS 20020033946) was read on 14 Dec 2026 (Tables 1 and 2, page 4 of 9, read by eye in a PDF viewer; not downloaded). Its inputs can be matched, so mark 2 is now made concrete. Their printed theory figure ("94 per month") and printed formula do not reproduce and are NOT the target.

## Mark 2, as now defined
Target: Alpha Table 2, Tether 3 (length 47,000 km, diameter 30 m, centre of gravity 35,748 km altitude, 24 h period, 0 degree inclination), debris about 8,200 objects of radar-tracked size (over about 10 cm), close approaches in 30 days:

| Miss distance | Close approaches in 30 days | Per object per 30 days |
|---|---|---|
| within 5 km | 1,078 | 0.13 |
| within 10 km | 2,410 | 0.29 |

(About 8,200 objects per catalogue is their stated size; the per-object rates are my division, not theirs.)

Mark 2 passes if, on their geometry (a non-rotating gravity-gradient line, 47,000 km long, centred at radius 6,378 + 35,748 = 42,126 km on the equator, 24 h period), our counter gives a per-object rate within a factor of 3 of BOTH 0.13 (within 5 km) and 0.29 (within 10 km) per object per 30 days. Both together mean a rate between 0.097 and 0.39 at 10 km and between 0.043 and 0.39 at 5 km.

- If either is outside a factor of 3, mark 2 FAILS (it is not void).
- Counting rule (Alpha does not state theirs): one close approach is one local minimum of the object-to-tether-line distance (tether treated as the finite 47,000 km segment) that falls below the threshold. One object can contribute several per 30 days.
- Alpha does not give the tether's longitude. Run on a 10-degree longitude grid (36 values) and take the MEDIAN rate across longitudes. Also report the minimum and maximum.
- Catalogue: the OTC gp.json snapshot (19,610 objects, fetched 9 Dec 2026), propagated with the same method as the main run. It is about 2.4 times larger than Alpha's and has more LEO objects, so this is an order-of-magnitude check per object, not a reproduction of their counts. Before the run, the snapshot's source and licence must be confirmed (open item on the card). If the snapshot cannot be re-fetched or its terms block publishing derived counts, mark 2 is NOT RUN, and the card's own kill rule (snapshot cannot be re-fetched or licence blocks publishing) applies.
- Known mismatch, stated in advance: their tether is a non-rotating line at geostationary radius; the card's tether is a 100,000 km cable anchored to the rotating Earth. Mark 2 tests the counter, not the design.

## Unchanged
Marks 1, 3 and 4 (as amended by A1), kill criteria K1 to K4, p_hold 0.30 for the card (set before A1; not re-set). Geometric crossings only, called possible; no collision probability. AI help: Claude (Anthropic).
