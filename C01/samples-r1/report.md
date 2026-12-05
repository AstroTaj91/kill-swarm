Simulated critique, not expert opinion.

# C01 (samples)

## Forecast
- p_kill: 0.55
- causes: prior_art 0.40, our_error 0.26, other 0.12, determinism 0.08, identifiability 0.06, routine_unpublished 0.04, statistics 0.02, error_calibration 0.02

## Objections, ranked
1. [prior_art, severity 4, raised by 8] The novelty claim rests on a vague, undocumented search of 'documentation and issue history', with no queries, dates or tracker states given. An equivalent prior report may already exist in open or closed issues, pull requests, changelogs, mailing lists or forums for either project, possibly under different wording or closed as known behaviour.
   - Test: Search the python-jplephem and GMAT issue trackers in all states, along with their PRs, changelogs, commit logs, mailing lists and forums. Use terms such as 'excerpt', 'coverage', 'padding', 'segment', 'span', 'SPICE error file', 'spk error', 'errorfile' and 'every run'. Record the queries, dates and hits. Any report describing the same behaviour kills the novelty part of the claim.
2. [our_error, severity 4, raised by 8] The jplephem excerpt padding may be intended, documented behaviour, such as rounding coverage to whole SPK segments or records. If so, it is not a defect, and the pass criterion fails.
   - Test: Read the jplephem source, docstrings and tests for the excerpt routine. Request spans that start and end mid-record, and spans that cross a segment boundary. Compare the returned coverage with the documented contract and with the reference SPICE toolkit. If the output matches a documented rounding rule, it is not a defect.
3. [our_error, severity 3, raised by 7] The GMAT SPICE error file written on every run may be intentional diagnostic logging, a configurable default, or an artefact of the pipeline's own configuration, kernel setup or version, rather than a GMAT defect.
   - Test: Run stock GMAT on a clean default install with a minimal mission, then again with logging and SPICE options changed, across at least two versions. Inspect the source path that writes the file. It counts as a defect only if the file is written unconditionally where the documentation says it should not be.
4. [other, severity 3, raised by 6] The claim gives no explicit defect criterion or expected behaviour. Whether each behaviour is a defect is a judgement that needs a documented contract or maintainer confirmation. Reproduction alone shows only that the behaviour occurs.
   - Test: Before testing, write down the expected behaviour for each case, citing the docs or spec. Check the observed output with an automated assertion, and ask the maintainers whether each behaviour is intended. A maintainer saying it is intended kills the claim.
5. [our_error, severity 3, raised by 2] Reproduction inside the claimants' pipeline does not attribute the behaviour to the library itself. A wrapper, a caller passing a wider span, a plugin, or a misread output could be responsible.
   - Test: Call jplephem and GMAT directly with minimal fixed inputs and no pipeline code. If the behaviour does not reproduce without the wrapper, attributing it to the library fails.
6. [determinism, severity 2, raised by 6] The reproductions come from a single pipeline with no recorded versions, commits, platforms or inputs. The behaviours may depend on version, platform or run order, so they may not hold as stated in released software.
   - Test: Pin the exact versions, commits, OS and input hashes. Reproduce on at least two or three released versions of each tool, on two platforms, with repeated runs in randomised order. Report which configurations show each behaviour.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 17731 out 13428, cost $0.0734 of $1.00 cap
