---
name: replay
description: Decide whether a proposed skill edit is an improvement, by running its guard against the artefacts recorded in the run records and checking that the control cases still pass. Accepts an edit only when it finds the recorded defect and stays quiet on the corrected artefact and on a control. Use before applying any retro proposal, and as a regression suite when a seat's checklist changes.
argument-hint: "[--proposal ID | --all] [--tree skills/review-panel]"
license: MIT
---

# replay: the test an edit has to pass

> Written for this repository.

```
python3 scripts/replay.py list
python3 scripts/replay.py run --all
python3 scripts/replay.py run --proposal p-value-resolution
```

## What a replay is, and is not

A replay is **not** a re-run of the agent. No model is called and no reviewer
reads anything. Re-running an agent is not reproducible: the same skill, the same
paper and the same model give a different run, and a "shorter" second run would
prove nothing about the edit.

A replay is the part that can be made deterministic, and it is the part that
decides whether the edit does anything:

- **A behaviour check** runs the guard the edit adds on the artefact the run
  record preserves - the table as it was reviewed, the abstract and the code as
  they were reviewed, the claim as it was reported. The case passes when the guard
  finds the recorded defect. Its control passes when the guard stays quiet on the
  corrected artefact and on a second, untouched artefact from the same paper.
- **An instruction check** runs a lint on the skill text: the version the run used,
  and the version at HEAD. It is used where the fix was to the prose and no
  artefact changes behaviour, and it is labelled as the weaker kind.

## Acceptance

An edit is accepted only when:

1. every case of its check passes, and
2. every control case in the whole suite passes.

The second rule is what stops the pipeline drifting. An edit that makes the
statistics seat noisier is caught when the figures seat's control starts failing,
and nothing is accepted that round. Results are written to `results/<check>.json`
with the verdict, the commands, their exit codes and the output that decided it.

## What a passing replay does not prove

Each check file states it, and the report repeats it:

- that a reviewer will run the guard, or read its finding;
- that the paper has no defect the guard does not look for;
- for a behaviour check, that the guard's arithmetic is right in general - only
  that it separates this defective artefact from this corrected one;
- for an instruction check, anything at all about behaviour.

A replay with no control is not a replay. If a proposal cannot produce a control
artefact, it cannot be accepted, and the proposal says so instead.

## The fixtures

`fixtures/` holds real files, not invented ones: both versions of the manuscript,
the table and the analysis script from `LORDOOLAA/lord-grokking-composite`, both
versions of the panel's pack instruction from this repository, and the claims as
reported and as corrected from `LORDOOLAA/lord-threshold-invariance`. Each check
names the commit its case came from. When a fixture is added, its provenance goes
in the check file.
