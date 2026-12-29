<!-- Written for this repository, not copied from anywhere. The vendored skills that link
     here were taken from pedrohcgs/claude-code-my-workflow at fe707746, where the rule
     lives in `.claude/rules/r-code-conventions.md`; that file is the one they cite, and this is the core's own statement
     of the same rule, cut to what those skills actually need. -->

# R code conventions

The standards every `.R` file in a project follows. They exist so that a reader can rerun a
script from a clean checkout without asking the author anything.

## Header

Every script opens with a block naming: the project, what the script does, its inputs, its
outputs, and the date it was last run against the data it names. A script with no header is
unfinished.

## Libraries

- All `library()` calls at the top of the file, in one block, before any code.
- No `install.packages()` in a script that produces a result. Record the versions instead
  (`sessionInfo()` or `renv.lock`) next to the output.
- No `require()` inside a function; a missing package should fail loudly at load time.

## Paths

- No `setwd()`. Ever. A script that changes the working directory cannot be sourced by
  another script.
- Every path is relative to the project root, built with `here::here()` or an explicit
  `file.path()` from a single root constant declared once at the top.
- No absolute paths, including `/tmp/...` and `~/...`: an absolute path is a claim about
  someone else's machine.
- Inputs are read from a named data directory; outputs are written to a named output
  directory. Nothing is written next to the source file.

## Randomness

- One seed per script, set once, immediately before the first random draw, and printed in
  the log.
- A seed inside a loop that is meant to be reproducible is a bug unless the loop is
  explicitly generating independent streams; in that case use `withr::with_seed()` or
  `parallel::nextRNGStream()` and say why.

## Numerical discipline

- Do not round intermediate results. Round once, at presentation.
- Do not compare floating point numbers with `==`; use a tolerance and say what it is.
- Where a result is a sum or an inversion, say what happens when the input is near-singular,
  and check it (`kappa()`, condition numbers, a warning branch) rather than trusting it.
- Report the package versions used for estimation in the output, not only in the console.

## Naming

- Objects are named for what they hold (`fit_ols`, `df_analysis`), not for their type
  (`model1`, `data2`, `tmp`).
- Files are numbered when they run in order (`01-clean.R`, `02-estimate.R`), and the order
  is the order in the README.

## What a script must leave behind

A log or console capture, the objects it wrote, and a line saying whether it ran to
completion. A script that fails silently at line 200 and still writes a partial table is
worse than one that stops.
