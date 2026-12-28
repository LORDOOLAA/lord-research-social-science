---
name: decision
description: Weigh a panel's verified findings and write the verdict the way a referee would. Applies the gate questions in order (is the central claim supported, is the contribution new, can it be checked, is it honest), assigns accept, minor revision, major revision or reject, separates major from minor points, states what would change the decision, and preserves disagreement between reviewers. Use after the seven reviewers have reported and their findings are verified, or when a set of review comments has to become one recommendation.
argument-hint: "[reports directory] [--verified verified_issues.md] [--criteria criteria.txt]"
license: MIT
---

# decision: from findings to a verdict

> Written for this repository. Not vendored: no upstream commit applies to this file.


## What this skill receives

The seven reviewer reports, `verification.md` and `verified_issues.md` from
`01-panel`, the venue's review criteria if there are any, and the panel's record
of what was never reviewed. Nothing else. It does not see the manuscript, and it
does not re-review. If a finding is unverified, it is not available to this
skill.

## Gate questions, in this order

Stop at the first gate the paper fails. The order matters, because a paper that
fails the first gate cannot be rescued by passing the others, and a report that
argues about presentation while the central claim is unsupported has failed at
its job.

**Gate 1. Is the central claim supported by what is reported?**
A confirmed P0 that the main result is wrong, unsupported, or contradicted by the
paper's own tables. If yes: reject, or major revision with new experiments, and
nothing else in the report matters as much as this. Say it in the first
paragraph.

Two things make this gate fail even when every reported p-value is small: a claim
about an analysis the paper never reports, and an analysis that is liberal
relative to how surprising the claim is (one-tailed, uncorrected, a selected
subgroup, a stepwise model). A surprising claim needs a conservative analysis;
where the analysis is liberal, the claim is unsupported as presented.

**Gate 2. Is the contribution new against the closest prior work?**
A confirmed finding that the main result is known, or is a standard technique
presented as new. If yes: reject, and name the work. If the contribution is new
but positioned against the wrong literature, that is major revision, not
rejection, because it is fixable in text.

**Gate 3. Can a competent reader check it?**
Missing baseline, missing n, unstated error bars, an artefact that does not
reproduce, a method that cannot be reimplemented from the description. If yes:
major revision. This is the most common honest verdict in practice.

**Gate 4. Is it honest about what it did?**
Overclaiming in the abstract, a limitation that contradicts the claims, prior
work mischaracterised, a result reported in one place and not another. If yes:
major or minor revision depending on whether the overclaim is load-bearing. An
abstract that claims generality over a single dataset is load-bearing.

**Gate 4b. Do the declarations match the claim?**
A competing interest in the product, supplement or intervention being supported;
a funder with a stake in the result; an ethics approval that is missing or does
not cover what was done; a registration whose primary outcome changed. A
mismatch here is not a presentational problem: it changes what the verdict means,
and it is cheap to check, so it goes in the verdict rather than in a footnote.

**Gate 5. Is it readable and complete enough to be used?**
Presentation, terminology, figure legibility, citation form, missing details that
do not block checking. If yes: minor revision.

## The verdict

| verdict | conditions |
|---|---|
| **Accept** | No confirmed P0 or P1. Every gate passed. Remaining findings are P2 and P3. |
| **Minor revision** | No confirmed P0. P1s are limited to reporting and clarity, and none requires a new experiment. The claims can stand as written once the gaps are filled. |
| **Major revision** | A confirmed P0 that new analysis, a new experiment, or a weakened claim could fix; or several P1s that together mean the results cannot be trusted as presented. |
| **Reject** | A confirmed P0 that the authors cannot fix within a revision: the result is known, the design cannot answer the question, the data do not exist, the central claim is false. |
| **Not assessable** | The panel could not review a load-bearing part (no artefact, inaccessible data, a section never reviewed). Say which part and what would make it assessable. |

Two consistency rules:

- A reject with no major point is incoherent. If the verdict is reject, there is
  a reason, and it is a major point.
- An accept with a confirmed P0 is incoherent. Either the finding was not
  confirmed or the verdict is wrong.

## Writing it as a referee

The report a competent referee writes has this shape, and the panel's should too.

**1. The submission in five sentences.** What problem, what was done, what was
found, how it was checked, what it claims. If you cannot write this, you have not
understood the paper, and a report that mis-summarises the submission loses the
author at the first paragraph. This section is also the check on the panel: if
your summary does not match any reviewer's, one of you is wrong.

**2. Strengths.** Three, specific, each with a location. Not "the paper is well
written". "The ablation in Table 4 isolates the contribution of the second
component, which is the part of the method most likely to be questioned."
Strengths that are not specific are padding, and authors can tell.

**3. Major points.** Numbered. Each one:

```
M1. [one-sentence claim]
Where:    section, figure, table, line
Why it matters: what in the paper's argument depends on this
Evidence: the verified finding, with its verification verdict
What would resolve it: the analysis, the experiment, or the change in claim
```

A major point without "what would resolve it" is a complaint. A major point
without "why it matters" is a minor point in disguise.

**4. Minor points.** Numbered, short, each a location and a fix. No minor point
may contain a hidden major. If a minor point would change a conclusion, it is a
major point, and moving it down to soften the report is the most common way a
referee report fails the author.

**5. Questions to the authors.** Things the paper does not let you determine,
that the authors could answer in a response. Not a place for new major points.

**6. What would change the decision.** One line per verdict level. For a reject:
"if the evaluation were repeated with a tuned baseline, and the effect survived,
this would be a major revision". For a major revision: "if M1 and M3 are resolved
by the analysis suggested, and the claim is narrowed accordingly, I would support
acceptance". This is the part authors read most carefully, and the part that
makes the verdict a judgement rather than a verdict.

**7. Confidence and scope.** What you read, what you did not, and how confident
you are. A referee who did not read the appendix says so.

## Weighing the reviewers

- **Agreement between reviewers is not verification.** Two reviewers can make the
  same mistake, especially if they read the same way. The verification record is
  the authority, not the count.
- **Disagreement is information.** If the statistics reviewer says the effect is
  within noise and the section reviewer says the paper overclaims, that is one
  problem, not two, and the decision should state it once, at the higher severity.
- **Preserve genuine disagreement** in the report rather than averaging it. "The
  statistics reviewer judged the effect indistinguishable from noise; the
  novelty reviewer judged the comparison to the closest baseline insufficient to
  tell. Both point at the same gap." Smoothing a real disagreement into a
  consensus is a failure of the decision step.
- **Count nothing.** Five P2s do not add up to a P1. Severity is about
  consequence, not volume.

## The rules that keep it honest

- **No finding enters the verdict that the panel did not verify.** Not from
  experience, not from a hunch, not from what papers like this usually get wrong.
- **No verdict without a reason the author can act on.** "Insufficient novelty"
  is not actionable. "The result in Theorem 2 is a special case of [X], so the
  contribution needs to be restated as the application to [Y]" is.
- **Do not use the review to display expertise.** A referee who lists everything
  they know about the field has written about themselves.
- **Say the verdict once, at the top.** A report that reveals its verdict in the
  last paragraph makes the author read the whole thing twice.
- **Open with the disclaimer.** "This report was produced by an AI review panel.
  It is not the judgement of any journal, editor or reviewer, and it should not
  be sent to anyone as if it were."
- **State the coverage.** Which sections each reviewer read, and where the panel
  is blind. A verdict on a paper whose appendix was never read is a verdict that
  says so, and its confidence is lower for it.

## What this skill cannot do

- **Predict an editor.** A verdict here is the panel's judgement on the evidence,
  not a forecast of what a specific venue will do.
- **Judge importance.** The gates ask whether the work is correct, new,
  checkable and honest. They do not ask whether the field will care, and a paper
  can pass all four and still be uninteresting to a given venue.
- **Repair a broken panel.** If a load-bearing section was never reviewed, the
  verdict is "not assessable", not a confident guess.
