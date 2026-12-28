# Inductive mode — codebook from raw empirical material

The researcher has data (interview transcripts, narratives, open-ended responses) and no committed codebook. Codes emerge from the data. This is **conventional content analysis** (Hsieh & Shannon 2005), or in grounded-theory terms, **initial coding → focused coding** (Charmaz 2014). Categorization follows the **meaning unit → condensed meaning unit → code → sub-category → category → theme** pipeline of Graneheim & Lundman (2004).

The strength of inductive design is fidelity to the data and openness to phenomena the analyst did not anticipate. The danger is unbounded scope and silent imposition of the analyst's preconceptions disguised as emergence. The skill mitigates this by (a) requiring an explicit research question and bracketed preconceptions in the interview, (b) preferring process-oriented (gerund) labels by default, and (c) treating saturation as a *theoretical* check, not a "patterns repeat" check.

## Process

1. **Read the corpus, immersed.** Hsieh & Shannon (2005, p. 1279): *"Data analysis starts with reading all data repeatedly to achieve immersion and obtain a sense of the whole."* Read once for the whole, then again. Do not start coding on the first pass.

2. **Run the inductive pre-coding interview** (`interview-questions.md`, mode-specific questions 10–17). Critical to nail down before any coding: research question, sample selection, meaning-unit granularity, manifest/latent depth, code style (gerund vs topical), preconceptions to bracket.

3. **Segment into meaning units.** Graneheim & Lundman (2004, p. 106): *"words, sentences or paragraphs containing aspects related to each other through their content and context."* Do not use single words (too fragmented) or full transcripts (too unwieldy). Match the unit to the chosen granularity from the interview. For long texts or contested boundaries, run the dedicated **`segment`** skill upstream (it produces an auditable meaning-unit CSV and documents the granularity/credibility trade-off); the inline path here is the convenience option for short, clearly-bounded texts.

4. **Condense meaning units.** A condensed meaning unit is the meaning unit reduced to its essential statement while preserving the original quality (Graneheim & Lundman 2004, p. 106). This is the bridge between raw text and code label — it forces explicit interpretation before naming.

5. **Initial coding.** For each meaning unit, attach one or more open codes. Default style: gerunds (Charmaz 2014, Ch. 5) — *"losing a valued self"*, *"seeking explanation"*, *"refusing to commit"*. Gerunds capture process and resist premature topical collapse. Capture *in vivo* codes (participants' own striking phrases) where they exist. Expect 20–40 initial codes per single interview is normal early in the corpus (Charmaz 2014, Boxes 5.2, 5.5).

6. **Constant comparison.** As each new unit is coded, compare it against existing units and codes. Merge synonymous codes immediately; split codes that have grown to cover heterogeneous material. Comparison is iterative, not linear (Charmaz 2014, Ch. 5).

7. **Focused coding.** After initial coding, select the codes that recur most often or have the most analytic reach. Charmaz (2014, Ch. 6): *"In focused coding you use these codes to sift, sort, synthesize, and analyze large amounts of data."* Some initial codes will rise to focused status with broader scope than the segment that generated them. Typical reduction: 20–40 initial codes per interview → 6–10 focused codes across the corpus.

8. **Group into categories.** Focused codes are organized into sub-categories and then categories. Target 10–15 categories at the top level (Hsieh & Shannon 2005, p. 1279 citing Morse & Field 1995): *"Ideally, the numbers of clusters are between 10 and 15 to keep clusters broad enough to sort a large number of codes."* Categories should be *internally homogeneous and externally heterogeneous* (Graneheim & Lundman 2004, p. 107, citing Krippendorff 1980).

9. **Optional latent themes.** If the user requested latent-content analysis, derive themes that cut across categories. Themes capture "underlying threads of meaning" (Graneheim & Lundman 2004, p. 107). Typical count: 1–3 themes per study; fewer than categories by design.

10. **Write canonical entries.** For each code/category/variable, fill the schema (`schemas.md`). Use real participant quotes as positive examples — inductive design has the major advantage that examples are always available from the corpus. Make each example **self-contained** (a clause of context + the quote + the reason; the applying agent never sees the corpus). Include line references where useful.

10a. **Tag positive examples `[prototype]` / `[boundary]` by self-coding** (`SHARED-CONTRACT.md` §10). For each candidate, code it against the entry's own criteria: a clean coding (one value, no hesitation, no near-firing exclusion) → `[prototype]`; a fine detail or competing reading decides it → `[boundary]`. Aim for at least one `[prototype]` per code/value. If no clean case exists, take the best one, name its competing pull in `Edge notes`, and flag the border for piloting. At `interactive`/`milestone` levels, surface any example whose self-coding was uncertain and ask the researcher to confirm or substitute; at `autonomous` level, log the tag and the nearest competing reading in the audit.

11. **Run desk-validation** (`validation.md`), including the inductive-specific trustworthiness checks (Graneheim & Lundman 2004, pp. 109–110).

12. **Write the file and the audit log.** Note in `notes` which corpus subset was the source for v0.1 — this is critical for trustworthiness and reproducibility.

## Reflexivity and memo-writing under a constructivist frame

Read the codebook frontmatter `epistemology` (see `SHARED-CONTRACT.md` §9). Inductive coding is interpretive by construction, but the *required* weight on reflexivity scales with the declared frame.

- **`constructivist`** — reflexivity and memo-writing are **required steps, not optional add-ons.** Charmaz (2014) treats analytic memo-writing as the core engine of grounded theory ("write memos early and often", Ch. 7) and "Wrestling with Preconceptions" (Ch. 6) as constitutive of credible coding — preconceptions are not bracketed once in the interview and forgotten; the analyst keeps interrogating how their disciplinary lens shapes what counts as a code. Under this frame the skill must:
  - Open with the bracketed-preconceptions list from the interview and a short reflexive note on the analyst's positionality relative to the data.
  - Treat each non-trivial merge / split / category boundary as a **decision memo** and each surprising or resistant unit as a prompt for a **reflexive memo** — write these with `memo-write` (memos live under `memos/`, *not* the audit log).
  - Raise codes to categories *through memos* (Charmaz Ch. 7), not by mechanical frequency counting alone.
- **`positivist` / `pragmatic` / unset** — reflexivity remains good practice (the preconception-bracketing in the interview and the trustworthiness checks below still apply), but memo-writing is recommended rather than mandatory. Note an unset frame in the audit.

Hand off to `memo-write` for the actual memos; this skill scaffolds and points, it does not author the researcher's interpretation for them.

## Working artifact: the three-column table

Maintain (in your reasoning, even if not in the final file) a three-column working table per coded segment:

| meaning_unit | condensed_meaning_unit | code(s) |

This is the canonical inductive artefact (Graneheim & Lundman 2004, Figs. 1–3). It is what makes the analytic moves auditable and what enables the constant-comparison pass. Save a sample of this table to the audit log as `## Coding worktable (sample)`.

## Granularity guardrails

- **Initial codes per single interview.** 20–40 is normal early in the corpus; falling sharply as the corpus is consumed and saturation approaches.
- **Focused codes.** Typically 6–15 across the corpus. Fewer than 5 is suspicious; more than 20 means the focused-coding pass has not actually condensed.
- **Categories at top level.** 10–15 (Morse & Field rule). Below 5 is suspicious for a non-trivial corpus.
- **Themes (latent).** 1–3 per study; sometimes 0 if manifest-only analysis was requested.
- **Hierarchy depth.** Codes → sub-categories → categories → (optional) themes. Two layers above codes is the empirical norm; deeper hurts learnability.

## Saturation — when to stop reading

Saturation in the Charmaz/Glaser sense is *theoretical*, not "I keep seeing the same patterns." Charmaz (2014, Ch. 8, quoting Glaser 2001, p. 191): *"Saturation is not seeing the same pattern over and over again. It is the conceptualization of comparisons of these incidents which yield different properties of the pattern, until no new properties of the pattern emerge."*

Practical stop test — ask these six questions of your current categories (Charmaz 2014, Ch. 8):

1. Which comparisons have I made between data within and between categories?
2. What new conceptual relationships, if any, might I still see?
3. Are categories defined, their properties specified, and variation within them mapped?
4. Has new sampling stopped changing the properties of existing categories?
5. Has new sampling stopped surfacing candidate new categories?
6. Could I write a clear definition and example for each category that another analyst would recognize?

Stop when all six can be answered affirmatively for the subset coded so far. If the user constrained the subset (e.g., "code only these 10 transcripts"), document remaining uncertainty as `notes` on the codebook and as open questions for the audit log — saturation may legitimately not be reached within the budget, and that should be visible.

A skilled reader on a heterogeneous sample may saturate in 10 interviews; a novice on a homogeneous sample may not saturate in 50 (Mason via Charmaz Ch. 8). Adequacy of sampling matters more than size.

## Trustworthiness checks specific to inductive mode

Per Graneheim & Lundman (2004, pp. 109–110), beyond the general structural checks:

- **Credibility — meaning-unit size justified.** Was the chosen unit broad enough to preserve context and narrow enough to avoid multiple meanings per unit?
- **Credibility — heterogeneous sample documented.** Note in `notes` how the subset was selected and the variety it contains.
- **Credibility — co-analyst review.** If multi-agent reconciliation was used (`multi-agent.md`), document agreement on sorting and category boundaries.
- **Credibility — representative quotes attached.** Each category should ship with at least one in-context quote.
- **Dependability — analytic decisions logged.** The audit trail captures merges, splits, renames as they happened.
- **Transferability — rich context.** `applies_to` in the frontmatter and `notes` should describe culture, language, participant selection, data collection, and analytic process — so that another researcher can judge applicability to their own setting.
- **Optional member-check** (Graneheim & Lundman 2004, p. 110): *"Participants' recognition of the findings can also be an aspect of credibility. It is not, however, a question of verification but rather a question of confirmability."*

## LLM prompt template

```
You are inducing a qualitative codebook from raw empirical material,
following conventional content analysis (Hsieh & Shannon 2005) and
the Graneheim & Lundman meaning-unit pipeline.

Codebook type: <flat | scheme>
Meaning-unit granularity: <sentence | paragraph | episode | turn>
Manifest vs latent: <manifest | latent | both, manifest primary>
Code style: <gerund | topical | mixed; gerund preferred>
Preconceptions to bracket: <user-supplied list>

Schema for each <code | variable>: <paste schema block from schemas.md>

Process:
1. Read the corpus end to end once before any coding.
2. Segment into meaning units at the chosen granularity.
3. For each meaning unit, write a condensed meaning unit and 1+ initial code(s).
4. Constant-compare new units against accumulated codes; merge synonyms.
5. After initial coding, select focused codes (highest frequency / analytic reach).
6. Group into 10-15 categories. Optional latent themes (1-3).
7. For each code/variable, fill the canonical schema. Use real, self-contained participant quotes; tag positive examples [prototype]/[boundary] by self-coding (SHARED-CONTRACT §10); aim for >=1 prototype per code/value.

Hard constraints:
- Do not invent quotes. Cite from the corpus.
- Do not name a code with a label the source vocabulary cannot support. Prefer in vivo or gerund.
- Do not skip the condensed meaning unit step — it is the bridge from text to code.

Output: one Markdown file with YAML frontmatter; append the 3-column working table (sample) to the audit log.

---CORPUS---
<paste data>
---END---
```

## Common pitfalls (call them out in handoff)

- **"Patterns repeat" pseudo-saturation.** If the user signals stopping because "the same things keep coming up", challenge: have category *properties* stopped changing, or just topical content?
- **Topical drift.** Codes labeled as nouns ("loss", "family") slide into descriptive topic lists that look like a codebook but cannot support analysis. Gerunds resist this.
- **Single-coder echo chamber.** Inductive coding is especially vulnerable to the coder's own framing seeping in. Strongly recommend multi-agent reconciliation (`multi-agent.md`) for any non-pilot work.
- **Overcoding small corpora.** A 5-interview pilot does not produce 80 codes; if it does, the granularity is too fine. Re-run focused coding to consolidate.
- **Theoretical sampling deferred.** If saturation seems near but the corpus subset was opportunistic, recommend purposive expansion (different participants / contexts) rather than declaring saturation.

## Key citations

Canonical records and verified locators: see `REFERENCES.md`.

- Hsieh & Shannon 2005 — conventional-CA process; 10–15 clusters (via Morse & Field 1995).
- Graneheim & Lundman 2004 — meaning units (p. 106), condensation, manifest/latent, trustworthiness criteria.
- Charmaz 2014 — initial coding (Ch. 5), focused coding and wrestling with preconceptions (Ch. 6), memo-writing (Ch. 7), saturation (Ch. 8).
