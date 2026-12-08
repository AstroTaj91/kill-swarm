# Kill Swarm

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24876696.svg)](https://doi.org/10.5281/zenodo.24876696)

Simulated objections to research claims, each with the test that would settle it; plus a timestamped
forecast ledger scored against base rates.
Author: Taj Sarin, Tempus Innovation Corp. Built with Claude (Anthropic). MIT licence.
Software: v0.1.1 [doi:10.5281/zenodo.24876697](https://doi.org/10.5281/zenodo.24876697) (all versions: [10.5281/zenodo.24876696](https://doi.org/10.5281/zenodo.24876696)).
Preprint: Sarin T. (2026), *Kill Swarm: an open, pre-registered forecasting engine for research claims*, Zenodo, [doi:10.5281/zenodo.24859197](https://doi.org/10.5281/zenodo.24859197).

**Status: v0.1.1.** Calibration 1 (protocol P2, 11 resolved claims) found that no arm's kill forecasts could be
told apart from a constant 0.5. So Kill Swarm is now used as an objection generator first (protocol P3); the grader
control puts one Opus call and the 8-critic panel at the same corrected killer-in-top-5 (71%). p_kill is still logged,
unvalidated, for the prospective test in P1. Every report is simulated critique, not expert opinion.

## Use it in 2 minutes
**(a) From a GitHub issue.** Open a new issue with the **Claim** template, fill in the claim, its type, what it
must pass, the method, evidence, prior work and data sources (one per line), and tick **deep** or **register
forecast** if you want them. The `check-issue` workflow runs `killswarm check` and posts the report as a comment
on the issue. It only runs when the repository owner both wrote the issue and opened or labeled it; anyone
else's issue is ignored without a comment, even if the owner labels it (to check a stranger's claim, copy it into
a new issue of your own). The budget is fixed (0.50 USD lean, 0.50 USD deep). The report is posted inside a code
block, with mentions, links, images, HTML and issue references broken, so model text cannot ping or link anyone.
One-time setup: create the label `kill-swarm` and the repository
secret `ANTHROPIC_API_KEY`. To run an issue again, edit it, then remove and re-add the `kill-swarm` label.

**(b) From the command line.**

    pip install -e ".[llm]"                  # needs ANTHROPIC_API_KEY
    killswarm check my-claim.json            # lean: one claude-opus-5-5 call
    killswarm check my-claim.json --deep     # 8 claude-haiku-5-5 critics + a claude-opus-5-5 judge
    killswarm check cards/example-toy.json --dry-run   # canned replies, no key, no network

A claim card is a small JSON file; `cards/example-toy.json` shows every field (`claim_id`, `claim_text`,
`claim_type`, `measurable`, `method`, `evidence`, `prior_work`, `data_sources`).

Cost measured in calibration 1: lean about $0.03 per check, deep about $0.10. The report (`report.md`) lists,
top to bottom: the header "Simulated critique, not expert opinion."; the objections, most serious first, each
with its cause and the concrete test that would settle it; then one line "Forecast (unvalidated, not
registered): p_kill = X — calibration 1 found these forecasts no better than 50/50" (it reads "Registered
forecast (unvalidated)" only when `--register` actually wrote it to the ledger); then the cost. `report.json` holds
everything. Use lean by default and `--deep` for claims that are going public.

`check` options: `--budget X` (hard cap in USD, default 0.50 lean, 0.50 deep), `--out DIR`, `--dry-run`,
`--max-tokens role=N,...`, `--id-map CSV`, and `--register`, which logs the forecast in the ledger as
prospective with source `check:lean:<model>` or `check:deep:<critic>+<judge>`. The ledger entry commits
`claim_sha256` and `card_sha256` (sha256 of the whole card as canonical JSON, sorted keys), so the stated test
cannot be changed after the forecast. Before any paid call `--register` refuses: a claim id that is a case in
`data/kill_log.csv`; a calibration card (listed in `cards/calib/id_map.csv`, in an `id_map.csv` next to the
card or in `--id-map`, or sitting in a folder that holds an `id_map.csv`); a ledger that fails `verify`; a
claim already resolved; a dry run. After the run it refuses a run stopped by the budget, a degraded or
judge-fallback deep run, and a run with no forecast.

The lean cap was 0.25 until v0.1.1. It reserves the worst case of all 3 attempts the live provider may make,
and the one repair of a reply cut off at the length limit reserves about 0.37 on its own, so under 0.25 that
repair was always refused after the first call was paid for. A typical lean check still costs about $0.03 to
$0.05. Reservations assume 2 characters per token (was 3); the cost charged always comes from the API's
reported usage.

## What it does
Before a result is known, register a forecast: the chance the claim dies and the likely cause.
When the outcome is known, resolve it. The ledger is append-only and hash-chained; the public
timestamp is the git commit that adds the line. Scoring compares forecasts with the base rate alone.
Times must be ISO 8601 with a UTC offset; a new forecast may not be dated before the previous entry;
every cause probability must be between 0 and 1. The ledger refuses any write while `verify` fails,
so a removed tail cannot be hidden by the next ordinary append. A claim id that is a case in
`data/kill_log.csv`, or a card id listed in `cards/calib/id_map.csv`, cannot be registered as a prospective
forecast (`register`, `panel --register` or `check --register`).

What `verify` can and cannot detect: it catches edited or reordered entries (hash chain) and removed
last entries (the `<ledger>.head` file, rewritten on every append, holds the entry count and last
hash; a missing head file on a non-empty ledger fails). It cannot catch someone who rewrites the
ledger and the head file together, or entry times that were backdated within the allowed order.
The real public timestamp is the git history: commit the ledger and its `.head` file together.

    killswarm register m4-exocomet-1 --text "..." --type candidate_object --p-kill 0.7 \
        --causes '{"identifiability":0.5,"statistics":0.3,"other":0.2}' --source human
    killswarm resolve m4-exocomet-1 --killed yes --cause identifiability --evidence "..."
    killswarm score                      # seeded with data/kill_log.csv if present; output says which baseline
    killswarm baserate data/kill_log.csv
    killswarm verify

`data/kill_log.csv` holds 11 resolved cases from the OPERATION ZEUS program (7 killed, 4 held).
They are retrospective: they seed base rates and are never counted as prospective forecasts.

## AI panel
Eight critic personas (roles, never real people) each review a claim card alone and return a
forecast plus objections, each with a concrete test. One judge merges them. Objections with no
concrete test are listed separately as vague and never ranked.

    pip install -e ".[llm]"          # adds the anthropic package; needs ANTHROPIC_API_KEY
    killswarm panel cards/example-toy.json --dry-run          # canned responses, no key, no network
    killswarm panel cards/my-claim.json --budget 1.0 --register
    killswarm panel CARD.json --arm single --verify --out runs/test

Arms, so the panel can be checked against cheaper baselines:
`panel` (personas + judge), `panel_sonnet` (the same personas and judge, critics on claude-sonnet-5-5),
`single` (one neutral call on the judge model), `samples` (as many neutral calls as personas, same judge).
The cost cap (`--budget`, USD, default 1.0) is a hard cap: before each call the worst case (prompt tokens
estimated as characters/3, plus max_tokens of output) times the most attempts the provider may make
(`max_attempts`, 3; the SDK's own retries are switched off) is added to the spend, and the call is refused
if that would pass the cap. Failed or retried attempts are charged at the worst case. Retries: 429 and 529 wait
for `Retry-After` (at most 60 s), other transient errors wait 2, 4, 8 s; 400, 413 and 422 are not retried, and
401, 403 and 404 (wrong key or model id) stop the whole command with one line. A reply cut off at max_tokens is
flagged (`truncated` in calls.jsonl) and its one repair gets twice the max_tokens, still under the cap check.
Critics, the judge and the grader all see the same one-line definition of each cause. A card may carry an
optional `method` string (how the claim was or would be checked); it is shown with the rest of the card. A refused call sets `budget_stopped`;
such a run is incomplete, its report is saved, and `--register` refuses it. The budget must be a
finite number above 0. The judge cannot add citations no critic gave (a citation string is dropped if any
identifier in it is new), cannot raise `raised_by` above
the number of valid critics, and cannot turn an all-vague objection into a ranked one.
The critics are told the raw counts behind the prior, never a smoothed rate: "Of N earlier claims of this
type, K were killed." when the type has at least 5 earlier cases; otherwise, when there are at least 5 overall,
"No earlier claims of this type; ..." or "Fewer than 5 earlier claims of this type; of N earlier claims overall,
K were killed."; and with fewer than 5 earlier cases both for the type and overall, nothing at all (P3).
The pool leaves out the claim's own row in `data/kill_log.csv` and every case not resolved before it; if
that row's resolved date is missing or unreadable the pool is empty. `killed` in the kill log must read
yes/no/true/false (any case). `--dry-run` never touches the ledger and
cannot be combined with `--register`. `claim_id` may only use letters, digits, dot, dash, underscore. `--verify` checks that cited
arXiv ids and DOIs resolve (network). `--register` appends the forecast to the ledger with
source `panel:<arm>:<critic>+<judge>`. A GitHub Action (`swarm-run.yml`) runs it by hand.

Output room per role (`max_tokens`) defaults to what calibration 1 needed: critic 1500, judge 2500, single
2500, grader 600; change it with `--max-tokens critic=2000,judge=3000` (panel, check, calibrate, grader-control).
Critic calls use Anthropic prompt caching (`cache_control` ephemeral on the system prompt and on the card):
sampled critics share one prefix, and every critic's repair re-reads its own. Single, judge and grader calls are
not cached (one-off Opus calls whose prefix is rarely read back would mostly pay the write price). Cost counts
cache writes at 1.25x and cache reads at 0.1x the input price (`providers.PRICES`); the budget check never
assumes a cache read, and prices a cached call's whole prompt as a cache write. A prompt prefix shorter than
the model's minimum cacheable length is not cached by the API, so savings are small for short cards.

A fourth arm, `base` (`--arm base`), makes no model calls: p_kill is the leave-one-out base rate for the
claim type from cases resolved before the claim's own resolution, causes are the Laplace-smoothed causes
of earlier killed cases (uniform if none), no objections, cost 0. It works with `--dry-run` and needs no key.
A tie at the top of the cause probabilities names no single cause and never scores a cause hit.
Arm `half` makes no calls either: p_kill 0.5 and uniform causes, the coin flip.

Every report starts with: "Simulated critique, not expert opinion."

## Calibration (protocol P2 and its amendments in PROTOCOL.md)
    killswarm calibrate --cards cards/calib --id-map cards/calib/id_map.csv \
        --arms half,base,single,samples,panel,panel_sonnet --repeats 3 --budget 1.0 --total-budget 50 \
        --outcome-notes cards/calib/outcome_notes.csv --out runs/calib [--dry-run] [--no-grade] [--resume]
    killswarm calibrate ... --estimate   # planned calls, worst-case cost, rough minutes (20 s a call); runs nothing
Runs every card x arm x repeat, saves each under `runs/calib/<card_id>/<arm>-r<k>/`, and never writes to the
ledger. Cards carry neutral ids (C01, C02, ...); `--id-map` (CSV `card_id,case_id`) maps them to
`data/kill_log.csv` case ids for outcomes and leave-one-out, so prompts only ever see the card. A card with no
mapping, a mapping to an unknown case, a repeated id, or a card whose claim_type differs from its case is an
error, and so is an id map with rows for cards that are not in the folder (unless `--allow-partial`). The total cap uses the same worst-case pre-check as the per-run cap (each run's cap is the smaller of
`--budget` and what is left), and stops all remaining runs once it binds.

Rows are appended to `summary.csv` (and `grades.csv`) as each run finishes, so an interrupted calibration keeps
what it paid for; `--resume` with the same settings skips every run whose `report.json` exists and carries its
cost forward toward the total cap. `summary.json` is written at the end. Per run: p_kill, top cause, cost,
minutes (`runtime_min`), budget stop, non-budget failure, `n_valid_critics`, `judge_fallback`, `degraded` (fewer
than 6 of 8 valid critics, or no judge call); per arm Brier, skill vs base on the cases scored by both, cause hit rate, killer in top 5,
false kills, spread across repeats (only cases with at least 2 scored repeats, `n_cases_for_stability`), cost and
mean minutes, `n_cases`, and `skill_vs_half` (1 minus the arm's Brier over 0.25, the Brier of a constant 0.5 on
every case). The `protocol` line lists every amendment heading in PROTOCOL.md. Runs stopped by the budget or ending with no forecast for any other reason are reported
and left out of scores. Judge-fallback and degraded runs are scored but reported. An arm with more than 2 runs
that were stopped, failed, fell back or were degraded, a run the total budget prevented, or a case with no
scored run is marked incomplete.

Killer in top 5 (`--grade`, on by default for live runs): for each killed case, one call to a grader
(claude-opus-5-5) that sees the claim as logged in the kill log, the true cause with a one-line description, the
case's one-line note from `--outcome-notes` (CSV `case_id,note`, killed cases only, never shown to critics or
the judge) and the top 5 objections (text and cause), never the arm, claim id or card. Without notes the grader
is category-level only and `summary.json` says so (`grader_basis`: `category` or `note`). Grader prompts and raw
replies are saved in each run's `grader_calls.jsonl`; validated JSON, one repair, charged to the same per-run and total caps.
Every grade is written to `grades.csv` with an empty `taj_agrees` column for Taj's check. A dry run grades only
with a replay grader (`--dry-run --grade` uses canned grades). A GitHub Action (`calibrate.yml`) runs it by hand
and uploads `runs/calib` and a job summary even when it fails (job timeout 340 minutes; check `--estimate`
first, since about 1,000 calls at 20 s each is close to that limit); it has a read-only token and never
touches the ledger.
A resolution may not be dated before the previous ledger entry or before the claim's latest forecast.

### Grader control (run before any claim about objection quality, P3)
    killswarm grader-control --runs runs/calib --id-map cards/calib/id_map.csv \
        --outcome-notes cards/calib/outcome_notes.csv [--budget 1.00] [--dry-run] [--out DIR]
For every killed-case run already graded, the grader sees the run's own claim and top 5 objections again, but
with a different killed case's cause and outcome note (a fixed derangement that never pairs two cases with the
same cause when any such pairing exists); for every held-case run, one killed case's cause and note chosen by a fixed hash of the
run. Any match is a false match. Per arm it reports the false-match rate and a corrected killer-in-top-5 (hit
rate minus false-match rate, both over the same killed-case runs; reported beside
`false_match_rate_killed_runs`, and null with a reason in `corrected_note` if the budget stopped the control
or any killed-case run lacks a graded control), in `<runs>/grader_control/` (json, csv, and every prompt and reply). One hard cap
(`--budget`, default 1.00 USD) covers all calls; it never touches the ledger.

## Shadow arm (P4)
The shadow arm is a second, rule-based probability computed from a lean check's own ranked objections. It makes no
model calls and no network calls. For the top 5 objections (severity 1 to 5) it combines them into `p_obj`, then
averages that with the official `p_kill` (fixed numbers in PROTOCOL.md, section P4). It never touches the official
ledger: the official file is only read, and shadow entries go to their own hash-chained file, `ledger/shadow.jsonl`.
An entry counts only if the claim has a registered, unresolved official forecast and the report's `p_kill` matches it.
Otherwise it is refused, unless you pass `--replay`, which writes a labelled replay that is never scored.

    killswarm shadow runs/<claim>/report.json            # [--replay] [--shadow-ledger ...] [--ledger ...]
    killswarm shadow-score                               # Brier of p_shadow vs official p_kill on resolved claims
    killswarm verify --ledger ledger/shadow.jsonl        # same chain check as the official ledger

The shadow ledger must not be the official ledger (refused, also through links or `..`). A non-replay entry needs a report marked `registered`, a `card.json` beside it that hashes to the official `card_sha256`, and a time at or after the official forecast and at most 10 minutes ahead of the clock; it stores `official_hash`. `shadow-score` verifies both ledgers and pairs each entry with its own official forecast. With no objections `p_obj` is 0, as P4 is written.

It is exploratory until 20 shadow-eligible claims have resolved; do not quote it as skill before then.

## Roadmap
1. Grader control on calibration 1, before any claim about objection quality.
2. Prospective checks (lean by default) with registered forecasts, toward P1's 20 resolved claims.
3. Objections compiled into runnable tests, building on POPPER rather than re-inventing it.

## Prior work
See PRIOR_ART.md. Every report from this tool is simulated critique, not expert opinion.
