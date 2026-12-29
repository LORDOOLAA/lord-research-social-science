# pin-all-manuscripts: The documented pack command pinned one manuscript file, not all of them

State: **applied**. Target: `skills/review-panel/01-panel`.
Seen in 1 run(s): 2026-12-28-threshold-panel. 1 event(s), 4 attempt(s) in the trace, 3 extra tool call(s).

## What the edit has to do

One --manuscript flag carrying every entry path, and a line telling the operator to compare the 'manuscripts pinned:' count with the entry list before dispatching.

Guard: `skills/review-panel/01-panel/scripts/pin_instruction.py`  
Replay check: `pin-instruction`

## Evidence

- `2026-12-28-threshold-panel` E1 (workaround), from `skills/review-panel/01-panel/SKILL.md:80`:
  skill says: '--manuscript main.tex --manuscript supplement.pdf'
  what happened: review_pack.py declares --manuscript with nargs='*', so a repeated flag replaces the previous one and PIN.json records the last file only. The first pack recorded the PDF and not the markdown; line numbers in the markdown reports were against an unpinned file.
  workaround: Re-packed with both entry files under a single --manuscript flag, then compared the 'manuscripts pinned:' line of the script's own output against the entry list before dispatching.
  replay mode: instruction

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal pin-all-manuscripts` passes every case of `pin-instruction` and no control case anywhere in the suite fails.
