<!-- Written for this repository, not copied from anywhere. The vendored skills that link
     here were taken from pedrohcgs/claude-code-my-workflow at fe707746, where the rule
     lives in `.claude/rules/replication-protocol.md`; that file is the one they cite, and this is the core's own statement
     of the same rule, cut to what those skills actually need. -->

# Replication protocol

How a result is compared with the one it claims to replicate, and what counts as
reproduced. The same thresholds apply to R, Stata and Python output.

## The three outcomes

- **Reproduced.** Every reported quantity matches within tolerance, and the sample, the
  specification and the estimator match.
- **Reproduced with a documented difference.** The numbers match within tolerance, but
  something else differs: a package version, a dropped observation, a rounding rule. The
  difference is named and its effect on the reported quantity is shown.
- **Not reproduced.** A quantity falls outside tolerance, or the specification cannot be
  recovered from the materials.

Only the first two are replications. The third is a finding, and it is reported as one.

## Tolerances

- **Exact arithmetic** (sums, counts, ratios of integers, closed-form quantities): relative
  difference at most 1e-9, or exact equality where the quantity is an integer.
- **Iterative estimation** (optimisers, MCMC, GMM, bootstraps with the same seed):
  relative difference at most 1e-4, and the same sign and significance.
- **Published tables** (rounded to a fixed number of digits): equality after applying the
  published rounding. A published 0.43 is matched by 0.4296, not by 0.4321.
- **Anything with a Monte Carlo component**: within two Monte Carlo standard errors, and
  the MCSE is reported next to the comparison.

A tolerance chosen after seeing the difference is not a tolerance.

## What must be compared

Every table and figure the original reports, not a selection. Where a table cannot be
reproduced because the data are restricted, say so per table rather than omitting it.

## Reporting a difference

For each quantity that differs: the published value, the reproduced value, the absolute and
relative difference, the tolerance it was tested against, and the most likely cause. "Close
enough" is not a report.

## What a replication package must contain

The code that produces every number, the data or the instructions to obtain it, the
versions of every package used, a README that maps each table and figure to the script that
makes it, and a statement of what was and was not reproduced. A package that runs but
cannot be mapped to the paper is not a replication package.
