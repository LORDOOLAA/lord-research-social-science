# Normalize mode — formalize an existing draft

The researcher has a working codebook in informal form (working notes, half-structured Markdown, a Word document, a paper's appendix, a tool's export). They want it formalized to the canonical schema without losing content, drift, or judgments already made.

`normalize` is **not** a revision step — it does not propose new codes, sharpen definitions, or fix substantive gaps. It is a *structural* pass: extract → map → preserve → mark missing. Substantive improvement is the job of `codebook-iterate` after piloting.

## When to use

- The user has a draft that downstream skills (`codebook-apply`, `codebook-validate`, `irr-report`) cannot parse because the structure is informal.
- The user wants to migrate a codebook from another team or another tool into this skill family's format.
- The user has a published codebook (e.g., from an appendix) and wants it usable for replication.
- The user wants to make existing material auditable before iterating on it.

## When NOT to use

- The user wants improvements, not just reformatting → use `deductive` or `inductive` mode (this skill) or `codebook-iterate` if there is IRR data.
- The user has theory or data plus a draft → choose the anchoring mode in the interview:
  - Anchor on draft → `normalize`, theory/data as cross-reference.
  - Anchor on data → `inductive`, draft as seed.
  - Anchor on theory → `deductive`, draft as informal reference.

## Process

1. **Run the normalize pre-coding interview** (`interview-questions.md`, mode-specific questions 10–15). Critical to settle: source, provenance, anchor preference (anchor strictly vs propose additions), existing version label, loss tolerance for content that does not fit canonical slots, detected codebook type.

2. **Read the user's source in full.** Identify:
   - The implicit codebook `type` (flat vs scheme). Propose back to the user and confirm before reorganizing.
   - The implicit unit of analysis.
   - The implicit version label, if any.
   - Whether the draft has multi-coder history, decisions, or revisions documented (move these to the audit log or YAML `notes`).

3. **Extract each code or variable into the canonical schema** (`schemas.md`). For each slot:
   - If the user's text fits the slot → copy it (verbatim where possible; minor wording adjustments only if necessary for the slot's syntactic shape, and noted in audit).
   - If the user's text contains content adjacent to a slot but in a different form → reshape, noting the change in the audit log.
   - If the slot is empty in the user's source → write `MISSING: <what is missing and what evidence would resolve it>`. Do not fabricate.

4. **Handle non-canonical content.** The user's material often has content that does not map to any canonical slot — methodological asides, revision history, idiosyncratic sections, philosophical commentary, training notes. Default policy is to **preserve verbatim** under one of:
   - `**Edge notes.**` of the relevant code/variable (if the content is local to one entry).
   - `notes:` block in YAML frontmatter (if the content is meta and applies across the codebook).
   - A new top-level section (e.g., `## Revision history`, `## Methodological notes`) appended after the canonical body, if substantial.

   Do not silently drop. Always log dropped or reshaped content in the audit.

5. **Apply structural fixes only.** Allowed:
   - Reorder subsections to the canonical order.
   - Split a paragraph that mixes inclusion and exclusion criteria into the two separate subsections.
   - Move an example from a definition paragraph to the `Positive examples` subsection. When you do, self-code it against the entry's criteria and tag it `[prototype]` / `[boundary]` (`SHARED-CONTRACT.md` §10) — a structural annotation only; do **not** rewrite the example, invent context, or substitute a "better" one. If an existing example self-codes as a *counter*-example (wrong slot), do not silently move it: flag it in the audit and mark `MISSING: existing example appears to contradict the inclusion criteria — confirm with researcher`. Surface the mismatch at `interactive`/`milestone` levels.
   - Rename code labels to the conventional `SCREAMING_SNAKE` or `kebab-case` if the user is OK with it (ask in `interactive` and `milestone` levels).

   Not allowed (these are `codebook-iterate`, not `normalize`):
   - Adding new codes.
   - Adding new variables to a scheme.
   - Sharpening or tightening definitions.
   - Inventing inclusion / exclusion criteria.
   - Adding examples that are not in the user's source.
   - Bumping the version.

6. **Set frontmatter conservatively.**
   - `mode_constructed: normalize`
   - `version` = the user's existing version label if any (e.g., `4.6`), else `0.1`.
   - `previous_version: null` (normalize is not stepping forward — it is formalizing).
   - `sources` = the user's source. If the source itself cites theory, add those as additional sources with a note that they are cited by the source rather than primary.
   - `status: draft` (normalize does not promote to `piloted` or `stable`).

7. **Run desk-validation** (`validation.md`). Normalize commonly produces a v0.1 with many `MISSING:` markers (especially exclusion criteria and counter-examples) — that is the expected output, not a failure. Validation reports the gaps; it does not fail the codebook for them in normalize mode.

8. **Write the file and the audit log.** The audit log under normalize is especially important because the canonical and source forms diverge — without the audit, a user weeks later cannot tell what is original and what was reshaped.

## Audit-log specifics for normalize

In addition to the standard audit (see SKILL.md), record:

- **Inferred type and confirmation.** Why `flat` vs `scheme` was inferred; what the user confirmed.
- **Detected version.** Whether a version label was present in the source.
- **Mapping table.** A small table per code/variable showing which canonical slots were filled from the source, which were reshaped, which were marked `MISSING`. Format:

  | code/variable | filled-verbatim | reshaped | MISSING |
  |---|---|---|---|
  | EXTRINSIC_MOTIVATION | brief def, full def, positive examples | inclusion criteria (split from prose paragraph) | exclusion criteria, linguistic cues |

- **Non-canonical content disposition.** What was preserved where (Edge notes / YAML notes / new appended sections) and what (if anything) was dropped with the user's consent.
- **Renames.** Old label → new label, with user confirmation.

## Output expectations to communicate to the user

In handoff, state explicitly:

- "This is a structural pass. Substantive improvement (sharpening definitions, adding exclusion criteria, adding examples) is for `codebook-iterate` after pilot coding, or for a fresh run in `deductive`/`inductive` mode."
- "N subsections are marked `MISSING` — this reflects gaps in the source, not failures of this step. They are the priorities for `codebook-validate` piloting."
- "Content moved or reshaped: <count> items. See the mapping table in the audit log."
- "Suggested next step: run `codebook-validate` on a pilot subset to surface where the source's gaps actually bite."

## LLM prompt template

```
You are normalizing an existing qualitative codebook to canonical structure.

Mode: normalize
Codebook type (inferred from source): <flat | scheme>
Anchor preference: strict (preserve user's decisions; do not propose new codes)
Loss tolerance for non-canonical content: preserve verbatim under Edge notes / YAML notes

Canonical schema: <paste schemas.md block for the inferred type>

Hard constraints:
- Do not add new codes or variables.
- Do not sharpen, tighten, or rewrite definitions; reshape only as needed for the canonical slot syntax.
- Do not invent examples, inclusion criteria, or exclusion criteria. Mark MISSING. (You may tag an existing positive example [prototype]/[boundary] by self-coding it — SHARED-CONTRACT §10 — but do not rewrite it or add context.)
- Do not drop user content silently. Preserve under Edge notes, YAML notes, or new appended sections; log the move.
- Preserve the user's version label if any; do not bump.

Process:
1. Read the source end to end.
2. Identify each implicit code or variable.
3. For each, map source content to canonical slots, marking MISSING where empty.
4. Park non-canonical content per the loss-tolerance policy.
5. Emit one Markdown file with YAML frontmatter; produce a mapping table for the audit log.

---SOURCE---
<paste existing draft>
---END---
```

## Common pitfalls

- **Silent enhancement.** It is tempting to fix a definition that is "obviously" weak. Don't. The user trusts `normalize` to preserve their decisions — surprise improvements break that trust. Surface the weakness in the handoff and offer to run `deductive`/`inductive` or `codebook-iterate` instead.
- **Silent loss.** Equally tempting to drop content that "doesn't belong" in a codebook. Don't. Move it to Edge notes or YAML notes and log the move.
- **Over-renaming.** Changing label conventions across the codebook breaks the user's mental model and any downstream documents that reference labels. Ask before renaming.
- **Phantom MISSING.** Mark `MISSING` only when the slot is genuinely empty in the source. If the user's source has the content under a different name or in a different place, find it and put it in the right slot — that is the work of `normalize`.

## Key citations

Canonical records and verified locators: see `REFERENCES.md`.

- MacQueen et al. 1998 — canonical six-component structure (target schema).
- The other primary citations (Hsieh & Shannon 2005, Charmaz 2014, Graneheim & Lundman 2004) are background, not procedural anchors for `normalize` itself.
