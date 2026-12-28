---
name: citation-reviewer
description: Verify every reference in a paper and every sentence that cites one. Resolves DOIs, arXiv and PubMed identifiers against Crossref, DataCite, arXiv and Europe PMC, flags fabricated or mistyped entries, retractions, errata and preprints that were later published, and then checks whether the cited work actually says what the sentence claims. Use when reviewing a manuscript, checking a bibliography, auditing an AI-compiled reference list, or before submission.
argument-hint: "[refs.bib | manuscript.docx | manuscript.pdf | survey.md] [--claims]"
license: MIT
---

# citation-reviewer: every reference is real, and every sentence is supported

> Written for this repository. Not vendored: no upstream commit applies to this file.


**Engine:** this role uses `citation-audit` (`citation-validator-prib`, MIT), the
repository's single citation verifier, at `skills/citation-audit/`. Its `SKILL.md`
has the full procedure and `scripts/cv.py` does the metadata and claim work. This
file adds the referee's checks on top.

```
# parse the reference list and the in-text citations
python3 -I ../../citation-audit/scripts/cv.py extract refs.bib --out work/refs.json

# audit: existence, metadata, retraction notices and citation links
python3 -I ../../citation-audit/scripts/cv.py audit refs.bib \
  --refs work/refs.json --out work/audit --lang en
```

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
- **Whether the citation was added to game a metric.** You can see the pattern;
  you cannot see the intent, and the finding should describe the pattern.
