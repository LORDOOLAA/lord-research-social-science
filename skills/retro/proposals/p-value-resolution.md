# p-value-resolution: A p-value finer than the design's attainable resolution was reported

State: **applied**. Target: `skills/review-panel/03-statistics-reviewer`.
Seen in 1 run(s): 2026-12-28-threshold-panel. 1 event(s), 1 attempt(s) in the trace, 1 extra tool call(s).

## What the edit has to do

A rule and a script that count the design's assignments C(n,k) and flag any reported p below 1/C one-sided or 2/C two-sided.

Guard: `skills/review-panel/03-statistics-reviewer/scripts/pvalue_resolution.py`  
Replay check: `p-value-resolution`

## Evidence

- `2026-12-28-threshold-panel` E2 (missing_check), from `skills/review-panel/03-statistics-reviewer/SKILL.md:238`:
  skill says: '**Exact p versus threshold.** "p < 0.05" hides whether it was 0.049 or 0.0001.'
  what happened: The paper reports p < 0.0001 for a contrast over sixteen clusters with four treated. The exact randomisation distribution has C(16,4) = 1,820 assignments, so the smallest attainable two-sided p is 0.0011. The seat's rule checks how a p is written, not whether the design can produce it.
  workaround: Computed the attainable resolution by hand, re-derived the exact randomisation p, and reported the claim as a major with the arithmetic.
  replay mode: behaviour

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal p-value-resolution` passes every case of `p-value-resolution` and no control case anywhere in the suite fails.
