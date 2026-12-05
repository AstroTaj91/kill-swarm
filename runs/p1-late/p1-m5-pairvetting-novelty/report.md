Simulated critique, not expert opinion.

# Kill Swarm check: p1-m5-pairvetting-novelty (lean, claude-opus-5-5)

## Objections, most serious first
1. The DPAC DR4 non-single-star and exoplanet validation papers and documentation very likely include checks on resolved neighbours and companions. These checks cover both contamination of the photocentre and model selection between acceleration (7/9-parameter) solutions and orbital solutions. Either could count as a systematic companion-acceleration vetting step, which would make the claim not new.
   - Cause: prior_art (severity 4 of 5)
   - Test that would settle it: Read the DR4 documentation chapters on NSS and exoplanet processing and validation, and the DR4 performance-verification papers. Search them for 'wide companion', 'resolved companion', 'acceleration' and 'false positive'. The claim is killed if any of them describes a sample-wide test comparing a candidate's signal with the acceleration expected from a resolved companion.
2. Post-DR3 vetting of the astrometric planet candidates may already have checked for wide companions that cause astrometric acceleration. Relevant work includes the DR3 orbit validation and follow-up radial-velocity and imaging studies of the DR3 candidates. Any such check would partly anticipate the method.
   - Cause: prior_art (severity 3 of 5)
   - Test that would settle it: Do a forward-citation chase on the Gaia DR3 stellar-multiplicity and exoplanet-candidate papers. Scan the follow-up vetting papers for any test of a resolved wide companion's acceleration. Count the claim as anticipated if one paper applies the test across more than about 10 candidates.
   - Citations (check them): Gaia Collaboration, Arenou et al. 2023, A&A 674, A34
3. Cross-matching candidates against wide-binary catalogues and checking whether a companion explains a trend may be routine internal practice in RV, imaging and DPAC teams, without being published as a distinct method.
   - Cause: routine_unpublished (severity 3 of 5)
   - Test that would settle it: Ask Gaia exoplanet and NSS working-group members, or check DPAC internal technical notes, whether candidate lists were cross-matched against El-Badry et al. 2021 or similar catalogues and screened for companion-induced acceleration. Any confirmation that this was done routinely would undercut the novelty.
   - Citations (check them): El-Badry, Rix & Heintz 2021, MNRAS 506, 2269
4. A literature search done three days after DR4 will miss papers submitted or in press, and conference proceedings. The negative result could be overturned within weeks, or the search could simply have missed existing grey literature.
   - Cause: our_error (severity 3 of 5)
   - Test that would settle it: Repeat the ADS/arXiv search 4 to 8 weeks after DR4, and include AAS abstracts and Gaia symposium proceedings. The claim is killed if a qualifying paper appears with a date earlier than the program's work.
5. 'Systematically vetted' and 'the companion's own acceleration' are loosely defined. Existing proper-motion-anomaly work that flags resolved companions as the cause of an acceleration could be judged equivalent, which would make the pass/fail outcome depend on interpretation.
   - Cause: other (severity 2 of 5)
   - Test that would settle it: Write down operational criteria before searching (sample size, test statistic, whether it targets planet candidates specifically). Then check whether the Kervella-style PMa companion analyses or Brandt HGCA-based companion attributions meet those criteria.
   - Citations (check them): Kervella et al. 2019, A&A 623, A72; Brandt 2021, ApJS 254, 42

---

Forecast (unvalidated, not registered): p_kill = 0.42 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Run notes
- Unverified citation: Gaia Collaboration, Arenou et al. 2023, A&A 674, A34: no identifier
- Unverified citation: El-Badry, Rix & Heintz 2021, MNRAS 506, 2269: no identifier
- Unverified citation: Kervella et al. 2019, A&A 623, A72: no identifier
- Unverified citation: Brandt 2021, ApJS 254, 42: no identifier

## Cost
- calls 1, tokens in 1211 out 2104, cost $0.0469 of $0.50 cap
