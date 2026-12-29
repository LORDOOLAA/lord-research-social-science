# panel-serial-dispatch: The panel assumes seven reviewers dispatched in parallel

State: **needs-guard**. Target: `skills/review-panel/01-panel`.
Seen in 2 run(s): 2026-12-28-composite-panel, 2026-12-28-threshold-panel. 2 event(s), 2 attempt(s) in the trace, 0 extra tool call(s).

## What the edit has to do

Either a runner that dispatches one agent per seat, or an explicit single-operator mode in the skill text that says what independence is lost and what replaces it.

## What blocks it

A task agent cannot spawn agents. Until the panel runs where it can, the only honest fix is the text.

## Evidence

- `2026-12-28-composite-panel` E1 (workaround), from `skills/review-panel/01-panel/SKILL.md:103`:
  skill says: 'Launch one reviewer per role, all in the same message so they run in parallel,'
  what happened: One agent ran all seven seats one after another. Isolation was kept (each seat read only the pack), independence was not: a finding made by the section seat could bias the statistics seat that ran after it.
  workaround: Ran the seats sequentially in one reader and stated the loss of independence in the report, so the reader knows the findings rest on re-checked evidence rather than on seven independent judgements.
  replay mode: none

- `2026-12-28-threshold-panel` E7 (workaround), from `skills/review-panel/01-panel/SKILL.md:103`:
  skill says: 'Launch one reviewer per role, all in the same message so they run in parallel,'
  what happened: One agent ran the seven seats sequentially. Isolation was kept, independence was not, and the skill offers no mode for a single operator.
  workaround: Ran the seats in sequence, each written from the pack alone with no cross-reading until the decision, and said so in the report.
  replay mode: none

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal panel-serial-dispatch` passes every case of `None` and no control case anywhere in the suite fails.
