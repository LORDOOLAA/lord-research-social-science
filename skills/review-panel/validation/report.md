# Validation run: two papers with documented problems

Purpose: test whether the panel finds what the published record says is wrong,
rather than whether it produces plausible-sounding comments. Two papers, each
with a public, specific record to check against.

1. **Bem (2011), "Feeling the Future"**, JPSP. The published critique is
   Wagenmakers, Wetzels, Borsboom and van der Maas (2011), same journal, which
   names the analyses it objects to.
2. **Maghbooli et al. (2020), vitamin D and COVID-19**, PLOS ONE. Retracted in
   2024; the Expression of Concern (2020) lists five specific concerns and the
   retraction notice states the reason.

Both papers are open access. Full panel outputs are in `bem-panel.md` and
`vitd-panel.md`.

**Limitation to state first: this was not a blind test.** I knew both cases
before running the panel, which inflates the hit rate. What the run does test is
whether the checklists surface the documented problems with a location and
evidence, and whether the panel adds findings the record does not support. It
does not test discovery from a naive state.

## Bem: documented problems against panel findings

| Documented problem (Wagenmakers et al.) | Panel finding | Status |
|---|---|---|
| Exploratory analyses presented as confirmatory: five picture categories in Exp 1, two RT transformations in Exp 3, a sex split in Exp 5, four exposure frequencies in Exp 6 | BEM-S02, BEM-S03, BEM-T05 | Hit |
| One-sided p-values overstate the evidence against the null | BEM-S06, BEM-T01 | Hit |
| p(D|H) is not p(H|D): the evidence is weak under a Bayesian t test, and the claim needs a conservative standard | BEM-T02 (no confidence intervals anywhere) | Partial: the panel shows the evidence is weak, but no role asks whether the standard of proof fits the claim |
| The file drawer: unknown number of analyses run and not reported | BEM-S02, BEM-T01 (count the tests, correct them) | Partial: the panel asks for the count of reported tests, not for what was run and withheld |
| Post hoc individual-difference scale (stimulus seeking, Exp 5) driving subgroup claims | BEM-S03, BEM-T04 | Hit |
| The combined Stouffer z across nine heterogeneous experiments | BEM-S01 | Hit |

Four hits, two partials, no misses on the documented list, and three findings the
published critique does not make (the missing untransformed RT analysis, the
precision of subgroup p-values, the "rules out a randomization artifact"
overclaim).

## Vitamin D: documented problems against panel findings

| Documented problem (EOC 2020, retraction 2024) | Panel finding | Status |
|---|---|---|
| Sample size not adequate for the aims | VIT-T06, VIT-T07 (low-count cells, unreported denominators) | Partial: the panel found the consequences of a small sample, not the adequacy question itself |
| Analyses not robust to confounds; vitamin D may be a marker of comorbidity | VIT-T01, VIT-T03 | Hit |
| Title and conclusions imply causation not supported by the data | VIT-S01, VIT-W01, decision gate 4 | Hit |
| Only 31% PCR-confirmed, not considered in the subgroup analyses | VIT-T08 | Hit |
| Undisclosed competing interests | none | Miss |
| Study design and analysis not sufficiently robust (retraction notice) | VIT-S02, VIT-T02, VIT-T04, VIT-T05 | Hit |
| Methodology not reported in enough detail to reproduce (retraction notice) | VIT-R01, VIT-R02 | Hit |

Five hits, one partial, one miss.

The miss is structural, not bad luck: **no role in the panel looks at
declarations.** Competing interests, funding, ethics approval and data
availability are read by no one, and the one case where the record says the
declaration was false is the case the panel said nothing about.

The strongest finding in this run is one the published record does not name:
VIT-S02. The abstract claims an association with inpatient mortality "after
adjusting for confounding factors", and the paper reports no mortality model at
all. That is a claim about an analysis that does not exist, and it is checkable
from the text in a minute.

## Where the panel was confidently wrong

Two findings were corrected during the panel's own verification step, which is
the step that exists for exactly this:

1. **BEM-T05** was first written as "the RT transformations were chosen per
   experiment and not reported". Table 4 shows both transformations and two
   outlier cutoffs. The finding was narrowed to the missing untransformed
   analysis. A reviewer who had not opened Table 4 would have published a false
   accusation of exactly the kind Bem was criticised for.
2. **VIT-S05** (abstract 74% versus Table 1 72.8%) was first rated P1 and
   downgraded to P2 when 172/235 turned out to be 73.2%, making it a rounding
   inconsistency rather than a different result.

One finding was deliberately worded down before publication: **VIT-T04** reports
that Table 4's relative risks cannot be reconciled with Table 3's crude risks.
The honest form is "cannot be reconciled from the reported information", because
an unreported adjusted model could in principle produce them. Calling it "wrong"
would have been a false positive if the authors later produced the model.

No finding in either run was contradicted by the documented record. That is a
better result than it sounds: the panel's checks were designed to be checkable,
and two of them failed the check and were fixed before the verdict.

## What the run exposes, and the fixes

**Gap 1. No declarations check (caused the one miss).**
Fix: `02-section-reviewer` gains a front-matter section covering competing
interests, funding, ethics approval, registration and data availability, with the
rule that a claim about a product, supplement or intervention from authors with a
public interest in it is a finding even when the declaration says none.

**Gap 2. No evidence-standard question.**
The panel asks whether the data support the claim, not whether the standard of
proof fits the claim. Fix: `03-statistics-reviewer` gains a check on whether the
analysis is liberal or conservative relative to how far the claim departs from
established knowledge, and `09-decision` weighs it.

**Gap 3. No file-drawer question.**
Fix: `03-statistics-reviewer` asks how many analyses were run and how many are
reported, and treats an unstated denominator as a finding.

**Gap 4. No rule for combining tests across experiments.**
Bem's Stouffer z was caught by the section reviewer, but nothing in the
statistics checklist covered it. Fix: a new item on pooled tests across
experiments (independence, homogeneity, and what a combined z does not show).

**Gap 5. Post-selection inference and denominators.**
The stepwise model (VIT-T03) and the unreported denominators (VIT-T07) were
caught by general statistical reading rather than by a checklist item. Fix: both
become explicit items, so the next reviewer does not have to notice them by luck.

**Gap 6. Figures that assert a statistical claim.**
Figure 1 claimed "significantly less" with no test. Fix:
`06-figures-tables-reviewer` gains a rule that any statistical word in a caption
("significant", "trend", "outperforms") must be backed by a test reported in the
caption or the text, and that percentages need a stated denominator.

**Gap 7. No record of what a reviewer did not read, in the decision.**
Both runs had partial coverage. Fix: `09-decision` must state the coverage of
each reviewer and lower its confidence when a load-bearing section was not read.

## What this run does not prove

- **It is not blind.** Knowing the cases is the largest source of bias here.
- **Two papers, two genres.** A theory paper, a qualitative study and a
  meta-analysis were not tested.
- **One agent played all seven reviewers.** The isolation rule was followed in
  the record (each report written from the paper only), but the independence
  benefit of separate contexts was not exercised.
- **No code was rerun.** The reproducibility findings are at tier T (text only),
  which is the correct tier to claim, and it is a weaker claim than a failed
  rerun.
- **The verdicts were not compared with the real ones.** Bem was published; the
  vitamin D paper was retracted four years later. Agreement with the record on
  the findings is the measurable thing; agreement on the verdict is not.
