# Panel run: Maghbooli et al. (2020), PLOS ONE, vitamin D and COVID-19

Source: PLOS ONE 15(9): e0239799, open access, 13 pages. Retracted 6 June 2024
(PLOS ONE 19(6): e0305303); Expression of Concern 14 October 2020
(PLOS ONE 15(10): e0240965). Genre: single-centre cross-sectional analysis of a
hospital registry, n = 235. Standard applied: a clinical journal's referee
standard for an observational study (STROBE-type expectations).

Coverage: full text including all four tables and Figure 1.

## 02 section-reviewer

**VIT-S01 P0 SUBSTANTIVE.** Title, abstract, conclusion.
Evidence: the title states that sufficiency "reduced risk for adverse clinical
outcomes"; the abstract's conclusion recommends that "improving vitamin D status
in the general population and in particular hospitalized patients has a potential
benefit in reducing the severity of morbidities and mortality"; the Discussion
states "the design of our study is cross-sectional. So, we cannot explain the
cause and effect relationship". The recommendation and the design cannot both
stand.
Change: state the association, remove the intervention recommendation, and put
the design limitation in the abstract rather than on page 10.

**VIT-S02 P0 SUBSTANTIVE.** Abstract, Results.
Evidence: "After adjusting for confounding factors, there was a significant
association between vitamin D sufficiency and reduction in clinical severity,
inpatient mortality [and] serum levels of CRP". No adjusted model for mortality
is reported anywhere in the paper: the Methods describe one backward logistic
regression, "to determine the independent association of vitamin D sufficiency
with severity of the disease", and no mortality model appears in the Results or
the tables. The abstract claims an analysis that does not exist.
Change: remove the mortality claim from the adjusted sentence, or report the model.

**VIT-S03 P1 SUBSTANTIVE.** Results and abstract, mortality sentence.
Evidence: "Of the 206 patients who were 40 years and older, 20% had a blood level
of 25(OH)D<30 ng/mL whereas only 9.7% who perished had a blood level of at least
30 ng/mL (p = 0.04)". As written the two percentages have different denominators
(proportion of patients below the threshold versus proportion of deaths above
it), and the abstract's version states it the other way ("9.7% of patients older
than 40 years who were vitamin D sufficient succumbed ... compared to 20%").
Change: report deaths and denominators per group, with a test for the correct
comparison.

**VIT-S04 P1 SUBSTANTIVE.** Results, Table 3, Table 4, Figure 1.
Evidence: the age-40 subgroup is defined by the data ("no one under the age of 40
years died"), and the hypoxia row in both tables carries the footnote "only in
patients older than 40 years" with no interaction test and no statement that the
subgroup was pre-specified. Figure 1 adds a second post hoc threshold at
40 ng/mL.
Change: pre-specify or label as exploratory, and report the age-by-vitamin-D
interaction.

**VIT-S05 P2 WORDING.** Abstract versus Table 1.
Evidence: abstract and Results say "74% had severe COVID-19"; Table 1 reports
72.8% (172/235, which is 73.2%). Small, but it is the first number a reader
checks.
Change: one number, used everywhere.

**VIT-S06 P1 SUBSTANTIVE.** Discussion.
Evidence: "C-reactive protein (CRP), a surrogate for vitamin D status" is not
correct: CRP is an acute-phase inflammatory marker, and the cited study is about
CRP and severity, not about CRP as a measure of vitamin D. The sentence also
reverses the direction of the argument it borrows.
Change: delete the surrogate claim and state the cited association accurately.

## 03 statistics-reviewer

**VIT-T01 P0 SUBSTANTIVE.** Methods, Results.
Evidence: vitamin D was measured at admission and severity was assessed at
admission; the analysis is cross-sectional and unadjusted for severity at
baseline. Vitamin D is an acute-phase reactant and falls with inflammation, so
the direction of the association is not established. The only multivariable
model adjusts severity for age, sex, BMI, smoking and comorbidity, and nothing
adjusts mortality or ICU admission. The paper's own EOC-flagged concern, that
vitamin D is a marker of comorbidity, is not addressed by these covariates.
Change: a design that measures vitamin D before infection, or adjustment for
baseline severity and inflammation, or an explicit statement that the
association cannot be interpreted causally.

**VIT-T02 P0 SUBSTANTIVE.** Table 3.
Evidence: 16 outcomes are tested, each at p < 0.05, with no correction. Five are
reported as significant (p = .004 to .03). With 16 independent tests the
family-wise error rate is about 56%, and about 0.8 false positives are expected
under a global null. The abstract highlights exactly the five significant rows.
Change: name a primary outcome, correct the rest, or present the table as
exploratory.

**VIT-T03 P1 SUBSTANTIVE.** Methods, statistical analysis.
Evidence: "A back-ward logistic regression model was used to determine the
independent association" with p < 0.05 as the retention criterion, and the
resulting p-values are then reported as if the model had been specified in
advance. Post-selection p-values are not valid. The model's covariates, entry
order and retained terms are not reported.
Change: pre-specify the model or report it as exploratory with the selection
described; report the full model, not only the significant term.

**VIT-T04 P1 SUBSTANTIVE.** Table 4 versus Table 3.
Evidence: Table 4 is headed "Relative Risk" and reports severity RR 1.59
(1.05-2.41), unconsciousness 1.07 (1.02-1.13), hypoxia 1.32 (1.11-1.57), CRP
1.7 (1.13-2.56), lymphocyte 1.36 (1.03-1.80). The crude risks in Table 3 give
1.21, 6.3, 2.02, 1.27 and 1.32 respectively. The values move in both directions
with no model, no covariate list and no adjustment description per row; an
adjusted estimate for unconsciousness of 1.07 against a crude 6.3 is not
credible; and a logistic model yields odds ratios, not risk ratios, with the
outcome at 73%, where the two diverge most.
Change: report the model that produced each row, with its covariates and its
estimator, or remove Table 4.

**VIT-T05 P1 SUBSTANTIVE.** Results, first paragraph.
Evidence: 611 patients were registered and 235 analysed (38%), those with a
25(OH)D measurement. No comparison of included and excluded patients is given,
so the analysis population is a selected subset whose selection is plausibly
related to severity.
Change: report the characteristics of the excluded 376 and the reason for
measurement.

**VIT-T06 P1 SUBSTANTIVE.** Table 3, low-count rows.
Evidence: unconsciousness 1.3% (1/77) versus 8.2% (13/158), and intubation 7.8%
(6/77) versus 11.4% (18/158), tested by chi-square with expected counts below 5.
Change: exact tests for the low-count rows, stated in the table.

**VIT-T07 P1 SUBSTANTIVE.** Table 3, denominators.
Evidence: percentages are computed on denominators that are not shown and that
differ between rows: bilateral lung involvement is 31.7% (19) in the sufficient
group, which implies a denominator of 60, while the column header says N = 77.
The footnote says only "N = available data for each variable".
Change: an n per cell, or per row, for every percentage.

**VIT-T08 P1 SUBSTANTIVE.** Results and Discussion, outcome definition.
Evidence: "31.06% of patients had RT-PCR results"; the remaining 69% were
diagnosed on clinical and CT criteria and are analysed throughout as confirmed
COVID-19 cases, including in the severity and mortality comparisons.
Change: a sensitivity analysis restricted to PCR-confirmed cases, or a stated
misclassification limitation with its direction.

## 04 novelty-reviewer

Not a novelty question. Recorded as inapplicable.

## 05 reproducibility-reviewer

**VIT-R01 P0 SUBSTANTIVE.** Data availability statement.
Evidence: "The datasets used and analyzed during the current study will be
available ... on reasonable request" through an institutional email, subject to a
research committee's approval. No code, no analysis script, no variable
definitions, no model specification. The reported tables cannot be recomputed by
a reader.
Change: deposit the de-identified dataset and the analysis script, or state
explicitly which results cannot be checked.

**VIT-R02 P1 SUBSTANTIVE.** Methods.
Evidence: the registry is described, but the sampling frame for the 25(OH)D
measurement, the timing of the measurement relative to symptom onset, and the
definition of "severe" as a collapsed category are described in prose that does
not let a reader reproduce the cohort.
Change: a flow diagram, the measurement window, and the variable definitions.

## 06 figures-tables-reviewer

**VIT-F01 P1 SUBSTANTIVE.** Figure 1 and its caption.
Evidence: a scatter of individual patients by 25(OH)D with two threshold lines.
The caption asserts that "the number of red dots above the solid line is
significantly less" and that "the trend of reducing inpatient mortality is
continued for higher levels of serum 25(OH)D", with no test, no n per region, no
model for trend, and overlapping points that cannot be counted.
Change: replace with mortality rate by 25(OH)D band, n per band, and a test for
trend, or drop the figure.

**VIT-F02 P2 WORDING.** Tables 1-4.
Evidence: mixed reporting of percentages with and without counts ("61(47)" and
"31.7 (19)" without a % sign, against "31.7% (43)" in the next column), and no
error bars or intervals anywhere except Table 4.
Change: one convention per table.

## 07 citation-reviewer

**VIT-C01 NOT CHECKED.** References were not resolved against Crossref in this
run (two-paper budget). The one claim that needs it is the CRP sentence
(VIT-S06), where the cited work is used for a proposition it does not appear to
support.

## 08 writing-reviewer

**VIT-W01 P1 SUBSTANTIVE.** Title, abstract, Discussion.
Evidence: causal verbs throughout ("reduced risk", "protective role", "may help
modulate the immune response", "prevent cytokine storm"), stacked with "may" and
"could" in a way that keeps the causal reading while hedging the grammar.
Change: association language in the title and abstract; the mechanism discussion
kept but labelled as hypothesis.

**VIT-W02 P2 WORDING.** Discussion.
Evidence: mechanism paragraphs assert a chain (vitamin D lowers CRP, CRP predicts
severity, therefore vitamin D reduces severity) without any mediation analysis.
Change: state it as a hypothesis with the test that would distinguish it.

## Verification record

- VIT-S02: searched the full text for a mortality model; the only model described
  is for severity. Confirmed.
- VIT-T02: counted 16 outcome rows in Table 3 and 5 significant at p < 0.05.
  Confirmed.
- VIT-T04: recomputed the crude risk ratios from Table 3's percentages and
  compared them with Table 4. Confirmed that the two cannot be reconciled from
  the reported information. The finding was worded as "cannot be reconciled",
  not "wrong", because an unreported adjusted model could in principle produce
  them. **Severity kept at P1 for that reason.**
- VIT-T07: recomputed 19/0.317 = 60, against a stated column N of 77. Confirmed.
- VIT-S05: 172/235 = 73.2%, abstract says 74%, table says 72.8%. **Downgraded
  from P1 to P2** on verification: it is a rounding inconsistency, not a
  different result.

## Decision draft (09)

**Reject.** Gate 1 fails: the central claim is an adjusted association that is
not reported (S02), from an analysis with unaddressed confounding by indication
(T01) and 16 uncorrected tests (T02), in a selected 38% of the registry (T05).
Gate 4 fails: the title and abstract assert a causal effect that the design
cannot support and that the authors' own limitations paragraph disowns (S01,
W01).

What would change it: a pre-specified primary outcome with correction, a model
reported in full, adjustment for baseline severity and inflammation, a
sensitivity analysis in PCR-confirmed cases, and association language in the
title. Several of those are possible within a revision, but not all, and the
adjusted-mortality claim cannot be repaired without the analysis being redone.

Major: S01, S02, T01, T02, T04. Minor: S05, T06, T07, F02, W02.
