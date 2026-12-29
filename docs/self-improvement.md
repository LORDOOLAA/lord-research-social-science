# The self-improvement loop

Three skills, one direction of travel: a run writes a record, the retro reads the
records and proposes, the replay decides whether the proposal is real.

```
run-record  ->  retro  ->  replay  ->  edit (or no edit)
    ^                                     |
    +----------- next run ----------------+
```

## Why it is built this way

A pipeline that "learns from its own use" fails in one of two ways. It records
what the agent remembers, which is unreliable and unverifiable; or it edits
itself on the strength of a plausible story, which is how a pipeline gets worse
while looking better.

Both are avoided by recording only what is observable and by making every edit
pay for itself against the artefacts the run left behind:

- **Observable only.** An agent cannot report how many steps it took. It can list
  its tool calls and quote the instruction it had to work around. `run-record`
  holds those two things and nothing else, and `check-claims` re-derives every
  count from the trace so a claim that cannot be traced fails before it is used.
- **No silent edits.** The retro writes proposals. A proposal carries the
  evidence, the requirement the edit has to meet, and the test it has to pass.
- **Replay before acceptance.** An edit is accepted only when its guard finds the
  recorded defect, stays quiet on the corrected artefact and on a control, and no
  control anywhere in the suite breaks.

## What the loop proves

For a behaviour check: the guard separates two real artefacts - the one that had
the defect and the one that was fixed. That is a statement about the guard, the
artefacts and the commit they came from, and it is checkable by anyone with the
repository.

For an instruction check: the dangerous instruction is gone from the skill text
and the safe one is present, in the two real versions of the file.

## What the loop does not prove

- That a reviewer will run the guard or read what it says.
- That a paper has no defect the guard does not look for. A guard makes one class
  of failure mechanical; it does not make the paper correct.
- That the pipeline got shorter. Nothing here re-runs an agent, so nothing here
  measures a run's length before and after an edit. The claim "a stage that took
  ten steps takes seven" is not supported by this loop and should not be made on
  its strength. What the loop supports is narrower and better: a workaround that
  cost hand-computation now costs one command, and that command is checked.
- That the guards generalise. Each was written against one recorded defect. The
  controls show it is not a yes-machine on that paper; they do not show it is
  calibrated on the next one.

## The seeded dataset

Two real panel runs, both recorded from the agent's own tool-call trace:

| run | calls | failed | events |
|-----|-------|--------|--------|
| `2026-12-28-composite-panel` (LORDOOLAA/lord-grokking-composite at 3335747) | 108 | 5 | 6 |
| `2026-12-28-threshold-panel` (LORDOOLAA/lord-threshold-invariance at 75d787b5) | 84 | 7 | 7 |

Thirteen events, eleven clusters. Four clusters had an artefact a guard could be
run against, and those four are `applied`: the guard exists, the replay accepts
it, and the fix commit that a human wrote is the control that it passes on.

| cluster | guard | what the control is |
|---------|-------|---------------------|
| `abstract-number-no-computation` | `02-section-reviewer/scripts/construction_trace.py` | the abstract and `code/keff.py` at 9d5a489, after b44c6cf |
| `table-cell-count` | `06-figures-tables-reviewer/scripts/tablecheck.py` | Table 1 after b44c6cf, and Table 2, untouched |
| `p-value-resolution` | `03-statistics-reviewer/scripts/pvalue_resolution.py` | the corrected claims after 17a198f |
| `pin-all-manuscripts` | `01-panel/scripts/pin_instruction.py` | `01-panel/SKILL.md` at HEAD, after 5d2103f |

The other seven are `needs-guard`, each with the reason it is blocked. Three of
them belong to another repository (`cv.py` in `skills/citation-audit`, the
integrity scan in `vendor/science-skill`), two need a runner that a single agent
cannot provide, one needs a fixture that does not exist yet, and one needs a
scored pre-registration to test a new seat against.

## What is missing, in the order it should be fixed

1. **A runner for the panel.** Two of the thirteen events are the same structural
   fact: the panel is written for seven parallel reviewers and is run by one
   agent. No edit to the text fixes that. Either the panel gets a dispatch mode
   that runs one agent per seat, or its README says plainly that a single-operator
   run is a sequential approximation, which the two run records then confirm.
2. **A fixture for the two citation failures.** They are the only failures with a
   named fix that this repository cannot test, because the engine lives in another
   skill. A recorded response cache would make `cv.py audit` replayable offline.
3. **More runs, and not only panel runs.** Eleven clusters from two runs of the
   same skill is a narrow sample. The loop is cheap to feed: any stage that writes
   a record is a data point, and a stage that writes none is invisible.
4. **A per-claim check registry.** Eight of the composite run's tool calls were
   throwaway recomputations. Each one is a check that should live with the seat
   that owns the claim, and none of them does.

## Applying a proposal

The order is deliberate and short:

1. `python3 skills/retro/scripts/retro.py` - read the proposal.
2. Write the guard and the checklist line in the target skill.
3. `python3 skills/replay/scripts/replay.py run --proposal <cluster>` - accept or
   reject, with the evidence in `skills/replay/results/`.
4. Apply the edit, and add a line to the skill's own CHANGELOG saying which
   cluster caused it and which check now guards it.

Step 4 is the one a person does. Nothing in this loop writes to a skill.
