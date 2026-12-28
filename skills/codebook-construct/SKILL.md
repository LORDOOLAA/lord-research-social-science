---
name: codebook-construct
description: Drafts or normalizes a qualitative-research codebook for content analysis, in any of three modes. Use deductive mode to derive codes from a theoretical framework (directed content analysis, Hsieh & Shannon 2005), inductive mode to derive codes from raw empirical material such as interviews, narratives, or open-ended responses (conventional content analysis; Charmaz initial→focused coding; Graneheim & Lundman meaning units), or normalize mode to formalize a researcher's existing rough draft to canonical structure. Supports both flat codebooks (independent codes, MacQueen et al. 1998 schema) and scheme codebooks (multi-variable coding schemes with per-variable decision rules, like Reese et al. 2011 narrative coherence). Trigger this skill whenever the user asks to build, draft, create, construct, derive, operationalize, formalize, or normalize a codebook, coding scheme, coding manual, or coding protocol; whenever they want to turn a theory or framework into codes; whenever they have interview transcripts or open-ended responses and need to derive codes from them; whenever they have a working draft and want it formalized; or whenever they are setting up qualitative content analysis in psychology, education, sociology, nursing, health, or social research. Default workflow includes a structured pre-coding interview with the researcher — never silently assume the theory, unit of analysis, manifest vs latent depth, granularity, or coder-team configuration.
---

# codebook-construct

Produce a publishable-quality qualitative codebook as a single Markdown file with YAML frontmatter that downstream skills in this family (`codebook-validate`, `codebook-apply`, `case-finder`, `irr-report`, `codebook-iterate`) consume directly.

This is the entry point of the coding workflow. v0.1 is **not** a final artifact — it is a draft that will be revised once pilot coding and IRR data arrive. The goal here is a complete, internally consistent, theory- or data-grounded starting point that a human team or LLM coder can defensibly apply.

## Use this skill when the user wants to

- Turn a theoretical framework into codes (deductive)
- Derive codes from raw interview transcripts, narratives, or open-ended responses (inductive)
- Formalize an existing rough codebook into the canonical structure (normalize)
- Operationalize a construct for content analysis
- Build a multi-variable coding scheme for narrative or multi-axis coding

Do **not** use this skill to apply existing codes to data (use `codebook-apply`), to run pilot reliability checks (use `codebook-validate`), or to revise an already-piloted codebook based on IRR + case analysis (use `codebook-iterate`).

## Three modes

| Input the user has | Mode | Methodological frame | Load reference |
|---|---|---|---|
| Theory, model, framework, phenomenon description | `deductive` | Directed content analysis (Hsieh & Shannon 2005); Provisional Coding (Saldaña 2016) | `references/deductive.md` |
| Raw empirical material — interviews, transcripts, narratives, open-ended survey responses | `inductive` | Conventional content analysis (Hsieh & Shannon 2005); initial → focused coding (Charmaz 2014); meaning units → categories (Graneheim & Lundman 2004) | `references/inductive.md` |
| An informal codebook (someone's notes, half-structured markdown, Word doc with code definitions) | `normalize` | Codebook structuring (MacQueen et al. 1998) | `references/normalize.md` |

If the user provides theory **and** raw data, prefer `inductive` and use theory as orienting frame (Charmaz: theory sensitizes but does not pre-fill codes). If they provide a draft **and** theory, prefer `normalize` and use theory for cross-reference. If they provide a draft **and** raw data, ask which they want anchored: their draft (`normalize`) or the data (`inductive` with their draft as seed).

If the user is ambiguous, ask one disambiguating question — do not guess. The mode determines the entire process.

## Two codebook types

| Data / research question | Type | Rationale |
|---|---|---|
| Short structured texts; content categories, themes, motivations, attitudes (motivation letters, open-ended survey responses, interview themes) | `flat` | A list of independent codes; coders mark which codes apply per segment. Canonical MacQueen et al. (1998) structure. |
| Narratives where each unit is rated on several distinct axes with explicit decision rules per axis (life-story coherence, narrative identity, narrative complexity) | `scheme` | A multi-variable coding scheme — each variable (binary / ordinal / categorical) has its own value set, decision tree, and cross-checks. Modeled on Reese et al. (2011) and Habermas & De Silveira (2008). |

If unsure, ask once: *"Do coders pick which codes from a list apply to each segment (`flat`), or do they assign a value on each of several distinct dimensions per unit (`scheme`)?"* Trying to encode a multi-axis scheme as a flat list loses the per-axis decision logic and produces systematically correlated codes that confuse downstream IRR analysis.

Both types can be produced in any of the three modes. See `references/schemas.md` for the canonical body schema of each type.

## Three interaction levels

Ask the user up front which they prefer; default to `milestone` unless the user signals otherwise.

| Level | When to use | What it looks like |
|---|---|---|
| `autonomous` | User is experienced, the source material is rich and unambiguous, or this is a re-run after parameters have been agreed | Run the full pipeline, deliver v0.1 + audit + decision log at the end |
| `milestone` *(default)* | Most cases | Stop and confirm with the user at 3 checkpoints: (1) after the pre-coding interview, (2) after the candidate-code list before drafting full entries, (3) after the draft is complete, before writing the file |
| `interactive` | User is new to qualitative coding, the source is messy, or stakes are high | Confirm at every code/variable: candidate label → draft entry → user OK → next |

Whatever the level, **never** skip the pre-coding interview phase. The cost of one round of questions is much lower than the cost of a codebook built on silent assumptions.

## Common workflow shape

The three modes share this skeleton; details and questions per mode live in the relevant `references/<mode>.md`.

1. **Pre-coding interview.** Ask the questions for the chosen mode (see `references/interview-questions.md`). Do not proceed until the answers are on the table.
2. **Type decision.** Confirm `flat` vs `scheme` (see decision rule above).
3. **Source intake.** Read the source material in full (theory document, interview transcripts, or existing draft). Note what is and is not present.
4. **Candidate list.** Produce a flat list of candidate codes (flat) or candidate variables (scheme). At `milestone`/`interactive` levels, present this list to the user before drafting full entries.
5. **Draft entries.** For each candidate, fill the canonical schema (see `references/schemas.md`). Where a subsection cannot be filled from the source, write `MISSING: <what>` rather than fabricating content.
6. **Desk-validation.** Run the structural checklist in `references/validation.md`. Fix or flag every issue. Do **not** deliver a codebook that fails the checklist silently.
7. **Optional multi-agent reconciliation.** If criteria in `references/multi-agent.md` are met, spawn parallel drafting subagents and reconcile.
8. **Write the file.** One Markdown file, YAML frontmatter, default name `codebook.md` in the working directory unless the user has a project layout.
9. **Write the audit entry** (see *Audit trail* below).
10. **Hand off.** Tell the user explicitly what is `MISSING`, what was a judgment call, and what should be checked in piloting. Point them to `codebook-validate` as the next step.

## Output contract — YAML frontmatter (always present)

```yaml
---
name: <codebook short name, kebab-case>
title: <human title>
type: flat | scheme
schema_version: 1                 # structural-contract version (see references/SHARED-CONTRACT.md §7)
version: 0.1                      # content version; bumped only by codebook-iterate
previous_version: null            # filled by codebook-iterate on revision
applies_to: <one sentence describing the units of analysis and corpus type>
mode_constructed: deductive | inductive | normalize
sources:                          # 1-N citations the codebook is derived from
  - "<Author, Year, short title>"
language: en                      # coding language (codebook + labels); iso-639-1. Default: en
data_language: <free text>        # corpus language(s); may be "mixed". Independent of `language`
example_language: original        # example quotes: original | translated (see references/SHARED-CONTRACT.md §8). Default: original
epistemology: pragmatic           # positivist | constructivist | pragmatic (see references/SHARED-CONTRACT.md §9)
maintainer: <optional>
status: draft                     # draft | piloted | stable
notes: |
  Free-form notes for future coders. Surface assumptions, theoretical commitments,
  and known limitations of v0.1.
---
```

`schema_version` is the **structural-contract** version (the parser's expectations); this skill always writes `schema_version: 1`. It is distinct from `version`, the **content** version, which uses minor-bump semantics (`0.1`, `0.2`, `1.0`) — this skill always writes `version: 0.1` for a new codebook, and `codebook-iterate` is the only skill that bumps it. `language` is the coding language (default `en`); `data_language` is the corpus language and may differ or be `mixed` (see `references/SHARED-CONTRACT.md` §8). `epistemology` tunes downstream framing (see `references/SHARED-CONTRACT.md` §9); if the researcher does not declare one in the interview, write `pragmatic` and note it as undeclared. Never overwrite an earlier version's file in place — keep `previous_version` populated for the audit chain.

> Canonical cross-skill definitions (CSV schema, `flag_reason`, confidence, borderline, `unit_focus`, provenance, schema versioning, multilingual policy, epistemology): see `references/SHARED-CONTRACT.md`.

## Body schema

See `references/schemas.md` for the full canonical structure (with examples) of both `flat` and `scheme` codebook bodies, including the rule that every code or variable gets every subsection — and that gaps are marked `MISSING: <what>` rather than fabricated.

## Pre-coding interview

See `references/interview-questions.md` for the question banks per mode and the universal questions (interaction level, multi-agent option, output location, language, audit-trail destination).

The interview is non-negotiable in `milestone` and `interactive` levels. In `autonomous` mode, the user is presumed to have answered these questions in a prior turn or via a config file — surface what was assumed in the audit log.

## Desk-validation

See `references/validation.md` for the full structural checklist. Highlights of what is checked:

- Every code/variable has every canonical subsection (or explicit `MISSING:` markers)
- Hard size cap: warn at 30 codes, refuse at >40 without staged partitioning (MacQueen et al. 1998, p. 35)
- Top-level categories in the 10–15 range (Morse & Field via Hsieh & Shannon 2005, p. 1279)
- No two code definitions are paraphrases of each other (overlap test)
- Each operational definition is more specific than the source theory it derives from (vagueness check, Hsieh & Shannon 2005, p. 1283)
- Each code carries at least one linguistic cue (MacQueen et al. 1998, p. 33)
- Explicit residual-code policy (what coders do with text that fits no code)
- Coder can plausibly internalize the codebook in a few hours (learnability)

A codebook that fails these checks should not be shipped — either fix and re-validate, or ship with explicit flags and warn the user in the handoff.

## Multi-agent option

See `references/multi-agent.md` for when to spawn parallel subagents for independent drafting + reconciliation, and how to structure the reconciliation. Default: single drafting agent + optional auditor subagent on v0.1. Escalate to N parallel draft agents only when the user marks the work as applied/policy/cross-cultural or otherwise high-stakes (O'Connor & Joffe 2020 criteria).

## Audit trail

This skill writes one audit entry per run at `./audit/codebook-construct-<UTC timestamp>.md` (create the `audit/` directory if it does not exist; recommend that users add `audit/` to their project `.gitignore`).

The audit captures what cannot be recovered from the codebook file alone (Smirnov 2024, pp. 20–21):

```markdown
# codebook-construct run — <UTC timestamp>

**Mode.** deductive | inductive | normalize
**Codebook type.** flat | scheme
**Interaction level.** autonomous | milestone | interactive
**Source files.** list of input paths, or "inline (chat)"
**Output file.** path to the produced codebook.md
**LLM (per run, repeat block N times if multi-pass).**
  - model id and version
  - provider
  - temperature, top-p, seed (if set)
  - prompt path or inline excerpt
  - timestamp
  - raw output snippet (first 500 chars) — full raw output saved as sibling file

## Pre-coding interview
- Question / answer pairs, verbatim

## Decisions
- Why type=<flat|scheme>
- Why mode=<...> (if both data and theory present)
- Which candidate codes were merged, split, or dropped, and the rationale
- Which subsections were marked MISSING and what evidence would resolve them
- Any departures from the canonical schema and why

## Multi-agent reconciliation (if used)
- Number of drafting agents and their distinct personas / temperatures
- Discrepancy table (segment / code / agreement / resolution)
- Final merge decisions

## Open questions for piloting
- Bulleted list — handed to codebook-validate
```

The audit is the canonical handover to the next skill in the chain. Without it, revisions made weeks later are not reproducible.

## What NOT to do in this skill

- Do not invent example quotes when the source has none. Paraphrase and mark, or write `MISSING: needs corpus example`.
- Do not invent inclusion or exclusion criteria the source does not support. Mark as `MISSING: needs piloting`.
- Do not collapse a multi-axis scheme into a flat list to simplify output — the loss of per-axis decision logic is irreversible downstream.
- Do not skip the pre-coding interview in `milestone` or `interactive` levels. The cost is one round of questions; the benefit is not building on silent assumptions.
- Do not run pilot coding here — that is `codebook-validate`. Do not assign codes to data — that is `codebook-apply`. Do not bump the version — that is `codebook-iterate`.
- Do not deliver a codebook that fails desk-validation without flagging which checks failed and why.
- Do not delete content during `normalize`. Move user content that does not fit a canonical slot to `Edge notes` or YAML `notes`.

## References

Canonical records and verified locators: see `references/REFERENCES.md`. Consult the relevant `references/<mode>.md` for the procedural detail and quotations.

- **Hsieh & Shannon 2005** — frames all three modes (directed, conventional, summative).
- **MacQueen et al. 1998** — canonical six-component code structure; size cap; linguistic cues.
- **Charmaz 2014** — initial coding (Ch. 5), focused coding and "wrestling with preconceptions" (Ch. 6), memo-writing (Ch. 7), theoretical saturation (Ch. 8).
- **Graneheim & Lundman 2004** — meaning units, condensed meaning units, manifest vs latent, trustworthiness criteria.
- **Saldaña 2016** — coding-method vocabulary; "Provisional Coding" for deductive bootstrap.
- **Reese et al. 2011** — canonical `scheme` precedent.
- **Habermas & De Silveira 2008** — second `scheme` precedent.
- **Hruschka et al. 2004** — multi-coder loop; sets later by `codebook-iterate`.
- **O'Connor & Joffe 2020** — when multi-coder construction is justified (their pro-ICR guidance).
- **Smirnov 2024** — LLM-in-the-loop design, audit-trail requirements, multi-LLM-agent reliability.
