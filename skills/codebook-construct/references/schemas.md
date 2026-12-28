# Canonical body schemas

Two codebook types: `flat` and `scheme`. Each has a strict canonical body that downstream skills (`codebook-validate`, `codebook-apply`, `case-finder`, `irr-report`, `codebook-iterate`) rely on for stable parsing. Use `## ` (H2) for each top-level entry (code or variable). Use `**Subsection.**` bold-labels exactly as written below — case and punctuation matter for downstream parsing.

If a subsection cannot be filled from the source material, write `MISSING: <what is missing and what evidence would resolve it>` rather than fabricating content.

## Entry detection — structural, not by name

Downstream parsers identify entries (codes for `flat`, variables for `scheme`) **structurally**, not by exclusion list:

- A `## ` heading is a `flat` code iff its body contains a `**Brief definition.**` subsection.
- A `## ` heading is a `scheme` variable iff its body contains a `**Variable type.**` subsection.

Any other H2 heading (such as appended `## Cross-checks`, `## Secondary codes and reconciliation`, `## Closing notes`, `## Inclusion criteria — borderline cases`, `## Multi-unit texts` preserved from a source by `normalize` mode, or any custom methodological appendix) is skipped automatically. This means you can safely append top-level sections without breaking parsing.

The implication for `normalize` mode: preserve appended non-canonical content as new H2 sections (per `references/normalize.md`) — they will not be misread as variables.

## Frontmatter — `aliases:` for legacy CSV column names

When the codebook's canonical variable / code names diverge from the column names in existing data CSVs (common in long-running projects with established naming, or after a `rename` revision), declare an `aliases:` map in YAML frontmatter:

```yaml
aliases:
  <canonical_name_in_codebook>: <column_name_in_csv>
  causal_coherence: causal_coh
  thematic_coherence: theme_coh
  emotional_intensity: emo_intensity
```

Downstream skills (`codebook-apply`, `codebook-validate`, `irr-report`, `case-finder`) read this map and use the alias when looking up CSV columns. The canonical name stays in the codebook for human readers; the alias bridges to the data.

When to set aliases:
- Existing CSVs use abbreviated or differently-cased column names that you do not want to rewrite.
- A codebook is normalized from a source with different variable naming than the data infrastructure uses.
- A `rename` revision changes a canonical name but legacy CSVs should still parse.

When NOT to set aliases:
- New project, new CSVs — match column names to canonical names directly.
- One-off data: simpler to rename CSV columns than to maintain an alias map.

Aliases are optional. Absence of an `aliases:` block means "canonical name = CSV column name."

---

## Type: `flat`

For each code, one H2 section with the following subsections in this order. Adapted from MacQueen et al. (1998), Table 1, plus linguistic-cue field (MacQueen p. 33) and edge-notes for piloting.

```markdown
## <CODE_LABEL>

**Brief definition.** One sentence. The shortest possible answer to "what does this code mean?"

**Full definition.** One short paragraph. Defines the construct independently of any example. Should be more specific than the source theory's own wording (vagueness check, Hsieh & Shannon 2005, p. 1283).

**When applicable (inclusion criteria).** A bulleted list. Each bullet is a sufficient or partly-sufficient condition for applying the code. Phrase each as an observable property of the text, not as an inference about the speaker.

**When NOT applicable (exclusion criteria).** A bulleted list. Each bullet is a condition that disqualifies the code, especially edge cases that resemble inclusion criteria. Empty exclusion criteria is the single most common defect in real-world codebooks (MacQueen 1998, p. 35) — flag it if you cannot find any.

**Linguistic cues.** A bulleted list of surface markers — words, phrases, syntactic patterns, discourse moves — that signal the code in natural language. Even one cue is better than none. Helps coders recognize the code in the wild (MacQueen 1998, p. 33).

**Positive examples.** One or more **self-contained** examples: a short standalone vignette (one clause of context, real or invented, that justifies the code), the diagnostic quote (real if a corpus is available; paraphrased and explicitly marked otherwise), and a one-line justification naming which inclusion criterion fires. Tag each example `[prototype]` (the code is obvious — the central case) or `[boundary]` (a fine detail decides it); aim for at least one `[prototype]`. See `SHARED-CONTRACT.md` §10 for the convention and the self-coding test that assigns the tag.

**Counter-examples.** One or more **self-contained** examples that look like positive examples but should NOT be coded — context, quote, and a one-line justification of why not. Counter-examples are how exclusion criteria become operational; they are deliberately tricky and carry **no** prototype/boundary tag.

**Edge notes.** Known borderline configurations, contested boundaries with adjacent codes, things to revisit during piloting. Optional but strongly recommended.
```

Code labels are short, unique, and stable. Convention: `SCREAMING_SNAKE` or `kebab-case`. No spaces. No punctuation except `_` or `-`.

### Mini example — `flat`

```markdown
## EXTRINSIC_MOTIVATION

**Brief definition.** Applicant frames motivation in terms of external rewards or pressures (salary, prestige, parental expectation, visa, social status).

**Full definition.** The applicant attributes their choice of program primarily to external incentives — material outcomes, institutional recognition, the expectations of family or community, or instrumental career outcomes — rather than to interest in the subject matter, internal curiosity, or alignment with personal values. Both single mentions and elaborated themes count.

**When applicable (inclusion criteria).**
- Explicit reference to salary, income, employability, "good job prospects"
- Reference to family pressure, parental expectation, "what is expected of me"
- Prestige framing of the institution or degree
- Visa, immigration, or relocation as a primary driver

**When NOT applicable (exclusion criteria).**
- Career mentions framed as enabling intrinsic goals ("so that I can do research on X")
- Generic gratitude statements to family without claim of pressure
- Mentions of finances framed as constraint, not motivation

**Linguistic cues.**
- "well-paid", "stable career", "secure future"
- "my parents have always wanted", "expected of me"
- "the most prestigious", "rank", "reputation"

**Positive examples.**
- [prototype] Context: an applicant explains why they picked the program. "I chose it because it leads to the highest-paying jobs in the region." → salary is the sole stated driver; nothing intrinsic or family-related competes → clean EXTRINSIC_MOTIVATION.
- [boundary] Context: the applicant names a research goal alongside pay. "I want the salary, and eventually to fund my own lab." → an external reward is present but instrumental to an intrinsic goal; the exclusion criterion nearly fires → coded EXTRINSIC only because the pay clause leads and dominates.

**Counter-examples.**
- Context: an applicant closes with thanks to family. "I appreciate the support my parents have given me." → gratitude, not pressure → no code.
- Context: an applicant frames a career as a means to an intrinsic end. "I want a career in this field so I can solve X." → career mention instrumental to an intrinsic goal → INTRINSIC_MOTIVATION, not EXTRINSIC.

**Edge notes.**
- Boundary with PRESTIGE_SEEKING: prestige mentioned as means to extrinsic reward → EXTRINSIC; prestige as identity claim → PRESTIGE_SEEKING.
- Visa-driven applications often co-occur with thin intrinsic content — flag for `case-finder`.
```

---

## Type: `scheme`

The codebook is partitioned into **variables**. Each variable is one H2 section. After all variables, include a `## Cross-checks` section and (optional) `## Secondary codes and reconciliation` section.

```markdown
## <variable_id>

**Variable type.** binary | ordinal | categorical

**What we code.** One sentence — what aspect of the unit this variable captures. Phrase as an observable property of the narrative, not an inference about the speaker.

**Values.** The complete value set.
- For binary: `0` / `1` with the prose meaning of each.
- For ordinal: values in order with anchor descriptions for each level.
- For categorical: each value labelled (e.g., `P`, `R`, `S`, `C`, `AU`) with a one-line gloss.

**Decision rule.** A short decision tree, or a numbered list of operational tests applied in order. Be explicit about the default when criteria conflict (e.g., "when uncertain, default to 0" or "when two values fire equally, prefer the one earlier in the list").

**Linguistic cues per value.** A bulleted list per value — surface markers in natural language that signal that value. Even one cue per value is better than none.

**Positive examples.** One or more **self-contained** examples per value: a short context, the diagnostic quote, the assigned value, and the test that fires. Tag each `[prototype]` or `[boundary]`; aim for at least one `[prototype]` per value (see `SHARED-CONTRACT.md` §10). The same unit may legitimately be the prototype for several variables at once.

**Counter-examples.** Self-contained examples that look like they belong to one value but should be assigned another — context, quote, the misleading surface feature, and the operational test that overrides it. Untagged.

**Edge notes.** Known borderline configurations, common confusions between values, recurring sources of disagreement among coders.
```

After all variables:

```markdown
## Cross-checks

A numbered list of `if <pattern> then usually <other variable> = <value>` heuristics that coders can re-check when uncertain. These are *attention flags, not hard rules* (Reese et al. 2011 convention) — a failed cross-check means re-read the unit and make a reasoned decision, not auto-correct.

1. If `<variable_A> = <value>` then `<variable_B>` is usually `<value>`. Exceptions: <when allowed>.
2. ...
```

Optional:

```markdown
## Secondary codes and reconciliation

For some variables, a secondary code is allowed when the unit shows dual character that would be lost with a single code.

**Variables admitting a secondary code.** List.

**When to use a secondary code.**
- The secondary aspect is clearly represented in the text but does not dominate.
- The unit shows genuine dual character.

**When NOT to use a secondary code.**
- The secondary aspect is doubtful or weakly expressed.
- The purpose would be to avoid choosing between two interpretations.
- The coder is simply uncertain.

**Reconciliation procedure for IRR comparison.**
- *Strict match*: the secondary coder's primary code matches the reference coder's primary code.
- *Lenient match*: the secondary coder's primary code matches the reference coder's primary OR secondary code.

Both metrics are reported separately by `irr-report` for transparency.
```

### Mini example — `scheme` (single variable)

```markdown
## causal_coherence

**Variable type.** binary

**What we code.** Whether the narrator links the events of the episode into a causal sequence (one event leading to, motivating, or producing another), per the causal-coherence dimension of Habermas & De Silveira (2008) and Reese et al. (2011).

**Values.**
- `0` — narrator recounts events without causal linkage (mere temporal succession, or a standalone scene)
- `1` — narrator establishes at least one explicit causal link between events (because, so, led to, that's why)

**Decision rule.**
1. Does the narrator state that one event caused, enabled, or motivated another? → `1`
2. Does the narrator give a reason an event unfolded as it did, even briefly? → `1`
3. Does the narrator connect an earlier disposition or circumstance to a later outcome? → `1`
4. Does the narrator only list events in time order ("then… then…") without linkage? → `0`
5. Does the narrator describe a single isolated scene with no second event to connect? → `0`
6. Default when uncertain → `0`

**Linguistic cues per value.**
- `1`: "because…", "so I…", "that led to…", "which is why…", "this made me…"
- `0`: "and then…", "after that…", "the next day…" (pure succession, no linkage)

**Positive examples.**
- [prototype] `1` — Context: the narrator explains a decision. "I had been overworked for months, so when the deadline slipped I finally decided to leave." → an explicit disposition → outcome link, no ambiguity → clean `1`.
- [boundary] `1` — Context: the causal link rests on a single connective. "We missed the train, which is why the whole trip changed direction." → event → event, but the linkage hangs on a lone "which is why"; a coder could read it as mere sequence → `1`, with that connective the deciding detail.

**Counter-examples.**
- Context: events merely listed in time order. "We went to the lake. Then we had dinner. Then everyone left." → `0`, succession without causal linkage.
- Context: a single evaluated scene with no second event. "It was the best afternoon of that summer." → `0`, nothing to connect.

**Edge notes.**
- Bordering case under the categorical variable `narration_mode` (reporting vs. interpreting) often co-occurs with `causal_coherence = 0` — see Cross-check #4.
```

---

## Example quality — self-containment and prototype/boundary

The canonical definition lives in `SHARED-CONTRACT.md` §10; this is how to apply it while drafting entries.

- **Self-contained.** Every positive and counter-example is a short vignette — one clause of context (real or invented), the diagnostic quote, the one-line reason — readable without the corpus, because the applying agent never sees the corpus. A bare lifted quote is a defect.
- **Tag positives by self-coding.** Code each candidate against the entry's own criteria. Clean (one value, no hesitation, no near-firing exclusion) → `[prototype]`; a fine detail or competing reading decides it → `[boundary]`. "Frequent" or "vivid" is not the test. Counter-examples stay untagged. When unsure and the interaction level permits, ask the researcher.
- **Coverage.** At least one `[prototype]` per code/value (recommended, not gated).
- **Reuse.** In `scheme`, one unit may be the prototype for several variables — fine and often useful.
- **No clean prototype?** Take the best real case, name its competing pull honestly in `Edge notes`, and flag the border for piloting; a clearly-marked synthetic example is the last resort. Never pass a contested case off as clean.
- **Quote language** follows frontmatter `example_language` (§8): original data language by default, or translated to the coding language (mark `[translated]`); cues always stay in the data language.

## Heading conventions

- `## ` for each code (flat) or variable (scheme).
- `**<Subsection name>.**` (bold + period) for each subsection.
- Subsections appear in the order specified above. Downstream parsers rely on this.
- Bullet lists use `-` (not `*` or `+`).
- Code labels (flat) and variable ids (scheme) are referenced from cross-checks and audit logs — keep them stable across versions. If a relabel is necessary, record the rename in the YAML `notes` block and in the audit log.

## File location and naming

Default: `codebook.md` in the working directory. If the user has a project layout (e.g., `research/<study>/codebook/`), follow it. Version-numbered file names (`codebook_v0_1.md`) are encouraged for projects that keep multiple drafts side-by-side but are at the user's discretion — the canonical version lives in the YAML frontmatter.

## Encoding

UTF-8 always. Many qualitative datasets contain non-Latin text (Cyrillic, CJK, Arabic, or diacritic-rich Latin scripts); the codebook should be encoded so that example quotes copy-paste cleanly. See `SHARED-CONTRACT.md` (Multilingual contract) for the coding-language vs. data-language policy.
