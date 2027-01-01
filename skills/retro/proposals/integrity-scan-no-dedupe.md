# integrity-scan-no-dedupe: The integrity scan reports the same idiom once per hit

State: **applied**. Target: `skills/review-panel/vendor/science-skill`.
Seen in 2 run(s): 2026-12-28-composite-panel, 2026-12-28-threshold-panel. 2 event(s), 2 attempt(s) in the trace, 1 extra tool call(s).

## What the edit has to do

Group identical idioms and print one line per idiom with its count.

Guard: `skills/review-panel/05-reproducibility-reviewer/scripts/scan_grouped.py`  
Replay check: `integrity-scan-grouped`

The scan is vendored and stays byte-identical, so the grouping is a wrapper that runs it
unchanged and groups the hits. On the composite fixture: 12 leads in 7 idioms on 6 files,
5 leads repeating an idiom already listed.

## What blocks it

The scan is vendored. A local edit is overwritten by the next vendor sync, so the change has to go upstream.

## Evidence

- `2026-12-28-composite-panel` E6 (skill_defect), from `skills/review-panel/05-reproducibility-reviewer/SKILL.md:77`:
  skill says: 'abstract, and require the artefact to produce them. If the rerun is cheap, run'
  what happened: The scan returned twelve leads for this paper; eleven are the same two idioms (factorisation counters, RNG jitter on a scatter plot) and one is real. The output is a flat list with no grouping, so the reading cost is the number of hits, not the number of problems.
  workaround: Read all twelve, identified the eleven duplicates, and told the author to ignore them rather than putting them in the report.
  replay mode: none

- `2026-12-28-threshold-panel` E5 (skill_defect), from `skills/review-panel/05-reproducibility-reviewer/SKILL.md:38`:
  skill says: '**R, rerun.** You ran it and observed the result.'
  what happened: The scan returned 30 leads on 18 files; 24 of them are the same idiom (a bare except around trace loading). The output does not group or dedupe, so it reads as 24 findings and is one.
  workaround: Counted the idiom by hand, reported it once, and told the reader the scan's lead count is not a finding count.
  replay mode: none

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal integrity-scan-no-dedupe` passes every case of `None` and no control case anywhere in the suite fails.
