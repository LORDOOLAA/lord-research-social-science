# no-preregistration-genre: The panel has no seat that can review a pre-registration

State: **needs-guard**. Target: `skills/review-panel/01-panel`.
Seen in 1 run(s): 2026-12-28-threshold-panel. 1 event(s), 1 attempt(s) in the trace, 0 extra tool call(s).

## What the edit has to do

An intake genre for pre-registrations, and a seat that checks the three things one has to satisfy: the committed analysis is the one that will run, the rules are fixed rather than described, and the predictions are falsifiable as written.

## What blocks it

No scored pre-registration with known defects exists to test a seat against, so the seat would ship unvalidated.

## Evidence

- `2026-12-28-threshold-panel` E3 (missing_check), from `skills/review-panel/01-panel/SKILL.md:58`:
  skill says: '**The genre**, because it sets the standard: theoretical result, method,'
  what happened: The intake genre list has no pre-registration entry, and no seat checks the three things a pre-registration must satisfy: that the committed analysis is the analysis that will run, that the rules are fixed rather than described, and that the predictions are falsifiable as written. Pointed at a pre-registration the panel would produce almost nothing.
  workaround: Answered the three questions by hand against the two prereg/ documents and the commit times, and reported the genre gap as a panel finding.
  replay mode: none

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal no-preregistration-genre` passes every case of `None` and no control case anywhere in the suite fails.
