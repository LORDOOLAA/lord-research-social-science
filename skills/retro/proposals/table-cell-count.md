# table-cell-count: A table row carried fewer cells than the table has columns

State: **applied**. Target: `skills/review-panel/06-figures-tables-reviewer`.
Seen in 1 run(s): 2026-12-28-composite-panel. 1 event(s), 1 attempt(s) in the trace, 1 extra tool call(s).

## What the edit has to do

A check that counts every row's cells against the tabular column spec, because a shifted row passes every arithmetic rule in the checklist.

Guard: `skills/review-panel/06-figures-tables-reviewer/scripts/tablecheck.py`  
Replay check: `table-cell-count`

## Evidence

- `2026-12-28-composite-panel` E3 (missing_check), from `skills/review-panel/06-figures-tables-reviewer/SKILL.md:112`:
  skill says: '**Arithmetic.** Columns that should sum to 100 that do not. A total row that does not equal its parts.'
  what happened: Table 1 declares twelve columns and the four prime rows carry eleven cells: the u value prints under Delta and the word 'ref.' under the call column, so the table reads u = -0.351%. The checklist recomputes column values but never counts cells, so a row that is shifted by one column passes every arithmetic rule it has.
  workaround: Counted the cells in the printed table by hand against the tabular spec and reported the missing ampersand as a minor.
  replay mode: behaviour

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal table-cell-count` passes every case of `table-cell-count` and no control case anywhere in the suite fails.
