# verify-without-tools: Every recomputation in the verify phase was a throwaway script

State: **needs-guard**. Target: `skills/review-panel/01-panel`.
Seen in 1 run(s): 2026-12-28-composite-panel. 1 event(s), 8 attempt(s) in the trace, 8 extra tool call(s).

## What the edit has to do

A check script per claim that stays with the seat that owns the claim, so the next paper is verified with the same arithmetic.

## What blocks it

Each claim needs its own check and its own fixture. Nothing recorded so far can be re-run because nothing was kept.

## Evidence

- `2026-12-28-composite-panel` E4 (workaround), from `skills/review-panel/01-panel/SKILL.md:142`:
  skill says: "Recompute, rerun, or read the source. Never adopt a reviewer's arithmetic."
  what happened: The panel's scripts produce findings, not numbers. Every recomputation in this run was written ad hoc by the panel lead outside the panel, in throwaway scripts that are not kept and cannot be re-run against the next paper.
  workaround: Wrote eight throwaway scripts to recompute residuals, counts and correlations, and reported the results with their inputs quoted so the arithmetic could be followed.
  replay mode: none

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal verify-without-tools` passes every case of `None` and no control case anywhere in the suite fails.
