# Pre-coding interview — question banks

The pre-coding interview is the single most important quality lever in codebook construction. The cost of one round of questions is much lower than the cost of a codebook built on silent assumptions about theory choice, unit of analysis, manifest vs latent depth, or coder configuration.

Run this phase **before** writing any candidate codes. In `interactive` and `milestone` levels, do not proceed past the interview without explicit user confirmation. In `autonomous` level, surface every assumption in the audit log so it can be challenged on review.

Ask grouped questions, not one-at-a-time, unless the user is brand-new to qualitative coding. Combine logically related questions into a single prompt with 2-4 sub-questions.

---

## Universal questions (ask in every mode)

These determine the run configuration and do not depend on whether the source is theory, data, or an existing draft.

1. **Codebook type — flat or scheme.** "Do coders pick which codes from a list apply to each segment (flat — like content categories), or do they assign a value on each of several distinct dimensions per unit (scheme — like a multi-axis rating)?" If user does not know, sketch both with a one-line example and ask again.

2. **Unit of analysis.** "What is one unit of coding? An entire interview? A speaking turn? A paragraph? A sentence? An identifiable event or claim within a narrative?" The unit must be set before code definitions are written (MacQueen et al. 1998, p. 35, item 4).

3. **Corpus shape and size.** "How many texts, roughly how long each, what genre (transcripts, letters, posts, narratives, …), what language?" This sets expectations on saturation, granularity, and the value of multi-coder design.

4. **Coder configuration.** "Will this codebook be applied by you alone, by a human team, by an LLM, or by a mix?" If team — how many. If LLM — which model and how many parallel runs. This determines how aggressively exclusion criteria and linguistic cues must be written.

5. **Downstream use.** "Where will the codings go — descriptive frequency report, qualitative argument, IRR-validated study for publication, applied/policy decision?" Higher stakes → more multi-agent reconciliation, tighter validation, stricter exclusion criteria (O'Connor & Joffe 2020).

6. **Interaction level.** "Do you want me to run autonomously and deliver v0.1 at the end, stop at three milestones (after this interview, after the candidate code list, after the draft), or confirm each code as we go?"

7. **Output location and coding language.** "Where should I write the codebook file? And what is the **coding language** — the language the codebook and the code labels/definitions are written in? Default English, for cross-language consistency; it is chosen once and is independent of the data language (see question U2)." Written to frontmatter `language`.

8. **Audit-trail destination.** Default `./audit/`. Confirm only if the user signals a different layout.

9. **Sensitive material.** "Are there ethical or privacy constraints I should know about (anonymization rules, sensitive populations, restricted topics)?" If yes, factor into exclusion criteria where relevant.

---

## Universal — epistemology and data language (ask in every mode)

These two also belong to the universal set; they are grouped here because they were added later and set framing/encoding policy for the whole pipeline. Use `AskUserQuestion` for both. Record both in the codebook frontmatter and verbatim in the audit log.

**U1. Epistemological frame.** "Do you work in a **(post)positivist** frame — codes as *measurement*, where inter-coder reliability is meaningful and often required — or a **constructivist/interpretive** frame — codes as *interpretation*, where reflexivity is central and inter-coder reliability may be conceptually inappropriate (Braun & Clarke 2013; Stenbacka 2001 — positions surveyed in O'Connor & Joffe 2020, p. 4)? Or a **mixed/pragmatic** stance that uses reliability instrumentally?"

- Record as frontmatter `epistemology: positivist | constructivist | pragmatic` (see `SHARED-CONTRACT.md` §9).
- This flag *tunes defaults and framing downstream* — it never hard-blocks. Under `constructivist`, `irr-report` opens with the reliability-may-be-inappropriate caveat, `codebook-validate` reframes "defects" as "points of interpretive tension," and memo-writing / reflexivity become required (Charmaz 2014, Ch. 6).
- If the researcher does not pick one, write `pragmatic` and note in the audit that it was **undeclared** (do not silently impose the positivist gate).

**U2. Data language(s).** "What language(s) is the **corpus** in? This is independent of the coding language (question 7) — the data may be in any language(s), or `mixed`, while the codebook stays in your chosen coding language."

- Record as frontmatter `data_language` (free text; may be `mixed`). See `SHARED-CONTRACT.md` §8.
- Consequence: linguistic-cue subsections list surface markers in the *data* language; code labels and definitions stay in the *coding* language. Anchor-quote verification downstream uses Unicode normalization so non-Latin / typographically-rich quotes are not mis-flagged as fabricated. Encoding is always UTF-8.

**U2a. Example-quote language.** "In the codebook's *positive* and *counter-examples*, should the quotes appear in the **original data language**, or **translated into the coding language**? Linguistic cues always stay in the data language either way." Use `AskUserQuestion`.

- Record as frontmatter `example_language: original | translated`. Default (and the batch/`autonomous` default) is `original` — verbatim corpus quotes avoid translation distortion. Mark each translated quote `[translated]`.
- Independent of `language` and `data_language`; it governs only the language of example quotes. See `SHARED-CONTRACT.md` §8 and §10.

---

## Mode-specific questions

### Deductive (from theory)

In addition to universal:

10. **Theory or framework.** "What theory, model, or framework should the codes derive from? Single source or several? Paste or upload the source text(s)."

11. **Construct selection.** "Which constructs from the theory should become codes — all named constructs, the central ones only, or a specified subset? If subset, which?"

12. **Validation vs extension stance.** "Is the goal to *validate* the theory (find where it fits the data), *extend* it (find where it needs new codes), or *challenge* it (find where it fails)?" Hsieh & Shannon (2005, p. 1283) — this framing changes how residual/disconfirming evidence is treated.

13. **Vagueness flag.** "Are there constructs in the source whose definition you already know are vague or contested?" The skill will flag and tighten these explicitly during drafting.

14. **Etic vs emic balance.** "Should code labels use the theory's vocabulary (etic), the participants' own vocabulary if available (emic), or both?" MacQueen et al. (1998, p. 33) cite an etic-only failure mode where coders made unsupported assumptions.

15. **Residual-code policy.** "What should happen with text that does not fit any of the predetermined codes — a single EMERGENT bucket, multiple emergent codes added as they appear, or strict drop?" Hsieh & Shannon (2005, p. 1281) explicitly require this policy.

16. **Competing theories.** "Are there competing or complementary theories that might generate alternative codes? If so, should they be included as cross-reference or kept out?"

### Inductive (from raw empirical material)

In addition to universal:

10. **Research question.** "What is the research question you are bringing to the data? It can be broad — but having it stated keeps the coding focused (Charmaz 2014: theory sensitizes, does not pre-fill)."

11. **Sample provided.** "Which texts do you want me to read for this initial draft — the full corpus, a random subset, a purposive subset (most varied / most typical / etc.), or a specific pilot batch?" If the corpus is large, recommend a heterogeneous 10–25% subset (Graneheim & Lundman 2004, p. 109 — variety = credibility).

12. **Meaning-unit granularity.** "At what granularity should I segment the texts — sentence, paragraph, semantic chunk, speaking turn, full narrative episode?" Avoid single words (too fragmented) and avoid full transcripts (too unwieldy) per Graneheim & Lundman (2004, p. 106).

13. **Manifest vs latent depth.** "Should the codes describe what the text *says* (manifest content — categories) or what the text *talks about / is really about* (latent content — themes)?" Graneheim & Lundman (2004, p. 107). Most projects do both; ask which is the primary output.

14. **Code style.** "Prefer process-oriented codes (gerunds: *losing a valued self*, *seeking confirmation*) or topical codes (nouns: *loss*, *confirmation*)?" Charmaz (2014, Ch. 5) — gerunds capture process and resist premature topical collapse.

15. **In vivo codes.** "Should I capture striking participant phrases as candidate code labels (in vivo), or keep all labels analyst-formulated?" (Charmaz Ch. 5)

16. **Preconceptions to bracket.** "What disciplinary lenses, prior findings, or hypotheses do you bring that you want me to actively *bracket* (i.e., not let drive code emergence)?" Charmaz (2014, Ch. 6): "Wrestling with Preconceptions."

17. **Saturation expectations.** "Do you want me to stop coding once theoretical categories appear saturated within the provided subset, or always read the full subset regardless?" Saturation framing per Charmaz (2014, Ch. 8) — not repetition, but no-new-properties.

### Normalize (from existing draft)

In addition to universal:

10. **Source draft.** "Paste or point me to the existing material. Is it complete or partial?"

11. **Provenance.** "Where did the draft come from — your own working notes, a team document, a paper's appendix, a tool's export? Are you the sole maintainer or one of several?"

12. **Anchor preference.** "Should I anchor on your existing draft (preserve all decisions, only reorganize) or take your draft as a *seed* and propose additions where canonical fields are absent?" Default: anchor (do not propose new codes during `normalize`).

13. **Existing version.** "Does the draft already have a version (e.g., v4.6)? If yes, set frontmatter `version` to that value (we are formalizing, not stepping forward)."

14. **Loss tolerance.** "Some content in informal drafts does not fit the canonical schema (methodological asides, history, idiosyncratic sections). Should I (a) preserve verbatim under Edge notes / YAML notes, (b) summarize, or (c) drop with a list of what was dropped?" Default: (a).

15. **Detected type.** Before reorganizing, propose back the inferred `type` (flat vs scheme): "Reading the draft, this looks like a `<type>` codebook because <reason>. Confirm or correct."

---

## How to format the interview in the conversation

Prefer one consolidated message with grouped questions over many micro-questions. Use the `AskUserQuestion` tool (when available) for closed-choice questions (type, mode, interaction level, validation stance, code style). Use free-text prompts only for open answers (theory source, research question, edge cases).

Confirm the answers back briefly before proceeding ("So: deductive mode, scheme type, milestone level, theory = Reese et al. 2011, unit = single narrative episode, in English, two human coders + LLM, audit in `./audit/`. Correct?"). Then move to drafting.

Save every Q-A pair verbatim to the audit log under `## Pre-coding interview`. This is the canonical record of "what was assumed when v0.1 was built."
