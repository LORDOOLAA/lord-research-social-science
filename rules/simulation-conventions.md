<!-- Written for this repository, not copied from anywhere. The vendored skills that link
     here were taken from pedrohcgs/claude-code-my-workflow at fe707746, where the rule
     lives in `.claude/rules/simulation-conventions.md`; that file is the one they cite, and this is the core's own statement
     of the same rule, cut to what those skills actually need. -->

# Simulation conventions

The contract a simulation study has to satisfy before its numbers can be reported. The
skills that cite this file (`simulation-study`, `power-analysis`) run Monte Carlo studies
and then make claims about them; this is what makes the claim admissible.

## 1. The contract

Before the first replication, write down and keep in the script header:

- **DGP.** The data-generating process in enough detail that a reader can reimplement it:
  every parameter, every distribution, the sample size, and what is held fixed across
  replications.
- **Truth.** The estimand's true value under that DGP, and how it was derived: closed form,
  numerical integration, or a large-run reference. "The mean of the estimates" is not a
  truth.
- **Estimator.** The estimator under test, named with the package and version that
  implements it, and any tuning it needs.
- **Replications.** The number, the seed policy, and the seed itself.
- **Claim.** What the study is meant to establish: consistency, coverage, size, power,
  bias, or a comparison between estimators.

A run without all five is a pilot. Label it as one.

## 2. The assumption regime, and the firewall

Every replication is generated under a named regime: the set of assumptions the estimator
is entitled to rely on. Typical regimes are normal errors, homoskedasticity, no serial
correlation, correct functional form, no measurement error.

A run is **in-assumption** when the data satisfy the estimator's own assumptions and
**out-of-assumption** when at least one is violated. The regime of every run is recorded
in its output, not inferred afterwards.

The firewall: **an out-of-assumption run never supports an in-assumption claim, and an
in-assumption run never supports a robustness claim.** Concretely:

- Consistency, valid analytic standard errors, nominal coverage, and shipping an estimator
  as a default may be claimed only from in-assumption runs.
- Bias under misspecification, robustness, breakdown, and "what happens when the
  assumption fails" may be claimed only from out-of-assumption runs.
- A comparison between two estimators is only admissible when both were run under the same
  regime with the same seeds.

The firewall applies to presentation, not only to analysis. Every table and figure carries
the regime in its caption, and where a table mixes regimes, the regime is carried per row.
A number whose regime is missing is a number that cannot be used.

## 3. Monte Carlo error

Every reported quantity comes with its Monte Carlo standard error (MCSE), computed from the
replications, not assumed from a formula that does not apply to the statistic.

- Report estimates as `value (MCSE)` or with an interval built from the MCSE.
- Do not report more significant digits than the MCSE supports: if MCSE is 0.003, three
  decimals is the limit.
- Choose the replication count from the MCSE you need, before running, and say so. A
  replication count chosen after looking at the results is a selection effect.
- Where a quantity is a proportion (coverage, rejection rate), the MCSE is the binomial one
  and the number of replications must be large enough for it to be small relative to the
  distance that matters.

## 4. Size under the null

A simulation that reports power without size is incomplete. Run the null case with the same
DGP, the same replications and the same seeds, and report the empirical rejection rate with
its MCSE. A procedure whose size is not nominal has no interpretable power.

Where the nominal level is 0.05 and the MCSE on the rejection rate exceeds about 0.005, the
study cannot distinguish a correct procedure from a mildly liberal one; say that instead of
claiming calibration.

## 5. What a table must carry

Every simulation table carries, per row: the regime, the estimator, the number of
replications, the estimate, its MCSE, and the truth it is being compared with. Where the
row reports a rate, it carries the nominal level as well. A row missing the truth or the
MCSE is a defect, not a style choice.
