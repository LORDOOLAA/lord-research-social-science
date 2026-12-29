---
name: section-reviewer
description: Review a manuscript section by section, with a concrete checklist of how each section fails. Walks abstract, introduction, related work, method, experimental setup, results, discussion, limitations and conclusion, then the seams between them (abstract number against results cell, contribution against delivery, conclusion against abstract). Use when a paper needs a full read that leaves nothing out, when a reviewer report needs section-level comments, or before submission to find what a referee will find first. Reports findings with location and evidence; it does not rewrite.
argument-hint: "[manuscript or pack directory] [--section abstract|intro|...]"
license: MIT
---

# section-reviewer: what each section must do, and how it fails

> Written for this repository. Not vendored: no upstream commit applies to this file.


## The job

Not to summarise the paper, and not to say whether it is good. For each section
the question is one question: **what must this section accomplish, and what in
this copy prevents it?**

Every finding quotes the text and says which line of the checklist it violates.
A section that passes gets one line saying it was checked, because the record of
what was read matters as much as the list of what was wrong.

Work through the sections in order and keep a table as you go:

| section | present | accomplishes its job | findings |
|---|---|---|---|
| abstract | y | no | S-01, S-02 |

Then do the seam pass at the end. Most fatal problems in a manuscript are not
inside a section. They are between two sections that each look fine.

## Front matter, declarations and provenance

Read the title, the author list, the declarations and the availability statement
before the body. This is where a paper misrepresents itself most cheaply, and it
is the part no other role reads.

**Title.** Does it state what was done, and on what, without claiming more? A
title that says "reduces risk" over a cross-sectional study, or that names a
mechanism over one dataset, is a P1 at least, because the title is what gets
cited and what most readers will ever see.

**Declarations, read against the claim.**

- **Competing interests.** Does any author have a financial or professional
  interest in the intervention, product, supplement, tool or dataset the paper
  supports? A declaration of none is not evidence of none. When the claim is
  about a commercial product or a supplement, check the authors' public record;
  if an interest exists, that is a finding even when the declaration says
  otherwise.
- **Funding.** Who paid, and does the funder have a stake in the result.
- **Ethics approval and consent.** An approval number, a committee, a date. A
  study on humans or animals with none is a P0.
- **Registration and pre-registration.** A trial or protocol number, and whether
  the reported outcomes match it. A registered primary outcome that changed is a
  P0.
- **Data and code availability.** A repository, a DOI, an access condition. "On
  request" is a finding, not a statement of availability. The reproducibility
  reviewer owns the depth; you record what the statement claims.
- **Author contributions**, where the venue requires them, and whether they match
  who could have done the work.

**Provenance of the data.** Where the data came from, who collected it, over what
period, and whether these authors had access to the raw records. A registry study
with no statement of who extracted the variables is a P1.

## Abstract

**Must do:** state the problem, the gap, what was done, the main quantitative
result, and why it matters. In that order, in the venue's limit, readable on its
own.

**Fails when:**

- No number anywhere. "Significantly improves performance" is not a result.
- A number that appears nowhere in the body, or that differs from the body. Check
  every number against its table.
- A causal verb on a design that cannot support it: "reduces", "causes",
  "improves" over an observational study, a benchmark comparison, or a single
  dataset.
- "First", "novel", or "state of the art" unqualified, with nothing in the paper
  that establishes it.
- The contribution is an activity, not a result: "we study", "we propose a
  framework", "we explore". A reader cannot tell what came out.
- Background longer than the result.
- The primary outcome differs from the primary outcome in the results section.
- The best of several metrics is reported with no sign that others were tried.
- An acronym that is defined only in the body. The abstract is read standalone.
- A claim stronger than the conclusion of the paper, or weaker than the results
  allow (a hedged abstract over a strong result loses readers for no reason).

**Demand:** for every number, the table and row that contains it; for every
claim, the sentence in the body that supports it.

## Introduction

**Must do:** the problem and why it matters, what is already known with
citations, the specific gap, what this paper does about it, and the
contributions, in a form the reader can check against the results.

**Fails when:**

- The gap is asserted without a citation: "existing methods fail to...", with no
  reference to the methods that fail.
- Strawman: the closest prior work described in its weakest form, or at its
  earliest version.
- The contribution list does not match what is delivered. Check each item
  against a result and mark it delivered, partly delivered, or absent.
- Contributions are methods rather than results: "we introduce a loss function",
  with no statement of what it achieves.
- "To the best of our knowledge, the first..." with no evidence that a search
  happened. Route to the novelty reviewer, and record it here.
- Motivation by anecdote, press release, or a single dramatic example, with no
  measurement behind the size of the problem.
- No statement of scope, so the reader assumes the paper does everything.
- After reading the introduction, the reader cannot say in one sentence how this
  paper differs from the work it cites.

**Demand:** the one-sentence difference from the closest prior work, and the
result that supports each contribution.

## Related work

**Must do:** position, not list. For each line of work: what it does, what it
cannot do, and what this paper does differently, where the difference is a
property a reader can check.

**Fails when:**

- A sequence of paragraph-length summaries with no comparison dimension. If the
  paragraphs could be reordered without changing the argument, it is a list.
- The closest work is missing. Test: which paper, if it appeared tomorrow, would
  pre-empt this one? If it is not cited, that is a P0 for the novelty reviewer
  and a P1 here.
- Surveys are cited for specific technical claims.
- Prior work is misrepresented. Check at least three characterisations against
  the source, and report which three you checked.
- "Unlike X, we ..." where X does that thing.
- Differences stated only in adjectives: "more robust", "more efficient", "more
  general", with no quantity, setting, or mechanism.
- The method is described as combining A and B without saying what the
  combination buys that neither had.
- Self-citation standing in for the closest competitor.

**Demand:** for each cited line of work, one sentence of what it cannot do, and
the evidence for that claim.

## Method

**Must do:** let a competent reader reimplement it, and state the assumptions the
results depend on.

**Fails when:**

- A symbol is used before it is defined, or two symbols denote the same
  quantity, or one symbol denotes two quantities.
- A step is asserted, not derived: "it follows that", with no proof, citation, or
  intermediate line.
- Assumptions appear mid-proof, after the claim that needs them.
- A proof is deferred to the appendix and the appendix has a gap. Name the step
  that does not follow; do not say "the proof is unclear".
- Hyperparameters with no values, or "we use standard settings" with no
  reference.
- The equation is not the estimator described in the text. Read both and compare
  term by term.
- The algorithm box does not match the surrounding text. Walk the box step by
  step against the prose.
- A complexity claim with no derivation, or derived in the wrong regime (worst
  case stated for an average-case method).
- The method uses information that does not exist at test time. Check every
  input against when it becomes available. This is the most expensive defect in
  the paper and it is usually in the method, not the setup.
- A design choice justified only by "performs better empirically", with no
  ablation that isolates it.
- A definition that shifts between sections: "robust" defined twice,
  differently; "sample" meaning patient in one section and measurement in
  another.

**Demand:** the assumption list, and for each result, which assumptions it uses.

## Experimental setup

**Must do:** enough for a reader to know exactly what was compared, on what, with
what budget.

**Fails when:**

- A baseline that is weak, misconfigured, or under-tuned while the proposed
  method is tuned, with the compute asymmetry unstated. Look for: baseline
  hyperparameters copied from a paper with a different budget, fewer epochs, no
  early stopping, an older backbone.
- The obvious strong baseline is missing. Name it.
- Splits that leak: normalisation, feature selection, or imputation fitted before
  the split; duplicates or near-duplicates across splits; temporal leakage;
  subject leakage in grouped data.
- No dataset statistics: n, classes, source, licence, preprocessing, exclusions.
- A metric that does not measure the claim: accuracy on imbalanced data;
  correlation for a calibration claim; a proxy for the thing the abstract names.
- One run per configuration, no seed, no variance, no repeats, where the
  comparison is a difference of a few points.
- Hyperparameters selected on the test set, or on the same split used for
  reporting.
- Numbers compared to published results obtained under a different protocol,
  presented as a like-for-like comparison.
- Evaluation only on the benchmark the method was designed against, presented as
  evidence of generality.
- Hardware, software versions, and runtime omitted where cost is part of the
  claim.

**Demand:** the split protocol, the tuning budget per method, the number of runs,
and the exact command or script for the main table.

## Results

**Must do:** answer the question the introduction posed, with the numbers, and
say where the method fails.

**Fails when:**

- Text numbers do not match the table. Check every number in the text against
  the table that should contain it, and list the mismatches.
- Rows compared with different n, different tuning budgets, or different splits.
- A difference within noise called an improvement: "outperforms" for a gap
  smaller than the reported variance, or with no variance reported at all.
- Significance asserted without a test, or a test reported without the statistic.
- The bolded best number in a table is not the best number. Recompute the column.
- Rounding inconsistent between table and text, so a 0.4 becomes 0.04.
- Per-dataset wins counted without a statement about the overall pattern: 6 wins
  out of 12 is not "consistently outperforms".
- Only the favourable subset reported. The failure cases, the negative results,
  and the datasets where the method loses are absent.
- No ablation for a component the paper says is necessary.
- A result in the abstract that appears nowhere in the tables.
- A result that contradicts the discussion and is not addressed.

**Demand:** the result files behind each table, and the sentence that states what
the table shows.

## Discussion

**Must do:** say what the results mean, how far they generalise, why they
happened, and how they compare to prior work on a like-for-like basis.

**Fails when:**

- Restating the results in different words with no interpretation.
- Causal language from a correlational design.
- A mechanism claimed with no test that distinguishes it from the alternatives.
  "We attribute this to X" with no experiment is a hypothesis, not a finding.
- Comparison to prior numbers from a different setting, presented as direct.
- Generalisation beyond the population, dataset, or regime studied: a result on
  two benchmarks becomes "in general".
- The inconvenient result is ignored. Find the table where the method loses and
  check whether the discussion mentions it.
- Speculation not marked as speculation.
- "This suggests practitioners should..." with no evidence about practitioners.

**Demand:** for each interpretive claim, the result that distinguishes it from
the obvious alternative explanation.

## Limitations

**Must do:** name the limitations a reviewer will find, and say how far each one
threatens the claims.

**Fails when:**

- Limitations that are not limitations: "requires a computer", "the method has
  hyperparameters".
- Generic limitations that apply to any paper in the field.
- The real limitation is missing: a single dataset, one seed, small n,
  proprietary data, three annotators, no test on the failure mode the paper's own
  Figure 4 shows, an evaluation that only covers the easy regime.
- A limitation that contradicts the claims: "only evaluated on X" while the
  abstract says "in general".
- No statement of the conditions under which the method fails.
- Ethics, data, compute, or bias statements present as boilerplate where the
  venue requires substance.

**Demand:** the limitation the paper's own weakest table implies.

## Conclusion

**Must do:** state the takeaway a reader could repeat to a colleague, and stop.

**Fails when:**

- A new claim or a new number appears.
- The claim is stronger than the results support, usually by dropping a
  condition that the results section was careful to state.
- Future work is the actual contribution: "in future work we will show".
- No takeaway at all, only a summary of sections.

## The seams

Run these last. Each one compares two places in the document.

1. Every number in the abstract against its cell in a table or figure.
2. **Every analysis claimed in the abstract against an analysis that exists in the
   methods or results.** An abstract that reports an adjusted association, a
   mediation, a dose-response or a subgroup effect the paper never models is a P0,
   and it is the cheapest fatal error to find.
2. Every contribution in the introduction against a result that delivers it.
3. Every interpretive claim in the discussion against a result that supports it.
4. The conclusion against the abstract: same claim, same strength, same scope.
5. The method's stated assumptions against the setup's conditions and the
   limitations section. An assumption stated in the method and never revisited
   in the limitations is usually the real limitation.
6. The title against what was done. A title that claims generality over a
   single-dataset study is a P1, because it is what gets read.
7. Every "we show that X" against the place where X is shown.
8. Every figure and table against the sentence that first cites it. (The figures
   reviewer owns the display; you own whether the sentence is supported.)
9. The declarations against the claim: a competing interest, a funder, or a
   registration that does not match what is reported.
10. **Every construction named in the abstract against the code that computes
   it.** Run `scripts/construction_trace.py --abstract <manuscript> --code <code
   root>`. It pulls the parameter values out of any construction the abstract
   names ("a law with b=0.50 and K=0.75 K_law") and fails when no code file
   contains all of them. Item 1 compares the abstract with tables and figures, so
   a number that comes from a construction nothing computes passes it; this one
   catches that case. A construction the archive cannot produce is a P0.

## Coverage record

End the report with:

- sections read in full, sections skimmed, sections not read;
- appendix and supplement: read, partly read, not read;
- any file in the pack that you could not open, and why.

An unreviewed appendix is a gap in the review, and the panel needs to know it.

## What this skill cannot catch

- **Whether the numbers are correct.** You can see that the text and the table
  disagree; only recomputation and the statistics reviewer can say which is
  wrong.
- **Whether the work is new.** You can see that the positioning is thin; the
  novelty reviewer runs the search.
- **Whether the artefact works.** The reproducibility reviewer runs it.
- **Whether the prose is good.** You flag a sentence that cannot be parsed; the
  writing reviewer owns the prose.
