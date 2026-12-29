# rerun-blocked-by-hardcoded-paths: Six analysis scripts hard-code an absolute Windows path

State: **needs-guard**. Target: `skills/review-panel/05-reproducibility-reviewer`.
Seen in 1 run(s): 2026-12-28-threshold-panel. 1 event(s), 1 attempt(s) in the trace, 0 extra tool call(s).

## What the edit has to do

A rule that an absolute path in the artefact is a finding at a named severity, and a lint that finds them.

## What blocks it

The lint needs a fixture: a small artefact with one hard-coded path and one clean script. None is recorded yet.

## Evidence

- `2026-12-28-threshold-panel` E6 (skill_defect), from `skills/review-panel/05-reproducibility-reviewer/SKILL.md:38`:
  skill says: '**R, rerun.** You ran it and observed the result.'
  what happened: Six of the paper's analysis scripts hard-code C:\Research Paper, so they cannot run in the pack or on any machine but the author's. The seat cannot reach its own top evidence tier on this paper, and records NOT CHECKED instead.
  workaround: Recorded the rerun as NOT CHECKED with its cost, and checked the ledger arithmetic directly instead of re-running the analysis.
  replay mode: none

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal rerun-blocked-by-hardcoded-paths` passes every case of `None` and no control case anywhere in the suite fails.
