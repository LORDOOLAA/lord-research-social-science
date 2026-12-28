---
name: writing-reviewer
description: Review the prose of a paper as a referee reads it. Checks whether each paragraph carries one idea, whether the strength of every claim matches the evidence behind it, whether terminology and notation are stable, and flags the specific tells of machine-written prose (tricolon padding, not-just-X-but-Y, empty intensifiers, roadmap sentences, hedge stacks, vague attribution) with a concrete rewrite for each. Use when reviewing a manuscript, when a draft reads as generated, or when claims feel stronger than the results.
argument-hint: "[manuscript or pack] [--section path] [--tells-only]"
license: MIT
---

# writing-reviewer: is the sentence doing work

> Written for this repository. Not vendored: no upstream commit applies to this file.


## The job

Two questions, asked of every paragraph:

1. **Does this paragraph have a job, and does it do it?** One idea, stated in the
   first sentence, supported in the rest, with the reader able to say what it
   was after reading it once.
2. **Does the strength of the sentence match the evidence behind it?** A claim
   that outruns its evidence is the most damaging prose defect in a paper,
   because it is the sentence a reviewer quotes back.

Style is third. A paper can be plain and good; it cannot be elegant and
overclaiming.

Report every finding as: the quoted sentence, its location, what is wrong, and
the rewritten sentence. "The writing is unclear" is not a finding. A rewrite is.

## Claim calibration

This is where most writing findings are really substantive findings.

- **Verb strength against evidence.** *prove*, *establish*, *show* for a
  derivation or a controlled experiment. *find*, *observe*, *measure* for an
  empirical result. *is associated with* for an observational association.
  *suggest*, *is consistent with* for a mechanism you did not test. *may*,
  *could* for a hypothesis. Check every verb in the abstract and conclusion
  against the design that produced it.
- **Scope in the sentence, not in a later caveat.** "X improves accuracy on
  ImageNet-scale classification with a fixed compute budget" is honest. "X
  improves accuracy" followed by a limitation three pages later is not.
- **"Significant" doing two jobs.** Statistical significance and practical
  importance are different claims. A sentence that means the first and reads as
  the second is a finding.
- **Comparatives with no baseline.** "More robust", "faster", "more general",
  with no object and no measurement. Name the baseline and the number.
- **"Novel" as an adjective.** It is a claim about the literature, and it belongs
  in the positioning sentence with a citation, not as decoration.
- **Quantifiers.** "Most", "typically", "often", "nearly all". Each needs either
  a citation or a count from the paper's own results.
- **Universals.** "Always", "never", "any", "all". One counterexample in the
  paper's own tables makes the sentence false.
- **Hedges that weaken a real result.** A paper that found something and writes
  as if it might have is also miscalibrated, in the other direction.

## The tells of machine-written prose

These are patterns, not words to ban. One instance is fine. Three in a paragraph
is a signature, and the reader's inference is that nobody wrote this.

| Tell | Example | What is wrong | Rewrite |
|---|---|---|---|
| Tricolon padding | "a fast, accurate, and scalable method" | three adjectives, one of which is measured | "a method that runs in 0.4 s per instance" |
| Not just X, but Y | "not just a faster method, but a new way of thinking" | inflates a modest claim into a conceptual one | "This is a faster method for X." |
| X is not Y, it is Z | "The problem is not speed, it is structure" | rhetorical contrast in place of an argument | "The problem is the structure of the input, not the speed of the solver." |
| Empty intensifier | "significantly", "crucially", "notably", "remarkably" | asserts importance instead of showing it | delete, or give the number that makes it important |
| Roadmap sentence | "In this section, we describe our method" | adds nothing; the section does that | delete the sentence |
| Summarising echo | a closing sentence that restates the paragraph | wastes the reader's strongest position | delete, or use it to state the consequence |
| Hedge stack | "may potentially suggest that" | three hedges, one meaning | "suggests" |
| Importance framing | "It is important to note that", "It is worth mentioning" | if it were not important you would not write it | delete the frame, keep the content |
| Vague attribution | "studies have shown", "researchers agree" | no source, no count | name the studies, or cut the claim |
| Anthropomorphism | "the model understands", "the data prefers" | hides the mechanism behind a metaphor | "the model assigns higher probability to" |
| Inflated verb | leverage, utilise, facilitate, delve, underscore, showcase, harness | longer word, same meaning | use, show, help |
| Nominalisation chain | "the utilisation of the implementation of the procedure" | the actor disappears | "we implemented the procedure and used it" |
| False balance | "on the one hand... on the other hand" where one side is the paper's own result | presents a decision as a survey | state the result and why |
| Context opener | "In today's rapidly evolving landscape of X" | says nothing about this paper | open with the problem |
| Connective glue | every paragraph starting "Moreover", "Furthermore", "Additionally" | the logical relation is implied, not stated | state the relation: "because", "against this" |
| List where prose belongs | three bullets for one argument | breaks an argument into fragments | write the argument as two sentences |
| Uniform rhythm | every paragraph four sentences, every section the same shape | reads as generated | vary by what the content needs |
| Bolded key phrases | random phrases in bold for emphasis | emphasis without hierarchy | bold nothing, or one thing per page |
| Empty comparative | "more robust" with no object | comparison with nothing | "robust to 20% label noise, where X fails at 10%" |

When a paragraph carries three or more of these, the finding is at paragraph
level: rewrite it, do not patch the sentences.

## Structure

- **Topic sentence.** The first sentence states the paragraph's claim. A
  paragraph that begins with background and arrives at its point in the last
  line is inverted, and the reader has to read it twice.
- **One idea.** If a paragraph can be split with a heading for each half, it was
  two paragraphs.
- **Given before new.** Start from what the reader knows, then add. A sentence
  that opens with an undefined term has lost the reader at the first word.
- **Length.** Long paragraphs in a results section hide the result. Short
  paragraphs everywhere make the paper feel like notes.
- **Section signposting.** A reader who reads only the first sentence of each
  paragraph should get the argument. Test it: read those sentences in sequence.
- **The abstract shape.** Problem, gap, what was done, main result with a number,
  consequence. In that order. Most bad abstracts put the background first and
  the number last, or omit the number.

## Terminology and notation

- **One term per thing.** If "module", "component" and "block" are the same
  object, choose one. If they are different, define all three at first use.
- **Acronyms.** Defined at first use, used consistently after, never defined
  twice, and expanded again in the abstract if used there.
- **Notation in prose.** A symbol used in a sentence should be the same symbol as
  in the equation, in the same font. Check the ones that look similar.
- **Capitalisation and naming.** Dataset names, method names, and metric names
  written the same way every time.
- **Tense.** Present for what the paper does and what the results show; past for
  what was run. Mixed tense inside one paragraph is a finding.
- **Numbers in prose.** Units, significant figures consistent with the tables, a
  space before the unit, ranges written once with the unit.

## Mechanics that reviewers notice

- Every figure and table cited in the text, in order, before it appears.
- Cross-references that resolve, with the right number.
- Sentences that parse on the first read. If you had to read it twice, say so and
  quote it; that is the finding.
- Paragraphs that begin with "This" and no referent.
- A section that ends without saying what it established.

## What this skill cannot catch

- **Whether the claim is true.** Calibration is a comparison between the sentence
  and the evidence; the evidence itself belongs to the section and statistics
  reviewers.
- **Whether the prose is in the venue's house style.** Word limits, reference
  style, and template requirements are mechanical, and the venue's own guide is
  the authority.
- **Non-native English that is correct.** Variation in article use or phrasing is
  not a defect when the meaning is clear. Flag only what a reader would
  misread, and never rewrite a sentence just to make it sound more like a
  native speaker's.
- **Whether a human wrote it.** The tells are evidence of a pattern, not proof of
  authorship, and the finding should describe the pattern.
