Simulated critique, not expert opinion.

# Kill Swarm check: p1-m12-amplitude-reproduces (lean, claude-opus-5-5)

## Objections, most serious first
1. Under the claim's own kill condition, the printed definitions may not fix the amplitude. Null-cone quantizations usually leave several choices open: the regulator, the operator ordering, the choice of vacuum or boundary state, and the treatment of edge or corner modes. If any of these must be chosen to match the paper, the recomputation is fitted to the paper rather than independent.
   - Cause: identifiability (severity 4 of 5)
   - Test that would settle it: Before comparing, list every input needed to derive the amplitude (regulator, ordering, state normalization, integration contour, branch choices). For each, mark whether the paper states it explicitly, with the equation number. Count the unstated choices. If any choice alters the closed form beyond a single overall normalization, the claim is killed under its own terms.
   - Citations (check them): arXiv:2611.34924
2. The freedom to fix one overall normalization from the G_N→0 limit could hide real disagreement. If the two expressions differ by a factor that depends on G_N, or differ only at higher order, matching the leading limit could make points near small G_N agree by construction.
   - Cause: identifiability (severity 3 of 5)
   - Test that would settle it: Fix the normalization once, at the G_N→0 limit only. Then compare at five pre-declared points that include large and order-one G_N, where nonperturbative effects dominate. Require relative agreement below 1e-6 at every point, with no further rescaling.
3. The published comment by Mogni may already identify an error in the amplitude or its divergence structure. If so, reproducing the printed form would either repeat that error or already have been done, which bears on novelty and correctness.
   - Cause: other (severity 3 of 5)
   - Test that would settle it: Read arXiv:2611.40520. Record whether it disputes the closed form, the regulator, or the logarithmic divergence. Run the recomputation under both the paper's conventions and the conventions the comment proposes, and report which closed form results.
   - Citations (check them): arXiv:2611.40520
4. Symbolic agreement checked by AI models with SymPy is open to shared mistakes and simplification artefacts. Examples include branch cuts in logarithms and polylogarithms, and assumptions that simplify() makes silently. A second model that draws on the same paper may reproduce the paper's own AI-introduced errors rather than catch them.
   - Cause: our_error (severity 3 of 5)
   - Test that would settle it: Evaluate both expressions with mpmath at 50 or more digits on a pre-declared grid, including complex or near-singular parameter values. Check limiting cases by hand on at least one independent known limit (for example, a free-field or flat-space limit). Have a human, or an independent computer algebra system such as Mathematica, confirm the key integral.
5. The 'logarithmic divergence when expanded first in G_N' may depend on whether the regulator is removed before or after the expansion. Reproducing it may therefore simply reflect the order of limits that was chosen, not an independent property of the amplitude.
   - Cause: identifiability (severity 2 of 5)
   - Test that would settle it: Expand in G_N at fixed regulator, then remove the regulator, and show that a log(regulator) coefficient appears that matches the paper. Also show that taking the limits in the opposite order gives a finite result. Report the coefficient of the log symbolically.
   - Citations (check them): arXiv:2611.34924
6. Numerical agreement at only five points may depend on mpmath precision settings, quadrature method or contour choices.
   - Cause: determinism (severity 2 of 5)
   - Test that would settle it: Repeat the evaluation at two precision levels (30 and 60 digits) and with two quadrature methods (tanh-sinh and Gauss-Legendre). Require the relative difference to stay below 1e-8 in both cases.

---

Forecast (unvalidated, not registered): p_kill = 0.45 — calibration 1 found these forecasts no better than 50/50

This number was not written to the ledger; with `--register` it would be logged only for the prospective test in PROTOCOL.md (P1). It is not a verdict.

## Cost
- calls 1, tokens in 1445 out 1624, cost $0.0383 of $0.50 cap
