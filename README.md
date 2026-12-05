# Kill Swarm

Timestamped kill forecasts for research claims, scored against base rates.
Author: Taj Sarin, Tempus Innovation Corp. Built with Claude (Anthropic). MIT licence.

**Status: v0.0.4.** Ledger and scoring work. The AI critic panel is built and tested on canned responses only; no live run has been made yet, so no results are claimed.

## What it does
Before a result is known, register a forecast: the chance the claim dies and the likely cause.
When the outcome is known, resolve it. The ledger is append-only and hash-chained; the public
timestamp is the git commit that adds the line. Scoring compares forecasts with the base rate alone.
Times must be ISO 8601 with a UTC offset; a new forecast may not be dated before the previous entry;
every cause probability must be between 0 and 1.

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

Three arms, so the panel can be checked against cheaper baselines:
`panel` (personas + judge), `single` (one neutral call on the judge model), `samples`
(as many neutral calls as personas, same judge). The cost cap (`--budget`, USD, default 1.0)
is a hard cap: before each call the worst case (prompt tokens estimated as characters/3, plus
max_tokens of output) is added to the spend, and the call is refused if that would pass the cap.
Failed or retried attempts are charged at the worst case too. A refused call sets `budget_stopped`;
such a run is incomplete, its report is saved, and `--register` refuses it. The budget must be a
finite number above 0. The judge cannot add citations no critic gave, cannot raise `raised_by` above
the number of valid critics, and cannot turn an all-vague objection into a ranked one.
The base rate shown to critics leaves out the claim's own row in `data/kill_log.csv` (and, when
that row has a resolved date, any case resolved after it). `--dry-run` never touches the ledger and
cannot be combined with `--register`. `claim_id` may only use letters, digits, dot, dash, underscore. `--verify` checks that cited
arXiv ids and DOIs resolve (network). `--register` appends the forecast to the ledger with
source `panel:<arm>:<critic>+<judge>`. A GitHub Action (`swarm-run.yml`) runs it by hand.

A fourth arm, `base` (`--arm base`), makes no model calls: p_kill is the leave-one-out base rate for the
claim type from cases resolved before the claim's own resolution, causes are the Laplace-smoothed causes
of earlier killed cases (uniform if none), no objections, cost 0. It works with `--dry-run` and needs no key.

Every report starts with: "Simulated critique, not expert opinion."

## Calibration (protocol P2)
    killswarm calibrate --cards cards/calib --arms base,single,samples,panel --repeats 3 \
        --budget 1.0 --total-budget 50 --out runs/calib [--dry-run]
Runs every card x arm x repeat (outcomes from `data/kill_log.csv`), saves each under
`runs/calib/<case_id>/<arm>-r<k>/`, and never writes to the ledger. The total cap uses the same worst-case
pre-check as the per-run cap (each run's cap is the smaller of `--budget` and what is left), and stops all
remaining runs once it binds. Writes `summary.csv` and `summary.json` (Brier and skill vs base, cause hit rate,
false kills, spread across repeats, cost). Runs stopped by the budget are left out of scores; an arm with more
than 2 stopped runs is marked incomplete. Killer-in-top-5 needs a grader model and is not computed
(`calibrate.grade_killer_in_top5` is a TODO). A resolution may not be dated before the previous ledger entry
or before the claim's latest forecast.

## Roadmap
1. Write and commit protocol P2 (panel calibration) before any live run.
2. Objections compiled into runnable tests, building on POPPER rather than re-inventing it.
3. Calibration on the 11 retrospective cases, then live forecasts on Missions 3, 4 and 5.

## Prior work
See PRIOR_ART.md. Every report from this tool is simulated critique, not expert opinion.
