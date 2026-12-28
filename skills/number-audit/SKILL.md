---
name: number-audit
description: "Check every number in a manuscript's abstract, introduction and body against the tables and data files that are supposed to contain it, with file and line for every mismatch. Handles Markdown, plain text and Word-exported text; for LaTeX use the vendored number-proof (paper-proof) skill, which also reads .bib and follows \\input. Use before submission, camera-ready, or any time a number was edited by hand."
metadata:
  origin: original
  stage: writing, results
  inputs: "manuscript (.md, .txt), data (.csv, .tsv, .json), markdown tables inside the manuscript"
  reports: "unmatched numbers, stale abstract numbers, broken arithmetic; file:line for each"
  runtime: "python3, standard library only"
---

# number-audit

The number in the abstract was right in March. The table was rerun in April. Nobody changed the sentence. This finds that.

It does one thing: every numeric token in the prose is matched against the numbers that exist in the data and tables the paper points at. A number that matches nothing is reported with its line, the sentence it sits in, and the nearest real values, so the author can see whether it is stale, mistyped, or a value that was never in a table.

## What it checks

**Coverage.** Each number in the prose is either present in a data source (a markdown table in the same document, a CSV or TSV, or a JSON file) or reported as unmatched. Matching is rounding-aware: text saying `0.87` matches a table cell holding `0.8712`.

**Staleness.** A number that appears in the abstract and nowhere else in the paper is the classic stale result. Reported separately, because it is the one a reviewer quotes back at you.

**Arithmetic.** Claims of the form "from 71.2% to 76.4%, a 5.2% gain" are recomputed. A change of 5.2 points written as 5.2% is caught and named as the percentage-point error it is.

**Direction.** "a 5.2% reduction" where the values went up is caught by the sign check in the same pass.

## How to run it

```bash
python3 scripts/numberaudit.py paper.md --data results/main.csv --data results/ablation.json
python3 scripts/numberaudit.py paper.md --data results.csv --json > numbers.json
python3 scripts/numberaudit.py paper.md --data results.csv --allow allow.txt
```

Options: `--data FILE` (repeatable; `.csv`, `.tsv`, `.json`), `--no-doc-tables` (ignore markdown tables inside the document), `--allow FILE` (one regex per line for numbers that are legitimately not in a table, such as hyperparameters), `--tol` (absolute tolerance override), `--json`.

Exit codes: `0` pass, `1` findings, `2` bad input.

`examples/paper.md` fails, `examples/stale-abstract.md` shows the stale-abstract case, and `examples/clean.md` passes with `--data examples/clean-results.csv`.

## How it reports

```
paper.md:7  HOLD  arithmetic     "improves accuracy from 71.2% to 76.4%, a 5.2% gain"
                  (76.4 - 71.2) / 71.2 = 7.30%, not 5.2%; and 5.2 is the change in points
paper.md:9  FIX   unmatched      0.913
                  nearest: 0.904 (results/main.csv row 12, column accuracy), delta 0.009
paper.md:3  HOLD  stale-abstract 76.4
                  in the abstract only; the body reports 74.1 (Table 1)
```

Then a count: numbers checked, matched, unmatched, and a gate. `PASS` when every number matches, `FIX` when some are unmatched, `HOLD` when the abstract is stale or the arithmetic does not work.

`--json` returns `gate`, `findings[]` (each with `kind`, `file`, `line`, `text`, `detail`, `severity`) and `counts`.

## What the author does next

1. Every `stale-abstract` finding: open the table, take the current value, edit the sentence. Do not edit the table to match the sentence.
2. Every `arithmetic` finding: recompute from the two values in the sentence, and decide whether the sentence wants a relative change (a percentage) or an absolute one (points).
3. Every `unmatched` finding: either the number belongs in a table (add it, or cite the table), or it is a parameter that lives in the code (add it to the allow file with a comment saying where it comes from).
4. Re-run until `PASS`. Then run `number-proof` on the LaTeX source, which catches the cases this cannot: bold cells that are not the best in their column, averages that are not the mean of their row, `\ref` to a label that does not exist.

## What it cannot catch

- **A number that is in the table and still wrong.** If the table says 74.1 and the true value is 76.4, the prose matches the table and this passes. Correctness of the table is `repro-check`'s job.
- **A number whose meaning is wrong.** "3.1x faster" when the metric is accuracy per second is a semantic error. It matches a real value and passes.
- **Excel and Word files directly.** Export to CSV, or paste the table into the manuscript as a markdown table.
- **Numbers inside images.** A value printed on a figure is not read; that is `figure-check`'s caption check and a human's eye.
- **Units.** It matches magnitudes, not units. `0.87 s` and `0.87%` both match `0.87`. Read the units yourself, or let `figure-check` do it for figures.

## Inputs it understands

| Input | What is read |
|---|---|
| `.md`, `.txt` | prose; pipe tables as data when `--doc-tables` is on (default) |
| `.csv`, `.tsv` | every numeric cell, with row number and column name |
| `.json` | every number, with its path (`results.accuracy[3]`) |

LaTeX sources are not parsed here. Use `number-proof` for `.tex`, and this skill for the Markdown drafts, READMEs, and Word exports that sit beside it.
