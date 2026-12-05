Simulated critique, not expert opinion.

# C01 (samples)

## Forecast
- p_kill: 0.58
- causes: prior_art 0.43, our_error 0.25, other 0.12, identifiability 0.06, routine_unpublished 0.05, determinism 0.05, statistics 0.02, error_calibration 0.02

## Objections, ranked
1. [prior_art, severity 4, raised by 8] The prior-art search is unspecified. It names only 'documentation and issue history', with no queries, dates, or coverage of closed issues, pull requests, changelogs, mailing lists or forums. An existing report of either behaviour, possibly under different wording, would defeat the 'new and unreported' condition.
   - Test: Run a documented search of the python-jplephem and GMAT issue trackers (open and closed, including PRs and duplicates), changelogs, release notes, mailing lists and forums. Use multiple synonyms such as 'excerpt', 'coverage', 'padding', 'span', 'segment', 'SPICE error file', 'spice.err' and 'kernel log'. Record the queries, dates and hits. The claim is killed if any report describes the same behaviour before the claim date.
2. [our_error, severity 4, raised by 8] The jplephem excerpt padding may be intended or documented behaviour rather than a defect. Likely mechanisms are rounding coverage to SPK record or segment boundaries, which follows from fixed-length Chebyshev records. If so, the claim fails its own 'is a defect' criterion.
   - Test: Read the jplephem excerpt docstrings and source for the coverage contract. Then use a minimal standalone script, outside the pipeline, on kernels with known record boundaries. Request several non-aligned sub-spans and compare the returned coverage with what the record-rounding rule predicts. It counts as a defect only if the output exceeds the documented or rounding-predicted coverage.
3. [our_error, severity 3, raised by 8] The GMAT SPICE error file written on every run may be a documented logging default or configurable option, or an artefact of the pipeline's own configuration (debug options, kernel paths, stale files). It may not be a GMAT defect at all.
   - Test: Run stock GMAT on a clean install with a minimal script and default settings, outside the pipeline. Then repeat with the SPICE and logging options toggled. Inspect whether the file is written and what it contains, and check the user guide and source for the code path that writes it. It counts as a bug only if a file with no real error content is written under documented defaults where the documentation says it should not be.
4. [other, severity 3, raised by 3] 'Defect' and 'equivalent prior report' are not operationalised, and the two bugs are bundled under a single pass condition. Without a stated expected behaviour, maintainers may classify either behaviour as a feature.
   - Test: Before testing, write explicit criteria. A defect is a deviation from a documented contract, demonstrated by a minimal reproducer. A prior report is equivalent if it has the same trigger and the same observable output. Evaluate each bug separately against these criteria, and file minimal issue reports asking the maintainers whether each behaviour is intended.
5. [determinism, severity 2, raised by 8] Reproduction was done only 'in our pipeline', with no versions, commit hashes or minimal reproducers. Either behaviour may be specific to a version, platform, input or run order, and may already be fixed in current releases.
   - Test: Publish pinned versions and standalone reproducers for each behaviour. Reproduce both across several released versions, including the current release, on at least two operating systems, with fresh environments and shuffled run order. Report which configurations show each behaviour and scope the claim accordingly.
6. [routine_unpublished, severity 1, raised by 2] Users may already know about these behaviours and routinely work around them, by trimming the padded output or ignoring or deleting the error file, without ever publishing a report. In that case the behaviours are known in practice.
   - Test: Survey public user code and tutorials for explicit trimming of excerpt output or deletion of the SPICE error file, and ask maintainers or users whether these are known workarounds. The novelty claim is weakened if such workarounds are common.

## Vague objections (no concrete test, not ranked)
None.

## Cost
- calls 9, tokens in 17741 out 13941, cost $0.0769 of $1.00 cap
