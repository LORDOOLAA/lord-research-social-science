---
name: repro-check
description: "Check whether an artefact can actually be rerun: seeds set and recorded, dependencies pinned, data availability statement true, run instructions that work, no absolute paths, and reported numbers that the code reproduces. Static audit by default; with --run it executes the command and compares the printed metrics to the claims file. Use before submitting a paper with a code release, or when reviewing someone else's artefact."
metadata:
  origin: original
  stage: artefacts, reproducibility
  inputs: "artefact directory; optional claims.json with reported numbers"
  reports: "R01-R12 with severity, the failing file and line where there is one; REPRODUCIBLE / PARTIAL / NOT REPRODUCIBLE"
  runtime: "python3, standard library only"
---

# repro-check

A reproducibility claim is a promise that someone else can get your numbers. This checks the promise against the artefact: are the seeds set and written down, are the dependencies pinned, does the data availability statement point at files that exist, do the run instructions work, and does the code still print the numbers in the paper.

The static half runs offline and needs nothing but the directory. The dynamic half runs your command, so it is opt-in.

## What it checks

| Id | Check | Severity |
|---|---|---|
| R01 | A seed is set in the code, and the value is recorded somewhere outside the code | FAIL / WARN |
| R02 | Determinism flags set where a GPU or threaded library is used | INFO |
| R03 | An environment file exists, and its dependencies are pinned | FAIL / WARN |
| R04 | A lockfile or a recorded `pip freeze` | INFO |
| R05 | A data availability statement, and every path it names exists | WARN / FAIL |
| R06 | Run instructions that name a real entry point | FAIL |
| R07 | No absolute paths from the author's machine | WARN |
| R08 | Results artefacts present | INFO |
| R09 | The Python version is pinned | INFO |
| R10 | A README that says what the artefact is | WARN |
| R11 | Data files referenced by configs exist and are not empty | FAIL |
| R12 | The git commit is recorded | INFO |
| D01 | The run command exits zero | FAIL |
| D02 | Each claimed metric is printed | FAIL |
| D03 | Each printed metric matches the claim within tolerance | FAIL |

## How to run it

```bash
python3 scripts/reprocheck.py path/to/artefact
python3 scripts/reprocheck.py path/to/artefact --claims path/to/claims.json
python3 scripts/reprocheck.py path/to/artefact --claims claims.json --run "python3 train.py --seed 0"
```

Options: `--run CMD` (execute this command in the artefact directory; without it nothing is executed), `--timeout SECONDS` (default 900), `--json`, `--rel-tol` (default from the claims file, else `0.001`).

Exit codes: `0` reproducible, `1` partial, `2` not reproducible or bad input.

## The claims file

```json
{
  "metrics": {"accuracy": 0.741, "ece": 0.047},
  "rel_tol": 0.002,
  "command": "python3 train.py --seed 0"
}
```

`metrics` are the numbers as printed in the paper. The script looks for `accuracy: 0.741` or `accuracy=0.741` in the run output, so the artefact has to print its results, not only save them. If it saves them, add a small `print` or point `--run` at a command that does.

`examples/artefact/` fails on data availability and on a metric that does not reproduce; `examples/clean-artefact/` passes.

## How it reports

```
artefact/
  FAIL R01  no seed set in any code file; results cannot be tied to a run
            Fix: seed random, numpy and the framework, and record the value in the README or a config
  WARN R03  requirements.txt has 1 unpinned dependency (pandas)
            Fix: pin every dependency to the version you ran
  FAIL R05  data availability says data/train.csv but that path does not exist
            Fix: ship the file, or correct the statement
  FAIL D03  ece: printed 0.051, paper says 0.047 (8.5% off, tolerance 0.2%)
            Fix: rerun and update the paper, or find what changed since the reported run
reproducibility: NOT REPRODUCIBLE (3 blocking, 1 fix)
```

`--json` returns `verdict`, `checks[]` (`id`, `severity`, `message`, `fix`, `evidence`), and, when run, `metrics[]` with `name`, `claimed`, `printed`, `rel_diff`, `pass`.

## What the author does next

1. Fix every `FAIL` in R01, R03, R05, R06, R11. Those are the ones that stop a reader cold.
2. Fix the `WARN`s, which are the ones a reviewer writes a paragraph about.
3. Run with `--run` and get D03 to pass. If a metric cannot be reproduced, the paper says so, or the artefact is not ready.
4. Record the commit hash in the README (R12) and put the artefact on a DOI-bearing archive. A GitHub link to a moving branch is not an artefact.

## What it cannot catch

- **An environment that works on your machine only.** It checks that versions are pinned, not that the pins resolve on another platform.
- **Nondeterminism the seed does not fix.** Thread counts, cuDNN kernels, and data-loader order can change the last digit even with a seed set. If D03 is off in the third decimal and everything else passes, look there.
- **A run that takes six hours.** `--run` is meant for the reported experiment or a fast subset. Use `--timeout` and a `--smoke` flag in your own script if the full run is long.
- **Data licences and privacy.** It checks that data exists, not that it may be redistributed.
- **Whether the metric is the right metric.** It compares the number the paper reports to the number the code prints. If both are the wrong measure, this passes.

## Safety

`--run` executes a command from the artefact in a shell, with the artefact as working directory. Run it on code you trust, in a container or a virtual environment. The static checks execute nothing and are safe on any directory.
