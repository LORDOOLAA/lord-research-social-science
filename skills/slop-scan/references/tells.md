# The tells, with a rewrite for each

The scanner's rule ids are here so a finding can be looked up and quoted. Every entry has the pattern, why it reads as machine-written, and a rewrite that keeps the meaning.

## Empty emphasis

**R003 empty intensifier.** `very`, `extremely`, `remarkably`, `really`, `quite`, `rather`.
The word adds intensity and no information. In a paper the degree is a number.
Before: "The method is extremely effective on long sequences."
After: "The method improves accuracy by 4.1 points on sequences over 4k tokens (Table 3)."

**R004 hype adjective.** `crucial`, `pivotal`, `unprecedented`, `seamless`, `holistic`, `state-of-the-art`.
Before: "Calibration is crucial for clinical deployment."
After: "Miscalibrated probabilities change treatment decisions at the 0.5 threshold (Section 5.2)."

**R005 ambiguous technical adjective.** `robust`, `comprehensive`, `novel`, `powerful`.
These are real terms of art and also filler. Keep them only where they are defined. "Robust to label noise up to 20%" is a claim. "A robust framework" is not.

**R021 significant with no test.** `significant` is a statistical word. If the sentence carries no test, statistic, interval or effect size, either name the test or drop the word. Reviewers read an unqualified "significant" as either sloppiness or inflation.

## Formulaic contrast

**R001 not just X but Y.** The frame promises that the second half is more than the first, then delivers a synonym.
Before: "Our method is not just faster but also more accurate."
After: "Our method is 2.4x faster at equal accuracy (Table 2)."

**R002 negate then assert.** "It is not a tool. It is a way of working."
Two fragments where one sentence would do, and the negation carries no information.
After: "It changes how the team reviews results, because it runs on every commit."

**R007 significance tail.** A comma, a participle, and a claim nobody made.
Before: "Accuracy rose 6 points, highlighting the importance of data quality."
After: "Accuracy rose 6 points, which suggests label noise was the bottleneck; Section 6 tests this."

## Stock phrasing

**R006 AI lexicon.** `delve` (study), `leverage` (use), `underscore` (show), `showcase` (show), `garner` (win), `utilize` (use), `myriad` (many), `plethora` (many), `tapestry` (cut it), `realm` (field), `foster` (support), `empower` (let), `streamline` (simplify), `harness` (use), `navigate` (work through), `landscape` (field), `testament` (evidence).

**R011 serves as.** "The dataset serves as a benchmark" means "is a benchmark". Use `is` unless the role really is functional.

**R018 plays a crucial role in.** The phrase hides the verb.
Before: "Attention plays a crucial role in the model's accuracy."
After: "Attention raises accuracy by 3.2 points; removing it drops the model to the majority class (Table 4)."

**R019 stock metaphor.** `paves the way for` (lets), `sheds light on` (shows), `opens the door to` (allows), `at the forefront of` (among the first to), `in the realm of` (in), `a growing body of` (several studies), `is a testament to` (shows).

**R012 false range.** "from theory to practice", "from data to decisions". A range needs two measurable endpoints. If there are none, name the two things.

## Padding

**R013 wordiness.** `due to the fact that` (because), `in order to` (to), `a large number of` (many), `prior to` (before), `in the event that` (if), `it should be noted that` (cut), `with respect to` (for), `in terms of` (in), `has the ability to` (can), `make use of` (use), `at this point in time` (now).

**R008 empty summary.** "Overall, these results demonstrate that our method is effective."
The sentence restates the section. Replace it with the finding and its size, or delete it.
After: "The gain holds across all four seeds (mean 3.1 points, s.d. 0.4)."

**R009 meta-commentary.** "It is important to note that", "Notably", "Interestingly". The reader decides what is interesting. Delete the frame, keep the fact.

**R020 hedge stack.** `may potentially`, `could possibly suggest`, `it seems that ... might`. One hedge per claim, and only where the evidence is genuinely partial. Two hedges in one sentence usually means the author has not decided what the result is.

**R022 nominalisation chain.** "the implementation of the optimisation of the pipeline". Use a verb: "we optimised the pipeline".

## Rhythm

**R014 three abstract nouns.** "robust, comprehensive, and efficient". Three properties, no measurements. Keep the one you measured, or give a number for each.

**R015 em dash density.** More than two per thousand words reads as a stylistic tic in a paper. Commas, colons and full stops carry the same work.

**R016 colon reveal.** "The result: devastating." A blog rhythm. In a paper, write the sentence.

**R017 rhetorical scaffold.** "Let us consider", "Here's the thing", "Imagine a world". Start with the substance.

**R010 self-posed question.** "Why does this matter?" Ask it in the review, not in the manuscript.

## What no rule here can see

A sentence can pass every rule and still be empty, vague, or false. The scanner is a floor. The judgement calls are in `deslop`: register, rhythm, whether a claim is earned. And whether a number is right is `number-audit`'s job, not this one's.
