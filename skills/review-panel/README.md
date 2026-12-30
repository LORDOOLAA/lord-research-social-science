# The review panel

Seven reviewers and a decision step that go through a finished paper and leave
nothing out. Each reviewer owns one kind of failure and has a checklist of what
that failure looks like, not a list of things to praise.

> Written for this repository. Not vendored: no upstream commit applies to the panel or its seats. The one vendored piece is `vendor/science-skill/`, credited in `CREDITS.md`.

The panel is not a writing assistant. It does not improve the paper. It finds
what is wrong with it, proves it, and writes the verdict the way a referee
would.

## The roles

| # | Skill | Owns | Runs on |
|---|---|---|---|
| 01 | `panel` | isolation, version pinning, dispatch, verification of every claimed error, assembly | the whole paper |
| 02 | `section-reviewer` | abstract, introduction, related work, method, setup, results, discussion, limitations, conclusion, and the seams between them | section by section |
| 03 | `statistics-reviewer` | test choice and assumptions, multiplicity, effect sizes, error bars, what the claim outruns | the analysis |
| 04 | `novelty-reviewer` | whether the contribution is new against the closest prior work, and whether it is stated precisely enough to be judged | the contribution |
| 05 | `reproducibility-reviewer` | seeds, environment, data and code availability, and whether the artefact produces the reported numbers | the artefact |
| 06 | `figures-tables-reviewer` | does every figure support the sentence that cites it, are captions honest, is anything hidden or double-plotted | every display |
| 07 | `citation-reviewer` | does every reference exist, is it the right work, is it retracted, does the text represent it fairly | every citation |
| 08 | `writing-reviewer` | structure, claim calibration, terminology, and the tells of machine-written prose | the prose |
| 09 | `decision` | weighs all of it, separates majors from minors, writes the verdict and what would change it | everything above |

`01-panel` runs first and last: it packs and pins the manuscript, dispatches
02-08, verifies their findings, then hands the verified set to `09-decision`.

## Order

```
01 panel: intake -> pack -> pin -> dispatch
   |-- 02 section ----|
   |-- 03 statistics  |
   |-- 04 novelty     |   in parallel, each on its own copy of the pack
   |-- 05 reproducibility
   |-- 06 figures/tables
   |-- 07 citations   |
   |-- 08 writing ----|
01 panel: verify every P0/P1 -> verified_issues.md
09 decision: verdict, majors, minors, what would change it
```

Reviews run in parallel because they must be independent. A statistics reviewer
who has read the section reviewer's report starts agreeing with it. Cross-reading
happens once, at the decision step, where disagreement between reviewers is
preserved rather than smoothed away.

## Shared conventions

Every role writes the same shape of finding, so the decision step can weigh them
and the author can act on them.

```
[ID] [severity] [SUBSTANTIVE|WORDING]
Location:   section, or file:line, or Fig/Table number
What:       the defect, in one sentence
Evidence:   the quoted sentence, the recomputed number, the record you opened,
            or the command you ran
Change:     the smallest change that fixes it
```

Severity:

- **P0 blocking.** The central claim is unsupported, contradicted, or wrong, or
  a factual or statistical error changes a conclusion. Needs new analysis, a
  new experiment, or text that gives up part of the claim.
- **P1 major.** A competent reader cannot check, use or trust a result as
  presented: missing baseline, missing n, unstated error bars, an artefact that
  does not reproduce, prior work misrepresented. The paper cannot go out as it
  stands, but most P1s are fixable without new results.
- **P2 minor.** Precision, clarity, citation form, presentation.
- **P3 optional.** Taste, suggestions, things the author may reasonably refuse.

Two rules that make the scale mean something:

1. **Nothing is a finding without evidence.** A quote with a location, a
   recomputed number, a record you opened, or a command you ran. Impression is
   not a finding, and a lead is not a finding until it is checked.
2. **Every P0 and P1 is verified by the panel lead before it reaches the
   verdict.** Verdicts are CONFIRMED, PARTIALLY CONFIRMED, REFUTED, NOT CHECKED.
   A refuted finding is kept in the record so it is not raised again.

## Output

```
panel/<YYYY-MM-DD>/
  pack/                 isolated copy of the manuscript, author notes excluded
  PIN.json              hashes: line numbers in the reviews refer to this version
  reports/02-section.md ... reports/08-writing.md
  verification.md       one row per claimed error, with the verdict
  verified_issues.md    computed from verification.md
  decision.md           the verdict
```

## What this panel is sourced from, and what is ours

| Skill | Origin |
|---|---|
| 01 panel | original. Run discipline (isolation, pinning, verified findings) follows `mock-review` by OIerYangJZ, MIT, vendored under `vendor/science-skill/` |
| 02 section reviewer | original |
| 03 statistics reviewer | original |
| 04 novelty reviewer | original role; engine is `novelty-audit` by OIerYangJZ, MIT, vendored verbatim |
| 05 reproducibility reviewer | original role; engine is `experiment-integrity` by OIerYangJZ, MIT, vendored verbatim |
| 06 figures and tables reviewer | original |
| 07 citation reviewer | original role; engine is `skills/citation-audit` (`citation-validator-prib`, MIT), the repository's single citation verifier |
| 08 writing reviewer | original |
| 09 decision | original |

Everything under `vendor/` is byte-for-byte upstream with its licence and its
commit recorded in `vendor/science-skill/PROVENANCE.md`; that folder holds only the
three engines the seats run and the four library modules they import. Nothing in the nine
role directories came from anywhere else. Where a role calls a vendored engine,
its SKILL.md says so at the top.

The nine role directories are original work and carry whatever licence the
repository uses. The vendored tree keeps its own MIT licence, unmodified, and
`vendor/science-skill/PROVENANCE.md` records the repository, the commit and
exactly which files were copied.

## Merging into the repository

The panel is self-contained: `review-panel/` can sit anywhere in the tree and
nothing outside it is needed. Two ways to take it:

- **Keep it as a subtree.** One directory, nine skills inside, README at the top
  of it. This is the layout the relative engine paths assume.
- **Flatten it into the numbered pipeline.** Move the nine directories to the
  top level and renumber them, keep `vendor/` at the panel root, and update the
  `<panel>/vendor/...` paths in `01-panel`, `04`, `05` and `07`. The engines find
  their shared library by walking up three directories from their own scripts,
  so the vendored tree must keep the shape `vendor/science-skill/skills/<name>/scripts/`.

## Validation

The panel was run on two papers with documented problems before this version was
released: Bem (2011) against the published critique by Wagenmakers et al., and
Maghbooli et al. (2020) against its Expression of Concern and retraction notice.
Of thirteen documented problems it found nine, partly found three and missed one;
none of its findings was contradicted by the record, and two were corrected by
its own verification step before reaching a verdict. The run, the misses and the
fixes are in `validation/report.md` and `CHANGELOG.md`. The folder is evidence,
not machinery: it can be removed without affecting the panel.

## Where the findings actually come from

Two runs on the same 12,000-word results paper, plus the two documented-problem
papers in `validation/`, put a pattern on the record that a reader should know
before trusting a verdict: the seats that found things were the ones whose
checklist ends in a number recomputed, a record opened or a file run.

The statistics and figures seats found nothing by reading that paper. Every wrong
number in it was found by a reviewer who left the seat, wrote a few lines against
the artefact and compared what came out with what the text said; six of the eight
known-wrong numbers came from those recomputations. The seats that judge rather
than compute were the thin ones: the novelty seat cannot open the candidates it
names, so its verdict is "not found within these queries" rather than a
comparison, and the writing seat returns the same three findings on any
manuscript.

Read that as the panel's shape rather than a list of bugs. A checklist that ends
in "recompute this and compare" produces findings. A checklist that ends in
"consider whether" produces impressions, and this panel's own rules say an
impression is not a finding. When a run comes back thin, the first question is
which seats had something to execute, not whether the paper was clean.

What that implies is not yet in the seats: a stated computation from the paper,
run against the artefact, with the paper's number printed beside the computed
one. Until it is, an honest report says which numbers were recomputed and which
were only read.

## What the panel cannot do

- **It is not peer review.** It cannot tell an author what a specific editor or
  reviewer will decide, and its verdict carries no authority.
- **Novelty is bounded by what it searched.** The novelty reviewer reports
  "not found within these databases, these queries, these dates", never "this is
  new". Unpublished concurrent work is invisible to it.
- **It cannot verify what it cannot read.** Paywalled sources, restricted data,
  and code that needs unavailable hardware are recorded as NOT CHECKED with the
  reason, not guessed at.
- **It cannot run a reproduction it has no budget for.** A rerun that needs
  hours of compute or paid API calls is proposed, not assumed.
- **It does not fix the paper.** Every role diagnoses. Edits are the author's,
  or a separate job.
- **It cannot see the paper the authors meant to write.** If the text is
  ambiguous, the finding is "this is ambiguous", not "the method is wrong".

## Where it sits in the pipeline

The panel is a gate, not a stage. It runs after the manuscript exists and
before submission, and again after a revision round (with fresh reviewers, since
the first set has already seen the paper and is no longer independent).

It expects two neighbours that it does not contain:

- the **checker layer**, which proves numbers, DOIs and figure geometry
  mechanically. The panel's citation and figure roles call those checkers when
  they are installed and fall back to their own lists when they are not;
- the **writing skills**, which produce and polish text. The writing reviewer
  only judges; it does not rewrite.
