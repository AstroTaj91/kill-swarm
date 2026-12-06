Simulated critique, not expert opinion.

# Kill Swarm check: p1-m12-toymodel-finite (lean, claude-opus-5-5)

## Objections, most serious first
1. Wieland's model may not contain an observable with both properties Chandrasekaran's argument uses (bounded below, and increased by shear at fixed area). Picking some SL(2,R) generator or the radiated-power operator as 'the clock' is an identification choice, not something the model fixes. Other choices that are equally plausible may lack one of the two properties. If so, the claim fails at step (a) or becomes unfalsifiable.
   - Cause: identifiability (severity 4 of 5)
   - Test that would settle it: Write the candidate clock explicitly in Wieland's variables. Check symbolically that it is bounded below on the physical Hilbert space and that it is monotone in shear at fixed area. Repeat for at least two alternative clock definitions. Any failure of either property kills (a).
   - Citations (check them): arXiv:2401.17491; arXiv:2611.34924
2. Wieland's follow-up finds a continuous spectrum of radiated power above the critical luminosity. If the clock is tied to radiated power or shear energy, a finite cap above that threshold intersects a continuum. The state count would then diverge as the regulator is removed, so the claim holds at most for caps below the threshold, not for every finite cap.
   - Cause: other (severity 4 of 5)
   - Test that would settle it: Set the cap above the critical luminosity. Count eigenstates below the cap at regulator sizes N = 50, 100, 200, 400 and report whether the count saturates or scales with N.
   - Citations (check them): arXiv:2504.10802
3. Each generator carries infinitely many radiative oscillator modes, one for each mode along the affine parameter. At fixed area, the multiplicity of low-clock states may grow with the mode cutoff, which matches Mogni's finding for a regulated linearized clock. Apparent finiteness at any fixed truncation is then an artifact of the truncation.
   - Cause: determinism (severity 4 of 5)
   - Test that would settle it: Fit the count below the cap against the mode cutoff and against the representation truncation separately, and compare a power-law growth model with a convergent fit. Only convergence under both regulators passes.
   - Citations (check them): arXiv:2611.40520
4. Rebuilding the recurrence relation and the Casimir from the printed equations risks convention and sign errors, for example in choosing between discrete-series and continuous-series representations. Such errors could falsely produce a gapped, finite spectrum. Reproducing the area spectrum alone does not validate the clock sector.
   - Cause: our_error (severity 3 of 5)
   - Test that would settle it: Reproduce Wieland's discrete-versus-continuous split at the critical luminosity numerically to high precision. Also check the Casimir eigenvalues against the standard SL(2,R) representation tables before counting any states.
   - Citations (check them): arXiv:2504.10802
5. Finiteness per generator may already follow directly from Wieland's published discrete spectra, so the result could be an immediate corollary rather than new. In addition, finiteness per generator does not give the finite dimension for the whole diamond that Chandrasekaran needs, because there are continuum-many generators.
   - Cause: prior_art (severity 2 of 5)
   - Test that would settle it: Check whether the papers by Wieland or by Ciambelli, Freidel and Leigh already state finite multiplicity below a bounded operator threshold. Also check whether the total count diverges when the number of generators grows.
   - Citations (check them): arXiv:2401.17491; Ciambelli, Freidel, Leigh, JHEP 12 (2024) 028

---

Forecast (unvalidated, not registered): p_kill = 0.58 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Run notes
- Unverified citation: Ciambelli, Freidel, Leigh, JHEP 12 (2024) 028: no identifier

## Cost
- calls 1, tokens in 1811 out 1835, cost $0.0439 of $0.50 cap
