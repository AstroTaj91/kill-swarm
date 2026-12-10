# Mission 22 "Cold Neighbours": protocol (pre-registered 10 Dec 2026, before any low-latitude SPHEREx spectrum is opened)

Owner: Taj Sarin, Tempus Innovation Corp. Written by Claude (Opus 5.5). Plan: OPERATION ZEUS project doc claude/Missions_21_22_Attack_Plan.md.
Cards (cards/p1): p1-m22-plane-cold-neighbour (ledger 3a60036), p1-m22-plane-within-10pc (ledger 0f86008), p1-m22-plane-cold-neighbour-matched-filter (registered 10 Dec).
This protocol lives in the Kill Swarm repo until a mission repo exists; it may gain dated sections, never edits to earlier ones.

## N0. Sample
- Band: 2 <= |b| < 10 deg, either side of the plane.
- Parent sample: CatWISE2020 sources with W1-W2 >= 1.5 and W2 < 16.5 in the band.
- Data: SPHEREx DR1 (first two surveys reprocessed; IRSA / AWS open data), CatWISE2020, unWISE, unTimely, Gaia DR4, SIMBAD, Kirkpatrick et al. 2024 census table.

## N1. Gates (Phase 0), in order; a failed gate stops the mission and is reported
- G0.1 Known list: build the list of known T5-Y dwarfs in the band from Kirkpatrick et al. 2024 and the UltracoolSheet, with W2 and spectral type.
- G0.2 Method proof (known objects only): extract SPHEREx DR1 spectra for the known list.
  - Card p1-m22-plane-cold-neighbour: recover at least 80% of known T5-Y with W2 < 15 with 3.3 micron methane at 5 sigma and type within 1 subtype; else that card is VOID.
  - Card p1-m22-plane-cold-neighbour-matched-filter: recover at least 80% of known T5-Y with W2 < 15.5 at matched-filter S/N at least 10 (3.8-5 micron, Cepeda-Arroita & Rebolo 2026 method) with type within 1.5 subtypes; else VOID.
  - Known objects include UGPS J0722-0540.
- G0.3 Injection into crowded positions: real known-dwarf spectra of types T5, T6, T8, Y0, Y1 scaled to W2 in {12, 13, 14, 14.5, 15, 15.5}, placed at 20 real positions in each of 4 stellar-density quartiles of the band. Pass: recovery with type within 1 subtype at least 80% at W2 <= 14.5 in the two lower-density quartiles, and false T5+ at most 1% of giant, YSO and random-position controls.
- G0.4 Competition: check arXiv and the obvious groups (Cepeda-Arroita & Rebolo; Kirkpatrick's SPHEREx team; Meisner; Gagne) before Phase 1.

## N2. Candidate rules
As written in each card; the card wins if this file differs. Every candidate also gets a per-object literature check (SIMBAD, UltracoolSheet, Backyard Worlds lists, CatWISE motion catalogues) before it is called new.

## N3. Envelope (envelope-mapper steps 1 and 2)
Assumptions (only assumed until tested): SPHEREx DR1 errors right (pulls 0.8 to 1.2 on isolated known dwarfs); background subtraction unbiased in crowded fields; templates (Rustamkulov et al. 2026 sequence; Gagne et al. 2026 library) span the population; absolute W2 relation and scatter from Kirkpatrick et al. hold in the plane; CatWISE/unTimely motions unbiased for blended sources.
Break tests: errors x2; a neighbour injected at 6 and 12 arcsec with delta W2 = 0 and +1 mag; template library swapped; motion from a second catalogue. Determinism: two seeds, two machines.

## N4. Independent check (loop step 8)
Proper motion from two catalogues; Gaia DR4 non-detection; near-infrared spectroscopy through an expert partner for any candidate within 10 pc (outreach only with Taj's go).
