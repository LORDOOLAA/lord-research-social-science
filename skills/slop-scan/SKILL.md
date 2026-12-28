---
name: slop-scan
description: "Scan academic prose for AI writing tells and report every hit with file, line, the matched span and a concrete rewrite. Use before submitting or reviewing a manuscript, abstract, cover letter, grant narrative or response to reviewers. Deterministic and offline; pairs with the deslop skill, which rewrites what this finds."
metadata:
  origin: original
  stage: writing
  inputs: ".tex, .md, .txt, .rst"
  reports: "findings with file:line:col, rule id, rewrite; gate PASS/FIX/HOLD"
  runtime: "python3, standard library only"
---

# slop-scan

Find the sentences that read as machine-written, at the line they sit on, with the edit that fixes them.

`deslop` (vendored beside this skill) is the catalogue and the rewriting judgement. This is the scanner: it runs the same tells as rules over a manuscript and prints one line per hit. Run it first, then use deslop to rewrite the flagged sentences. A reviewer who says "this reads like AI" is not wrong and not helpful; a list of forty lines with fixes is both.

## What it checks

Twenty-two rules, in five families. Every rule has a fixed id, so a finding can be quoted in a review or suppressed with a reason.

**Empty emphasis.** Intensifiers that add nothing (`very`, `extremely`, `remarkably`), hype adjectives (`crucial`, `pivotal`, `robust`, `seamless`, `novel` used more than once), and `significantly` with no test named.

**Formulaic contrast.** `not just X but Y`, `not only X but also Y`, the `It is not X. It is Y.` fragment pair, and the significance tail (`..., highlighting the importance of ...`).

**Stock phrasing.** The AI lexicon (`delve`, `leverage`, `underscore`, `showcase`, `garner`, `tapestry`), the `serves as` dodge, `plays a crucial role in`, `paves the way for`, `sheds light on`, `a growing body of literature`, and false ranges (`from theory to practice` with no numbers at either end).

**Padding.** Wordiness pairs with a one-word replacement (`due to the fact that` becomes `because`), meta-commentary (`It is important to note that`), empty summary sentences (`Overall, these results demonstrate ...`), and the hedge stack (two hedges in one sentence: `may potentially suggest`).

**Rhythm tells.** The three-item list of abstract nouns, the em dash count per thousand words, the colon reveal (`The result: devastating.`), and the self-posed question.

## How to run it

```bash
python3 scripts/slopscan.py paper.md
python3 scripts/slopscan.py sections/*.tex --min-confidence medium
python3 scripts/slopscan.py paper.md --json > slop.json
python3 scripts/slopscan.py --catalogue          # every rule, with its rewrite
```

Options: `--min-confidence low|medium|high` (default `medium`), `--rules R003,R007`, `--ignore R013`, `--max-per-rule N`, `--json`, `--catalogue`, `--fail-on low|medium|high|never` (default `medium`).

Exit codes: `0` nothing at or above the fail threshold, `1` findings at or above it, `2` bad input.

It reads `.tex`, `.md`, `.txt` and `.rst`. It skips LaTeX comments, verbatim and listing blocks, markdown code fences, inline maths, `\cite{}`, `\ref{}` and inline code, so a hit is always prose.

`examples/bad-abstract.md` fails and `examples/clean-paragraph.md` passes; use them to check the rule set after a change.

## How it reports

One line per finding, grouped by file, in line order:

```
paper.md:14:1  R001 high   not-just-but        "not just faster but cheaper"  ->  state the single claim: "It is 3.1x faster at equal accuracy (Table 2)."
paper.md:22:38 R006 high   significance-tail   ", highlighting the importance of data quality"  ->  cut the clause; the sentence before it already says this
paper.md:31:1  R007 medium empty-summary       "Overall, these results demonstrate that ..."  ->  replace with the finding and its size, or delete
```

Then a count per rule and a gate: `PASS` (nothing at or above the fail threshold), `FIX` (findings present), `HOLD` (a `high`-confidence finding in the abstract, where a reviewer sees it first).

`--json` gives the same fields for a pipeline: `file`, `line`, `col`, `rule`, `category`, `confidence`, `span`, `sentence`, `rewrite`.

## What the author does next

1. Fix every `high` finding. These are unambiguous: the pattern is the problem.
2. Read each `medium` finding and decide. A hedge stack in a limitations paragraph may be honest caution; the same stack in a results paragraph is evasion.
3. Look at `low` findings only when the prose still feels off. The tricolon and the colon reveal are weak signals on their own.
4. Re-run until the gate is `PASS`, then read the abstract aloud. The scanner cannot hear a sentence that is grammatically clean and still says nothing.

## What it cannot catch

- **A sentence that is empty but grammatical.** No rule fires on "This is an important area of research." That needs a reader.
- **Register.** It does not know whether a phrase is slop in a blog post and correct in a paper. `novel` is a real term of art; the rule flags repetition, not the word.
- **Passive voice, nominalisation chains, and over-long sentences.** Too noisy at line level; a style pass handles them.
- **Meaning.** It never checks whether a claim is true, supported, or consistent with the tables. That is `number-audit` and `number-proof`.
- **Plagiarism and self-plagiarism.** Out of scope.

The rule set is a floor, not a definition of good writing. A manuscript can pass every rule and still be dull, vague, or wrong.

## Adding a rule

Rules live in `RULES` in `scripts/slopscan.py`: id, category, confidence, compiled regex, rewrite (a string, or a function of the match), and a one-line note. A new rule needs a regex that fires on the pattern and not on the correct form, a rewrite the author can apply without thinking, and a confidence level you would defend to an editor. Add it to `references/tells.md` too, with a before and after.
