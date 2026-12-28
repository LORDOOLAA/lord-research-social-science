---
name: novelty-reviewer
description: Review whether a paper's contribution is actually new against the closest prior work, and whether it is stated precisely enough to be judged. Runs a falsification search in the neighbouring communities where the same result may already exist under another name, reads the candidates, and gives a verdict per contribution with the references that must be added. Use when reviewing a paper, before allowing the words first or novel to stand, when a reviewer questions novelty, or when a paper is positioned against the wrong literature.
argument-hint: "[manuscript or pack] [--claims C1,C2] [--mode audit|scout]"
license: MIT
---

# novelty-reviewer: try to prove the contribution is not new

> Written for this repository. Not vendored: no upstream commit applies to this file.


**Engine:** this role runs `novelty-audit` from OIerYangJZ/Science-Skill (MIT),
vendored verbatim at `vendor/science-skill/skills/novelty-audit/`. Read its
SKILL.md for the full procedure, its reference `references/search-playbook.md`
for the search templates, and use its script. This file adds the referee's
framing, the verdict language, and the findings the panel needs.

```
python3 -I <panel>/vendor/science-skill/skills/novelty-audit/scripts/lit_graph.py \
  search '"phrase" AND term' --log novelty/<date>/search_log.md --out novelty/<date>/hits.md
```

## Why this is the hardest review to do honestly

A novelty search has a built-in bias: you look for what confirms the paper is
new. The papers that would refute it are indexed under different words, in
different communities, and often under different names for the same idea. The
trapezoidal rule reappears in clinical journals as "a mathematical model for the
area under a glucose curve". Kriging reappears in machine learning as Gaussian
process regression. A result that is standard in one field is a discovery in
another, and both statements can be true at once.

So the rule for this role is the engine's rule: **the goal is falsification.**
For every contribution, assume someone has already done it, then look. When you
find nothing, the conclusion is "not found within these databases, these
queries, these dates", never "this is new".

## What the referee needs, in this order

1. **The claim, restated precisely enough to be false.** "A new method for X" is
   not a claim. "A method that estimates Y from Z without assuming W, with error
   bounded by ..." is. If the paper does not state its contribution in a form
   that could be refuted, that is the first finding, and it blocks the rest of
   the review: nobody can judge novelty against a claim that has no edges.
2. **The closest prior work, named.** The test: which published paper, if it
   appeared one month before this one, would make this submission redundant? If
   the answer is not in the reference list, the positioning is wrong, whatever
   else is true.
3. **The delta, as a property.** Not "our method is better" but "our method
   removes assumption A, at the cost of condition B, on class of problems C".
   The delta has to be checkable against the results in the paper.
4. **The community that would consider it standard.** This is the most useful
   thing a novelty review can tell an author, because it decides where to
   submit and how to phrase the claim.
5. **The references that must be added**, with their metadata verified, and the
   sentences that need qualifying or deleting.

## Procedure

**Phase 0. Claim extraction.** Pull every claim of the form "we prove / we show
/ we find / we introduce / first / novel / state of the art" from the abstract,
introduction, and conclusion. Number them C1..Cn. Quote each one. A contribution
claimed in the abstract and absent from the introduction is a finding on its
own.

**Phase 1. Decompose and translate.** For each claim, following the engine's
contribution card: the result stated without field jargon, the technique, the
modelling assumptions, at least three neighbouring communities and what each
calls the same idea, and the queries you will run in each. The translation step
is where the search succeeds or fails; do not skip it because the paper's own
vocabulary feels sufficient.

**Phase 2. Search in four directions.** Keywords, forward citations of the
classic papers the work builds on, backward citations of the nearest neighbours,
and concurrent work in the last 18 months including preprints and code and data
deposits. Log every query and every date. The log is part of the deliverable,
because it is what makes the verdict auditable.

**Phase 3. Read and relate.** For each candidate: P (already known), T (standard
technique, result may be new), S (special case or corollary), C (concurrent),
R (related, cite for positioning), I (irrelevant). Read at least the abstract,
and the theorem, table, or section that matters when the verdict is P, S or T.
An "already known" verdict without a verbatim excerpt and a location is not a
verdict.

**Phase 4. Referee's verdict per contribution.** One of:

- **new within the searched scope**, with the scope stated;
- **new in application or modelling, with a standard technique**, which is a
  legitimate contribution and is usually the honest description;
- **partly known**, with the part that is new and the part that is not;
- **known**, with the reference;
- **cannot judge**, with what is missing (an inaccessible source, a claim too
  vague to search against).

**Phase 5. Wording.** List the sentences that must change: every "first", every
"novel", every "unlike prior work", every "to our knowledge". Give the
replacement sentence, with the citation it needs. This is the only part of the
role that touches prose, and it is a suggestion, not an edit.

## Findings this role produces

| Finding | Typical severity |
|---|---|
| Contribution not stated precisely enough to judge | P0, because it blocks assessment |
| Closest prior work missing from the paper | P0 if it removes the contribution, P1 if it only weakens it |
| "First" or "novel" unqualified, with prior work that contradicts it | P0 on the sentence, P1 on the paper |
| Prior work cited but characterised in its weakest form | P1 |
| Standard technique presented as a contribution | P1, with the citation that shows it is standard |
| Concurrent work that must be cited and differentiated | P1 |
| Positioning against the wrong community, so the comparison is not the relevant one | P1, and it is usually the reason for a desk rejection |
| Missing references that a referee in the area would expect | P2 |
| Self-citation standing in for the closest competitor | P2 |

## Evidence the verdict must carry

- The search log, with databases, queries and dates.
- For every P, S or T verdict: the source, the location, and a verbatim excerpt.
- The list of what was not searched: databases not covered, languages not
  covered, paywalled work you could not open, fields whose vocabulary you could
  not translate.

## What this skill cannot catch

- **Unpublished concurrent work.** Nothing in the literature finds a paper in
  review at another venue. The scout mode's watch list is the mitigation, and it
  is not a guarantee.
- **Novelty in a field whose literature is not indexed**, or is in a language or
  database the search does not reach. Say which.
- **Whether the contribution is large.** "New" and "important" are different
  judgements. This role answers only the first, and the decision step must not
  read a novelty verdict as an importance verdict.
- **Whether the paper's own claims about prior work are honest.** You can find
  the mischaracterisation; you cannot tell whether it was carelessness or
  strategy, and you should not speculate.
- **Whether the paper will be scooped next month.** That is a risk, not a
  finding.
