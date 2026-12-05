# Kill Swarm

Timestamped kill forecasts for research claims, scored against base rates.
Author: Taj Sarin, Tempus Innovation Corp. Built with Claude (Anthropic). MIT licence.

**Status: v0.0.6.** Ledger and scoring work. The AI critic panel is built and tested on canned responses only; no live run has been made yet, so no results are claimed.

## What it does
Before a result is known, register a forecast: the chance the claim dies and the likely cause.
When the outcome is known, resolve it. The ledger is append-only and hash-chained; the public
timestamp is the git commit that adds the line. Scoring compares forecasts with the base rate alone.
Times must be ISO 8601 with a UTC offset; a new forecast may not be dated before the previous entry;
every cause probability must be between 0 and 1. The ledger refuses any write while `verify` fails,
so a removed tail cannot be hidden by the next ordinary append. A claim id that is a case in
`data/kill_log.csv` cannot be registered as a prospective forecast (`register` or `panel --register`).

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
type, K were killed." or "No earlier claims of this type; of N earlier claims overall, K were killed."
The pool leaves out the claim's own row in `data/kill_log.csv` and every case not resolved before it; if
that row's resolved date is missing or unreadable the pool is empty. `killed` in the kill log must read
yes/no/true/false (any case). `--dry-run` never touches the ledger and
cannot be combined with `--register`. `claim_id` may only use letters, digits, dot, dash, underscore. `--verify` checks that cited
arXiv ids and DOIs resolve (network). `--register` appends the forecast to the ledger with
source `panel:<arm>:<critic>+<judge>`. A GitHub Action (`swarm-run.yml`) runs it by hand.

A fourth arm, `base` (`--arm base`), makes no model calls: p_kill is the leave-one-out base rate for the
claim type from cases resolved before the claim's own resolution, causes are the Laplace-smoothed causes
of earlier killed cases (uniform if none), no objections, cost 0. It works with `--dry-run` and needs no key.
A tie at the top of the cause probabilities names no single cause and never scores a cause hit.

Every report starts with: "Simulated critique, not expert opinion."

## Calibration (protocol P2, amendments P2-A1 to P2-A3)
    killswarm calibrate --cards cards/calib --id-map cards/calib/id_map.csv \
        --arms base,single,samples,panel,panel_sonnet --repeats 3 --budget 1.0 --total-budget 50 \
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
mean minutes, `n_cases`. Runs stopped by the budget or ending with no forecast for any other reason are reported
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

## Roadmap
1. Write and commit protocol P2 (panel calibration) before any live run.
2. Objections compiled into runnable tests, building on POPPER rather than re-inventing it.
3. Calibration on the 11 retrospective cases, then live forecasts on Missions 3, 4 and 5.

## Prior work
See PRIOR_ART.md. Every report from this tool is simulated critique, not expert opinion.
