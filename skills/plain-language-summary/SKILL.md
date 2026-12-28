---
name: plain-language-summary
description: "Write the version of the paper for people outside the field: what was asked, what was done, what was found, what it does not mean. Use for the abstract's last sentence, a press note, a department page, a funding report, or any time someone asks what the paper is about in one paragraph."
license: MIT
metadata:
  origin: original
  written-by: this repository
stage: shipping
---

# Plain-language summary

> Original work. Not vendored. Every other skill in `skills/` is credited in `CREDITS.md`; this one is ours.

The plain-language version is not the abstract with simpler words. It is a different document with a different reader: someone smart who does not know the jargon, does not care about the method, and will decide in twenty seconds whether to keep reading.

## Procedure

1. **Scaffold the five parts.**

   ```bash
   python3 scripts/plain_language.py --init --out summary.md
   ```

   The template is: the question in one sentence, what was done, what was found (one number, in units a person can picture), what it does not mean, and why it matters. If a part has nothing to say, the summary is not ready.

2. **Write it from `results/claims.md`, not from the abstract.** The claims ledger already carries the strength of each finding. Do not promote a null result into a finding while translating.

3. **Check the reading level and the jargon.**

   ```bash
   python3 scripts/plain_language.py --check summary.md --terms terms.txt
   ```

   It reports the Flesch reading ease, the longest sentences, passive constructions, unexpanded acronyms, nominalisations, and any word from your jargon list that survived.

4. **Aim for a reading ease above 50 and no sentence over 25 words.** That is roughly a newspaper science page. Under 30 is children's book; over 60 is a literature review.

5. **Have someone outside the field read it.** One question: what did they think the paper found? If their answer is not your finding, rewrite, do not explain.

## What the checker measures

- Flesch reading ease and the estimated grade level.
- Sentences over 25 words and over 35 words, listed so you can cut them.
- Passive constructions per 100 words, with the worst offenders quoted.
- Acronyms used before they are expanded, and acronyms never expanded at all.
- Nominalisations ("utilization", "implementation") that hide the verb.
- Words from `terms.txt`, the jargon list you keep for the project.
- Hedges and boosters ("may", "suggests", "clearly", "proves"), which change the claim's strength without anyone noticing.

## Rules

- One number, not five. A reader remembers one.
- No figure references, no citations, no method names unless the method is the point.
- "We found" is fine. "It was found that" is not.
- Say what the result does not show. It is the part that makes the rest credible.
- Never let the plain version claim more than the paper. If the paper says association, the summary says association.
- Write it before the press office does, or they will write it for you.

## Handoff

The summary goes to the department page, the funding report, and the last sentence of the abstract. `lab-weekly-report-skill` reuses its "what it does not mean" paragraph, which is the part most people get wrong when they talk about their own work.
