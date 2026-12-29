<!-- Written for this repository, not copied from anywhere. The vendored skills that link
     here were taken from pedrohcgs/claude-code-my-workflow at fe707746, where the rule
     lives in `.claude/rules/stata-code-conventions.md`; that file is the one they cite, and this is the core's own statement
     of the same rule, cut to what those skills actually need. -->

# Stata code conventions

The discipline every `.do` file follows, so a replication package can be rerun from the
raw data without a conversation with its author.

## Files and order

- Numbered `.do` files in `scripts/stata/`: `01-...do`, `02-...do`, and so on, run in order.
- One master file (`00-master.do` or the first numbered file) that runs every step in order
  and stops on the first failure.
- Each file does one thing: build, clean, estimate, or export. A file that does two of
  those is split.

## Header

Every `.do` file opens with: what it does, its inputs (file names, not paths), its outputs,
the Stata version, and the date it was last run.

## Paths and data

- No absolute paths and no `cd` to a personal directory. One global at the top of the master
  file sets the project root; everything below it is relative.
- Raw data is never modified in place. Cleaning writes a new file and says what it changed.
- Every dataset written carries the date and the script that made it, in a note or a
  characteristic.

## Logging

- Every file opens a log in `output/logs/` and closes it at the end.
- A file that errors leaves its log behind: do not delete the log on failure.

## Estimation and export

- The estimation sample is defined once, in one place, and the count is reported
  (`count if e(sample)`) next to every table that uses it.
- Tables are exported from the estimation output, never retyped. One command per table, and
  the command sits in the `.do` file that ran the model.
- Standard errors are named (robust, clustered, bootstrapped) in the table itself, not only
  in the code.

## Determinism

- `set seed` once per file that draws random numbers, and record the value.
- `set sortseed` where sorting affects ties.
- `version` is set at the top of the master file so a future Stata reads the file the way
  it was written.

## Tolerance

A replication is compared with the published result under `replication-protocol.md`: the
same tolerance applies to Stata output as to R and Python output, and a deviation is
reported with the number that deviated, not summarised as "close".
