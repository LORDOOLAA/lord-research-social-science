# abstract-number-no-computation: A number in the abstract came from a construction no code computes

State: **applied**. Target: `skills/review-panel/02-section-reviewer`.
Seen in 1 run(s): 2026-12-28-composite-panel. 1 event(s), 4 attempt(s) in the trace, 4 extra tool call(s).

## What the edit has to do

A seam that reads the abstract for a construction named in its own parameters and fails when no code file contains all of them.

Guard: `skills/review-panel/02-section-reviewer/scripts/construction_trace.py`  
Replay check: `construction-traceability`

## Evidence

- `2026-12-28-composite-panel` E2 (missing_check), from `skills/review-panel/02-section-reviewer/SKILL.md:298`:
  skill says: 'Every number in the abstract against its cell in a table or figure.'
  what happened: The abstract's robustness sentence (largest composite residual 0.13 dex, inside the tolerance at all sixteen moduli) has no cell anywhere: no table prints it and no script computes it. The seam rule compares the abstract to tables and figures, so a number that appears in neither passes it.
  workaround: Recomputed the construction by hand from the stated parameters (b=0.50, K=0.75 K_law, offset recalibrated on the primes): offset +0.864 against the paper's +0.86, so the same construction, but the largest residual is 0.313 dex at n=100 and 11 of 16 are inside the tolerance. Reported as a P0 on the abstract.
  replay mode: behaviour

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal abstract-number-no-computation` passes every case of `construction-traceability` and no control case anywhere in the suite fails.
