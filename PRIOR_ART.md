# Prior art (checked 5 Dec 2026; re-check before any release)

Verdict for the combined idea (prospective kill forecasts + runnable objections + base rates):
PARTIAL OVERLAP. Re-check on 5 Dec 2026 (before the Zenodo release) found Sneiderman 2026
(NeurIPS 2026 AI for Meta-Science workshop, OpenReview s3rQ9387gR): a research pipeline that
forecasts its own claims, seals them in Git before resolution and scores them by Brier. So the
forecast ledger is not new. What remains ours: cause-of-failure objections checked against the
real cause, the grader control for chance matches, and the blind pre-registered calibration. Search log and blind spots: project doc Kill_Swarm_Phase0_G0.md.

| Part | Closest prior work | What we add |
|---|---|---|
| Objections that run | POPPER: Huang, Jin, Li, Li, Candes & Leskovec, ICML 2025, arXiv:2502.09858 (agents design and execute falsification tests with Type-I error control); ARATest, arXiv:2610.30495; Fa & Culjak, arXiv:2604.22080 | Nothing new in method. We reuse it. |
| Forecasting research outcomes | Replication prediction markets (Dreber et al. 2015; Camerer et al. 2016, 2018; Gordon et al. 2021); hybrid human-AI replication markets (Chakravorti et al. 2026), arXiv:2605.27394; LLMs predicting neuroscience results (Luo et al. 2024, Nat. Hum. Behav.); a pre-registered prospective LLM study of ESC Congress 2026 trial results (doi:10.64898/2026.09.23.26363773); Proof of Time, arXiv:2601.07606 | Forecasts of our own claims before we test them, with the cause of failure, in observational astronomy and astrodynamics |
| Base rates | Replication-market agents trained on 402 prior replication outcomes (arXiv:2605.27394); retraction datasets (WithdrarXiv) | A cause-of-death taxonomy from one program's kill log |
| AI critic panels | Tree-of-Concerns: Mishra, Rajeev & Chakraborty 2026, arXiv:2608.20777; Skepthical (id to confirm); Zubeldia, Bolliet, Villaescusa-Navarro, Villanueva-Domingo & Cranmer 2026, arXiv:2611.17052 (benchmark of AI peer reviewers: the model matters most); MARG; AgentReview; arXiv:2611.27839 | Nothing new |
| Debate vs one model | arXiv:2406.06461; arXiv:2502.08788; arXiv:2609.35875; arXiv:2611.17610 (PACE, Sajjadi Mohammadabadi 2026: most multi-agent gains vanish against a budget-matched sampled baseline) | We default to no debate |
| Forecasting own claims in a Git ledger | Sneiderman 2026, NeurIPS 2026 AI for Meta-Science workshop, OpenReview s3rQ9387gR (Brier 0.244 on 36 auditable resolved forecasts) | Cause-of-failure forecasts and objections; grader control |
