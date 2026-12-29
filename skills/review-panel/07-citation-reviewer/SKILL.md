---
name: citation-reviewer
description: Verify every reference in a paper and every sentence that cites one. Resolves DOIs, arXiv and PubMed identifiers against Crossref, DataCite, arXiv and Europe PMC, flags fabricated or mistyped entries, retractions, errata and preprints that were later published, checks that the reference list and the in-text citations are in the citation style the target requires, read from `citation_style` in the project's `capabilities.yaml`, and then checks whether the cited work actually says what the sentence claims. Use when reviewing a manuscript, checking a bibliography, auditing an AI-compiled reference list, or before submission.
argument-hint: "[refs.bib | manuscript.docx | manuscript.pdf | survey.md] [--claims]"
license: MIT
---

# citation-reviewer: every reference is real, and every sentence is supported

> Written for this repository. Not vendored: no upstream commit applies to this file.


**Engine:** this role uses `citation-audit` (`citation-validator-prib`, MIT), the
repository's single citation verifier, at `skills/citation-audit/`. Its `SKILL.md`
has the full procedure and `scripts/cv.py` does the metadata and claim work. This
file adds the referee's checks on top.

**A LaTeX paper first.** The engine reads `.bib`, `.ris`, `.json`, `.docx`, `.pdf`,
`.txt` and `.md`. It does not read `.tex`: handed the manuscript it reads the whole
file as one reference list and returns the preamble as author names. On a
14,000-word paper with 19 `\bibitem` entries that was 144 "references" and none of
the real ones, exit 0, no warning. Convert the block first and check the keys:

```
python3 -I scripts/tex_bib.py main.tex --out work/refs.bib      # thebibliography -> .bib
python3 -I scripts/tex_bib.py main.tex --check work/refs.bib    # every key in, every key out
```

`--check` exits 1 if a key went missing, so run it before anything else. A paper
whose bibliography is already a `.bib` skips both lines.

The conversion keeps the fields the audit needs. A journal reference comes out
`@article` with its journal, volume, number and pages whether the journal name was
emphasised or written plainly, and a conference paper comes out `@inproceedings`
with its booktitle and pages. A reference it cannot classify stays `@misc` and is
listed as "no venue" in the summary, which is a finding to look at rather than a
silent gap: a `@misc` entry has no journal for the audit to compare against.

```
# parse the reference list and the in-text citations
python3 -I ../../citation-audit/scripts/cv.py extract work/refs.bib --out work/refs.json

# audit: existence, metadata, retraction notices and citation links
python3 -I ../../citation-audit/scripts/cv.py audit work/refs.bib \
  --refs work/refs.json --out work/audit --lang en
```

**Audit in batches, and say what you did not reach.** The engine has no
per-reference time limit, and one slow reference stops the whole run: those 19
references never finished in 100 seconds, while the same list in batches of four
came back in 6, 17, 12 and 8 seconds with one batch still hanging at 30. Split the
`.bib` into batches of about five, give each batch a wall-clock `timeout`, keep the
reports that came back, and record the batches that did not. A partial audit is a
result; an empty audit reported as a clean one is not. `--offline` re-runs a batch
from the stored responses and lists what is missing, which is the cheapest way to
close one that timed out.

The audit writes `report.md`, `audit.csv` and `audit.json`. It never edits the
bibliography, and neither do you. For the claim-support pass, follow step 6 of
`citation-audit/SKILL.md` and hand the verdicts back with `--claims`.

## Two levels, and the second is the one that matters

**Level 1, does the reference exist and is it recorded correctly.** Authors,
title, year, venue, volume, pages, DOI. The engine resolves each against
Crossref, DataCite, arXiv and Europe PMC and flags mismatches, retractions,
errata, and preprints that have since appeared in a journal. Every ERROR is
opened by hand before it is reported, because the matcher can find the wrong
paper with the right title, and a bibliography can legitimately use a different
form of a venue name.

**Level 2, does the cited work support the sentence.** Correct metadata says
nothing about whether the citation is honest. The engine extracts every sentence
that cites each key and marks the ones that attribute a result or a property to
the source. You then read the source and give one of four verdicts: **supports**,
**partially supports**, **does not support**, **cannot verify**.

Check these first, because they are where the failures are:

1. Every claim-citation in the abstract, introduction and conclusion.
2. Sentences with a number in them, or with "first", "optimal", "proved",
   "impossible", "always", "never".
3. Citations used as the premise of this paper, or as the baseline it beats.
4. Sentences that cite a review but state a specific result.
5. Sentences that attribute a method to a paper that proposed something adjacent.

## The form the target requires

Metadata can be right and the reference list still wrong, because a venue asks for a
particular style and rejects a paper that does not use it. Read the style before you
read the entries:

```
# frame: citation_style in the project's capabilities.yaml
venue | venue:NAME | apa7 | mla9 | chicago-author-date | chicago-notes | ieee | vancouver | bst:PATH | unset
```

**When a style is set, check the form against it.** Four things, in this order, because
this is the order a copy editor reads them:

1. **Reference list order.** Alphabetical by first author for the author-date schemes
   (APA, MLA, Chicago author-date); order of first appearance in the text for the numeric
   ones (IEEE, Vancouver, Chicago notes with a numbered list). A numeric list that is
   alphabetical, or an alphabetical list that is in citation order, is a mechanical reject.
2. **In-text form.** `(Smith, 2020)` for author-date, `(Smith 2020)` where Chicago drops the
   comma, `[12]` for IEEE, superscript or `(12)` for Vancouver as the venue asks, and
   footnotes for Chicago notes. A paper that mixes two schemes in one document is worse
   than one that uses the wrong scheme consistently.
3. **Punctuation of the scheme.** Where the period sits, whether the year is parenthesised,
   `&` versus `and` before the last author, the `et al.` threshold (APA 7 at three or more
   authors from the first citation, MLA at three, Chicago at four), and the page range form.
4. **Abbreviations.** Journal titles abbreviated or spelled out as the style requires, month
   names, edition and volume forms, and the treatment of `doi:` versus a full URL.

For `venue` or `venue:NAME`, the venue's own published style governs and overrides any
general choice, so check against the venue's author guide or template. **Name the document
and the part of it you used**, because "checked against the venue guide" cannot be checked
by anyone else and "Springer's reference style guide, section 4.1" can. Where you cannot
obtain the guide, say which document you looked for and did not find, then check the
mechanical items above, which every style agrees on.

**When the field says `unset`, do not pick a style.** Report that the citation style is not
fixed, and check only the two things that need no style: every claim has a source, and every
source is cited by a claim. Name the field so the author can settle it, and note that the
style has to be fixed before the writing stage; `capability-profile` blocks a plan there
while it is unset.

Style findings are P2, except where the venue desk-rejects on format, which the venue's own
guide will say and which makes them P1.

## The referee's additional checks

These are not in the engine and they are what a reviewer notices:

- **Citation needed.** A specific, checkable claim with no citation: a
  prevalence, a prior result, a claim that "most methods do X", a definition
  attributed to the field.
- **The wrong version.** Citing the preprint where the published version exists,
  or citing the conference version where the journal version has a corrected
  result. Flag it and say which to cite.
- **A retracted or corrected work.** The engine flags RETRACTED and
  HAS_ERRATUM; the referee's job is to check whether the erratum changes the
  specific result the sentence relies on. A retracted citation used as a premise
  is a P0.
- **A review cited for a primary claim.** "Studies show X [review]" is fine for a
  field summary and not fine for a specific number.
- **Misattribution between authors.** A result attributed to the wrong group, or
  to a paper that replicated rather than originated it.
- **Citation loading.** A block of self-citations, or citations to work that is
  never discussed, added to raise a count. Look for citations that appear only in
  the reference list and in a list-like sentence.
- **The closest prior work absent.** The novelty reviewer owns the search; you
  own the observation that the reference list has no entry from the group that
  works on exactly this problem.
- **"et al." hiding a two-author paper**, or a collaboration author treated as a
  person.
- **A preprint presented as settled.** "It has been shown that X" over an arXiv
  preprint with no peer review, where X is load-bearing for the paper.
- **Over-reliance on one source** for several independent claims.
- **A citation that contradicts the sentence's direction**: cited for support,
  and the source argues the opposite. This is the worst one and it survives
  review because nobody checks.
- **Missing DOIs** where the venue requires them, and dead links in a
  "available at" citation.

## Verdict per reference

| verdict | meaning | severity |
|---|---|---|
| resolves, supports | metadata correct, sentence supported | none |
| resolves, partially supports | the source supports part of the sentence | P1, with the part that fails |
| resolves, does not support | the sentence says something the source does not | P0 if the sentence is load-bearing, else P1 |
| resolves, cannot verify | the source is inaccessible or the claim is too vague to check | record as NOT CHECKED with the reason |
| not found | no record in the databases searched | P0 candidate: the author must produce the source |
| retracted | the work is retracted | P0 |
| preprint superseded | a published version exists | P2, with the correct entry |

"Not found" is not "fabricated". Books, theses, standards, software, government
reports, archives and much of the humanities are absent from these databases, and
many legitimate works have no DOI. The finding is "not found in Crossref,
DataCite, arXiv, Europe PMC on this date", and the author either produces the
source or removes the claim.

## Report

- **The style check, with its evidence**: the style the profile names, the document and
  section you checked the form against, and the deviations you found. When the style is
  unset, say so and say what the pairing-only pass covered instead.
- **Must fix**: confirmed errors (nonexistent entries, wrong authors or volume,
  retractions) and sentences the cited work does not support. For each: the
  current text, the correct information, the record link, the affected sentence.
- **Should fix**: superseded preprints, errata, missing DOIs, partially supported
  claims, with a suggested rewrite.
- **Cannot verify**: what you could not open, and why.
- **Engine false positives**: list them, so the next run is cleaner.

## What this skill cannot catch

- **Whether the source is right.** A real paper can be wrong, and a citation can
  faithfully represent a wrong result. That is the statistics reviewer's and the
  field's problem.
- **Paywalled sources you cannot open.** Recorded as cannot verify, never guessed.
- **Fabricated sources in a format the engine cannot parse** (a scanned
  bibliography, a superscript-numeric Word file after text conversion). Those
  need a manual pass, and you should say you did one.
- **A house style you were never given.** If the venue's guide is not obtainable, the form
  check covers only what every style agrees on, and the report says which part it could not do.
- **Whether the citation was added to game a metric.** You can see the pattern;
  you cannot see the intent, and the finding should describe the pattern.
