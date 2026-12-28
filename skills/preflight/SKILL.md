---
name: preflight
description: "Run every mechanical checker in this layer over one project and print a single verdict: what passed, what needs fixing, and what must be resolved before submission. Use as the last step before submitting, posting a preprint, or handing a manuscript to a co-author."
metadata:
  origin: original
  stage: submission
  inputs: "a project directory with a manuscript, figure cards, data files and optionally an artefact"
  reports: "one table of checker results and one verdict: PASS, FIX or BLOCK"
  runtime: "python3, standard library only"
---

# preflight

One command, one verdict. Every checker in this layer that can run without judgement is run here, in order, and their gates are combined.

The judgement skills (`deslop`, `number-proof`, `chart-says-so`, `citation-audit`) are not run by this script. They need a reader or a network. Preflight tells you which of them still has to be run by hand for this project.

## How to run it

```bash
python3 scripts/preflight.py --root path/to/project
python3 scripts/preflight.py --root path/to/project --data results/main.csv --artefact code/ --claims code/claims.json
python3 scripts/preflight.py --root path/to/project --json > preflight.json
```

Options: `--manuscript FILE` (repeatable; otherwise every `.md` and `.tex` in the root except README files), `--data FILE` (repeatable, passed to number-audit), `--card FILE` (repeatable; otherwise every `*.card.json` under the root), `--artefact DIR` and `--claims FILE` (passed to repro-check), `--skip slop,number,figure,repro`, `--json`.

Exit codes: `0` pass, `1` something to fix, `2` something blocking.

## How it reports

```
project/
  slop     paper.md              FIX   16 findings, 3 in the abstract
  number   paper.md              HOLD  3 unmatched, 1 arithmetic
  figure   figs/fig2.card.json   HOLD  4 hold, 3 fix
  repro    code/                 FAIL  not reproducible: ece 8.5% off
verdict: BLOCK (2 blocking, 1 fix)
manual: deslop, number-proof (LaTeX only), chart-says-so, citation-audit
```

`--json` returns `verdict`, `results[]` (`checker`, `input`, `gate`, `summary`, `path`), and `manual[]`.

## How the verdict is built

- `BLOCK` if any checker returns `HOLD` or `NOT REPRODUCIBLE`. Something a reader would notice is wrong.
- `FIX` if any checker returns `FIX` or `PARTIAL`. Mechanical problems remain.
- `PASS` if every checker that ran passed. It does not mean the paper is good, only that the mechanical checks found nothing.

A checker with no input is skipped and named in the output, so a missing figure card does not silently read as a pass.

## What the author does next

Fix in this order: blocking, then fixes, then run the manual skills, then submit. Rerunning preflight after each round is cheap; it reads files, it does not call the network.

## What it cannot catch

Everything the individual checkers cannot catch, and one thing more: it only runs the checkers you have inputs for. A project with no figure cards gets no figure checking, and the verdict will not say so beyond the `skipped` line. Read the skipped list before you trust a `PASS`.
