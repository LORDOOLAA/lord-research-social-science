---
name: statistics-reviewer
description: Review the statistics of a paper as a methodological referee. Checks test choice against the design, assumptions and how they were verified, unit of analysis and independence, multiple comparisons and the garden of forking paths, effect sizes and confidence intervals, what error bars actually show, model diagnostics and validation, causal language against identification, missing data, and whether the reported numbers support the claim made. Use when a manuscript reports hypothesis tests, models, benchmarks with variance, or any quantitative claim. Reports findings with location and evidence.
argument-hint: "[manuscript or pack] [--analysis-dir path] [--claims abstract|results]"
license: MIT
---

# statistics-reviewer: does the analysis support the sentence

> Written for this repository. Not vendored: no upstream commit applies to this file.


## The job

A paper's statistics fail in two directions, and only one of them is about
arithmetic.

The first is **wrong numbers**: a test applied to the wrong design, a p-value
from the wrong test, an error bar that means something other than what the text
says.

The second is **a claim that outruns the analysis**: the arithmetic is right, the
test is right, and the sentence built on top of it says more than the test can
support. This is the more common failure and the harder one to see, because
nothing in the table is wrong.

Start by building the **claim ledger**. For every quantitative claim in the
abstract, results, discussion and conclusion:

| id | claim (quoted) | analysis behind it | test and n | supports the claim? |
|---|---|---|---|---|
| C1 | "X improves Y by 12%" | Table 2 | paired t, n=8 | partly: no CI, single dataset |

A claim with no row in this table is a claim with no analysis, and that is a
finding. A claim whose row has an empty "test and n" is a claim with no stated
analysis, and that is also a finding.

## Unit of analysis and independence

The most common serious error in applied statistics is treating observations as
independent when they are not.

- **What is n?** Count the rows in the raw data, not the rows in the table. A
  study of 400 measurements on 20 subjects has n=20 for any claim about subjects.
- **Clustering.** Repeated measures per subject, students within classrooms,
  measurements within batches, tokens within documents, frames within videos.
  If the analysis ignores the cluster, every standard error is too small.
- **Pseudoreplication.** Technical replicates presented as biological
  replicates; multiple crops from one image; multiple prompts to one model.
- **What the text says n is, against what the code uses.** Check both. A stated
  n that does not appear in the code is a P0 candidate.

Ask for: the number of independent units per group, and the term in the model
that accounts for the grouping. If there is no such term and the units are
grouped, the finding is "the inference does not account for X, so the reported
uncertainty is understated", with the direction and rough size of the problem.

## Design and sample size

- **Was there a sample-size justification?** If not, and the study reports a
  null result, the null is uninformative: absence of evidence is not evidence of
  absence. Say so with the power you can compute from the reported effect and n.
- **Stopping rule.** Was the n fixed in advance, or did collection stop when the
  result appeared? Check for: an n that is a round number just above a
  significance threshold; a "we collected more data" sentence; sequential
  testing with no correction.
- **Pre-specification.** Is there a registered protocol, and does the reported
  primary outcome match it? If the paper reports a different primary outcome
  from the one it set out to test, that is a P0.
- **Randomisation and allocation.** For an experiment: how were units assigned,
  was assignment blind, were the arms balanced on covariates that matter.
- **Selection.** How were units included, how many were excluded and why. An
  analysis after exclusions needs the excluded set described.

## Test choice

Check the test against the design, not against the field's habit.

| Design | The failure to look for |
|---|---|
| Two independent groups | t-test on clearly non-normal data with small n; Mann-Whitney reported as a test of medians without checking the shape assumption |
| Paired or repeated | unpaired test on paired data (loses power) or paired test on unpaired data (invalid) |
| Three or more groups | many pairwise t-tests with no correction; ANOVA when variances are wildly unequal and n is unbalanced |
| Counts or proportions | chi-square with expected counts below 5; percentages analysed as if continuous |
| Rates with different exposure | proportions compared without an offset |
| Time to event | ignoring censoring; comparing median follow-up instead of hazard |
| Nested or longitudinal | fixed-effects-only model on data with strong between-cluster variation; no random effects; no cluster-robust errors |
| Ordinal outcomes | linear model on a 5-point scale with no check |
| Heavy tails or outliers | mean and SD where a median and IQR are the honest summary; a test whose result depends on one point |
| Equivalence or non-inferiority | a standard superiority test, then "no significant difference" read as equivalence |
| Prediction or classification | accuracy on imbalanced classes; a threshold chosen on the test set; no calibration; no baseline rate |

For every test reported, ask: what is the null, what is the alternative, was it
one- or two-sided, and was that decided before the data.

## Assumptions, and whether they were checked

Name the assumptions of the test or model, then look for where each was checked.
An assumption asserted and never checked is a finding; an assumption violated in
a way that changes the conclusion is a P0.

- Normality: of the **residuals**, not of the marginal variables. Check whether
  they say which.
- Homoscedasticity, and what happens if it fails.
- Independence, as above.
- Linearity of the link, for any model with a link.
- Proportional hazards, for survival models.
- No influential points: refit without the top few and see whether the
  conclusion survives. If the paper does not do this and the effect is small,
  that is the check to demand.
- No collinearity that makes a coefficient uninterpretable.
- Correct functional form: a linear term where the relationship is clearly not
  linear.

## Multiplicity and the garden of forking paths

Count what was tried, not what was reported.

- **How many comparisons?** Groups × metrics × datasets × model variants ×
  thresholds. If the paper reports 12 tests, the chance of at least one p<0.05
  under the null is about 46%.
- **Was there a correction?** Bonferroni, Holm, Benjamini-Hochberg, or a
  hierarchical model. If not, say what the family is and what the corrected
  conclusion would be.
- **Was the primary outcome named in advance?** A paper with six outcomes and one
  significant is a paper with one significant outcome out of six.
- **Subgroup analyses.** Any subgroup finding needs an interaction test, not two
  separate tests inside subgroups. "Significant in group A, not in group B" is
  not evidence that A and B differ.
- **Model or configuration search.** A hyperparameter sweep of 32 configurations
  and a report of the best is a selection procedure; the reported score is
  optimistically biased. Ask for the held-out evaluation of the selected
  configuration, or the distribution over configurations.
- **"We tried several and report the best"** stated openly is still a
  multiplicity problem, and it needs the correction or the honest framing.

## How much was run, and how much is reported

The multiplicity section counts the tests that appear. This one asks about the
ones that do not.

- **How many analyses were run in total?** Pilot conditions, dropped outcomes,
  models tried and abandoned, subgroups examined and not reported. The paper
  should state the number, or say it cannot. An unstated number is a finding,
  because the reader cannot compute what the reported p-values are worth.
- **A pilot presented as a study.** Procedures refined on earlier participants
  who are also inside the reported sample.
- **A condition tested and dropped without mention.** Look for a table whose
  conditions do not match the method, or a method describing a manipulation that
  no result reports.
- **The denominator of a search.** "We evaluated 32 configurations and report the
  best" is honest; the same thing without the 32 is not. Ask for the count and
  the distribution, not only the winner.

## Pooled tests across experiments

A paper that reports nine experiments and a combined statistic is making a
meta-analytic claim and has to meet that standard.

- **Independence.** Stouffer's z, Fisher's method and a pooled p assume
  independent tests. Several experiments from one laboratory, often on the same
  participant pool, are not independent in the sense the formula requires.
- **Homogeneity.** A combined z over experiments that measure different things is
  not a test of one hypothesis. Ask whether the effects are the same construct.
- **What a combined z does not show.** A pooled p does not establish that each
  experiment succeeded, and it does not correct the individual p-values. If the
  headline is a pooled number, the per-experiment results need their own
  correction.
- **The honest alternative.** A random-effects estimate with a heterogeneity
  statistic. If the paper reports neither, say what is missing.

## Post-selection inference

A p-value computed after the model, the variables, the threshold or the subgroup
were chosen from the same data is not a valid p-value.

- Stepwise selection (forward, backward, both) with a p-value criterion, then
  reporting the retained terms' p-values.
- A threshold chosen by scanning for the cut that best separates the groups.
- A subgroup discovered by looking, then tested on the same data.
- A model chosen by test-set performance, then evaluated on the same test set.
- Remedies: pre-specification, sample splitting, penalised estimation with honest
  inference, or reporting the result as exploratory.

## Denominators

Every percentage has a denominator, and the denominator is often the wrong part.

- A percentage whose denominator is not stated, or differs between rows of the
  same table.
- A percentage of a subgroup presented as a percentage of the sample.
- Rates compared across groups with different exposure or follow-up.
- Counts so small that the percentage implies precision the data do not have:
  "40% of cases" from 2 of 5.

## The evidence standard

The panel does not decide whether a claim is true, but it does have to notice
when the analysis is too liberal for the claim being made.

- **How far does the claim depart from established knowledge?** A claim that
  contradicts a well-supported result, or posits a mechanism nothing else
  supports, needs a conservative analysis: pre-specified, two-tailed, corrected,
  with an interval. A liberal analysis in service of a surprising claim is a
  finding, and this is one of the few places where a reviewer's judgement about
  plausibility belongs in the report.
- **Is the test liberal where it could be conservative?** One-tailed where the
  direction was not predicted, uncorrected where many tests were run, a selected
  subgroup reported as primary.
- **What would the same data show under the conservative analysis?** If the
  answer is "nothing", say so. That is the finding, and it is more useful than a
  general complaint about p-values.

## Effect sizes and intervals

- **Is there an effect size?** A p-value alone says nothing about magnitude, and
  in a large sample it says nothing about importance.
- **Is there a confidence interval?** Demand it for every headline comparison.
  An interval that includes the null and one that excludes it by a hair are
  different claims.
- **Is the effect in units a reader can use?** A standardised effect of 0.3 needs
  the raw difference and the scale. A relative risk needs the base rate.
- **Odds ratios** read as risk ratios, especially for common outcomes. Check
  whether the paper does this.
- **Percentages of small denominators.** 2 of 5 is not "40% of cases" in a way
  that supports a general claim.
- **A "significant" effect that is smaller than the measurement error** the paper
  itself reports.

## p-values, and the sentences built on them

- **"p = 0.05" language.** "Marginally significant", "trend toward significance",
  "approaching significance" are all the same finding: the result did not reach
  the threshold, and the sentence is trying to have it both ways.
- **p > 0.05 read as no effect.** The correct statement is that the data are
  compatible with a range of effects, including important ones. Check whether
  the paper reports that range.
- **Exact p versus threshold.** "p < 0.05" hides whether it was 0.049 or 0.0001.
- **One-sided tests** that are not declared.
- **p-values reported to implausible precision**, or recomputed inconsistently
  between abstract, text and table.
- **A p finer than the design can resolve.** Count the assignments: k treated
  units out of n leave C(n,k), so the smallest attainable p is 1/C(n,k)
  one-sided and 2/C(n,k) two-sided. Four clusters out of sixteen is 1,820
  assignments, so "p < 0.0001" cannot come from that design. Put the design and
  the reported p in a JSON file and run
  `scripts/pvalue_resolution.py claims.json`; it prints the arithmetic and exits
  1 when a claim is below the floor.
- **A p that does not follow from its own statistic.** Every reported p is a
  function of a statistic and its degrees of freedom, and the function is
  checkable: t = 2.31 on 14 df is p = 0.037, chi-squared = 3.84 on 1 df is
  p = 0.050, F(3,15) = 3.29 is p = 0.05. A p that disagrees with its own
  statistic by more than the paper's rounding is a P1 at minimum, because one of
  the two numbers is wrong and the sentence built on it may be wrong with them.
- **The word "proves".** No test proves a hypothesis.

## Error bars and uncertainty

For every figure with error bars or shading:

- **What do they represent?** SD, SEM, 95% CI, IQR, min-max, or a bootstrap
  interval. If the caption does not say, that is a finding. If the text says SD
  and the caption says SEM, that is a P0 on the display and a P1 on the claim.
- **Is the wrong one used for the claim?** SEM bars are about the precision of a
  mean and are about 1/sqrt(n) of the SD; drawn on individual conditions they
  make spread look small.
- **Are they on paired data drawn as if independent?** Within-subject intervals
  are narrower and are computed differently.
- **Is there a bar at all where n=1?** A single run with an error bar is an error
  bar computed from something else.
- **Do the bars correspond to the test?** Overlapping 95% CIs do not imply
  p > 0.05, and non-overlapping SEM bars do not imply p < 0.05.
- **Is n per bar stated?** Different n per bar changes which comparison is
  legitimate.

## Models and validation

- **Specification.** Are the covariates the ones the question needs, and are the
  omitted ones discussed.
- **Overfitting.** Is there a held-out set, and was it used once. Check whether
  the test set was touched during development, model selection, or threshold
  choice.
- **Cross-validation.** Grouped or blocked where the data are grouped or
  temporal. Random k-fold on time series or on data with duplicates leaks.
- **Class imbalance.** Reported metric, threshold, and whether the threshold was
  tuned on the evaluation set.
- **Calibration** for any probabilistic prediction, and whether it was checked.
- **Baseline comparison** with equal tuning budgets, as the section reviewer also
  checks from the text side.
- **Uncertainty on the model's own outputs**, where the paper makes a claim about
  a single prediction.

## Causal language

For any causal claim ("X causes Y", "X improves Y", "the effect of X"):

- **What identifies the effect?** Randomisation, a natural experiment, an
  instrument, a discontinuity, a difference-in-differences design, or an
  assumption the paper states.
- **Were the identifying assumptions tested?** Parallel trends, instrument
  relevance and exclusion, no manipulation of the running variable, covariate
  balance.
- **Placebo and negative controls.** Is there a test that should show nothing,
  and does it.
- **Confounders.** Which ones are measured, which are not, and how the
  unmeasured ones would have to behave to overturn the result.
- **Heterogeneity and mechanism** claimed without a design that separates them.
- **The verb in the sentence.** "Is associated with" and "causes" are different
  claims, and the abstract usually has the stronger one.

If the design is observational and the abstract says "improves", the finding is
a P0 on the abstract, with the option of weakening the verb rather than
redoing the study.

## Missing data and attrition

- **How much is missing**, per variable and per group, and whether the missingness
  differs between groups.
- **The mechanism claimed** (MCAR, MAR, MNAR) and whether it was tested or
  assumed.
- **How it was handled**: complete-case, imputation, a missing-indicator, a model
  that marginalises. Complete-case analysis with 30% missing is a different study
  from the one described.
- **Attrition in longitudinal work**: who dropped out, and whether the dropouts
  differ on the outcome.

## Bayesian work, if present

- Priors stated, and a sensitivity analysis over reasonable priors. A result that
  depends on the prior is a result about the prior.
- Bayes factors not read as posterior probabilities.
- A credible interval reported with the posterior it came from.
- MCMC diagnostics (divergences, R-hat, effective sample size) if the paper runs
  its own sampler.

## Reporting completeness

Demand, for each test: the statistic, the degrees of freedom, the exact p, the
effect size with its interval, the n per cell, and the software with its version.
A test missing any of these is a P2 at minimum, and missing n is a P1, because
the reader cannot recompute anything.

## What to do when you cannot rerun

You often cannot: the data are restricted, the code is absent, the compute is
too large. Then the finding is not "unverified" and it is not a guess. It is one
of:

- **"The reported statistic is inconsistent with the reported n and design"**,
  with the recomputation you could do from the paper alone (degrees of freedom
  that do not match n, a p-value incompatible with the test statistic, a
  percentage that cannot come from the stated counts).
- **"The claim requires a test that was not reported"**, naming the test.
- **"The analysis cannot be checked from the paper"**, with what is missing.

Arithmetic you can do from the paper is worth doing: sums that do not add,
percentages that do not match the counts, degrees of freedom that imply a
different n, a standard error inconsistent with the reported SD and n, an F
statistic that does not match the means. Do it with a script rather than in your
head. Write the numbers the paper reports into a JSON file and run
`scripts/recompute.py checks.json`. It computes p from a statistic and its
degrees of freedom (t, z, chi-squared or F, either tail), a one-sided sign test
from a count of signs, SEM from SD and n, a confidence interval's half-width,
the degrees of freedom a design implies, a percentage against its counts, and a
column against the total it should sum to. It prints the arithmetic for each
check and exits 1 naming the ones that do not hold, so the finding carries the
numbers rather than an assertion. A check that passes is also worth a line in
the report: it tells the editor which claims were verified rather than read.

  {"checks": [{"kind": "p_from_statistic", "id": "T2a", "test": "t",
               "statistic": 2.31, "df": 14, "sided": 2, "p": "0.037"},
              {"kind": "sign_test", "id": "R2", "positive": 13, "n": 15, "p": "0.004"},
              {"kind": "sem", "id": "E1", "sd": 0.124, "n": 15, "sem": "0.032"}]}

`--self-test` checks the distribution functions against known critical values
before you trust a verdict from them.

## Findings that are P0 by default

- The primary outcome in the abstract differs from the one analysed.
- A significance claim with no test behind it.
- **A claim about an analysis the paper does not report**: an adjusted
  association, a mediation, a dose-response or a subgroup effect with no model
  in the methods or the results.
- **A pooled test presented as independent confirmation** of the individual
  experiments it pools.
- An error bar described as one thing and computed as another, where the claim
  depends on it.
- A causal claim from a design that cannot identify it, in the title or abstract.
- Inference that ignores clustering where the clustering is the point.
- A selected best-of-many result presented as an unbiased estimate.
- Numbers that cannot be produced by the stated design (df, n, percentages).

## What this skill cannot catch

- **Whether the data are real.** Fabrication and duplication are the integrity
  reviewer's and the journal's business; the panel can flag implausible
  precision and duplicated rows, not prove fraud.
- **Whether the code implements the test described.** That is
  `experiment-integrity` (see `05-reproducibility-reviewer`), and it catches
  cases where the analysis is fine on paper and different in the script.
- **Whether the effect matters in the field.** Statistical and practical
  significance are different judgements; you can report the effect size, not the
  field's threshold for caring.
- **Whether the numbers in the text match the tables.** That is the number
  checker and the section reviewer; you own whether the analysis supports the
  claim.
