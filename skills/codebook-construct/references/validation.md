# Desk-validation — structural checks before piloting

This is a **structural** validation pass — what can be checked from the codebook alone, without empirical data. Pilot coding and IRR validation are different jobs handled by `codebook-validate` and `irr-report`. Desk-validation runs at the end of every `codebook-construct` invocation, regardless of mode.

The point of desk-validation is to catch the defects that the literature consistently identifies as the most common — empty exclusion criteria, definition overlap, vague operationalization, missing examples — *before* the user spends time on a pilot.

Do **not** ship a codebook that fails desk-validation silently. Either fix the issue, or surface it explicitly in the handoff with a recommendation (rebuild in a different mode, do informal pre-pilot, etc.).

## Checklist

Run all checks. Report results as `PASS` / `WARN` / `FAIL` with one-line evidence per check. Save the report to the audit log under `## Desk-validation`.

### 1. Structural completeness — every code/variable has every canonical subsection

For `flat`: each code has all 8 subsections (brief def, full def, inclusion, exclusion, linguistic cues, positive examples, counter-examples, edge notes — last is optional).

For `scheme`: each variable has all 8 subsections (variable type, what we code, values, decision rule, linguistic cues per value, positive examples, counter-examples, edge notes — last is optional).

- **PASS** if every required subsection is present and either filled or marked `MISSING: <what>`.
- **WARN** if any required subsection is absent without `MISSING:` marker (silently absent).
- **FAIL** if any required subsection is absent in >25% of entries — this signals a process failure, not a content gap.

### 2. Exclusion criteria present

The single most common defect (MacQueen 1998, p. 35). Empty exclusion criteria is acceptable only if the slot is explicitly marked `MISSING: needs piloting to identify confusable neighbors`.

- **PASS** if every code/variable has either substantive exclusion criteria OR explicit `MISSING:` with rationale.
- **WARN** if >25% of entries have empty exclusion criteria.
- **FAIL** if any entry has empty exclusion criteria *and* no `MISSING:` marker.

### 3. Non-overlap (mutual-exclusivity test)

For `flat`: for each pair of codes, check that there is no plausible segment that could legitimately be assigned both. The test is operational, not theoretical — codes that *theoretically* describe different aspects but in practice always co-occur are correlated and confuse downstream analysis.

For `scheme`: not applicable across variables (variables are supposed to be independent dimensions). Within a variable, check that values are mutually exclusive on the operational decision rule.

Method: walk the pairs (or value pairs); for each, write the smallest plausible ambiguous fragment and check whether the inclusion/exclusion criteria of one code/value disambiguate against the other. If they don't, flag.

- **PASS** if all pairs are disambiguated by the criteria as written.
- **WARN** if 1–3 pairs are ambiguous (note them in handoff for piloting attention).
- **FAIL** if >3 pairs are ambiguous (codebook needs structural revision before piloting).

### 4. Vagueness check — definitions more specific than source

For `deductive` mode especially (Hsieh & Shannon 2005, p. 1283). For each code, compare the operational definition (full def + inclusion criteria) against the source theory's own wording. The codebook's definition should be *more specific*.

Method: ask whether a reader who has the codebook entry but not the theory could apply the code consistently. If the codebook entry restates the theory's prose without adding operational specificity, it inherits the theory's vagueness.

- **PASS** if every entry adds operational specificity beyond the source.
- **WARN** if 1–3 entries are no more specific than the source — flag for piloting attention and tighten in v0.2.
- **FAIL** if >3 entries inherit source vagueness directly — `deductive` bootstrap was incomplete, recommend a vagueness-focused revision pass before piloting.

For `inductive` mode, the analogue check is whether the definition adds anything to the participant phrases that anchor it (in vivo codes risk the same problem in reverse). For `normalize` mode, this check reports findings but does not fail (normalize does not improve definitions).

### 5. Linguistic recognizability

Every code (flat) or value (scheme) should carry at least one linguistic cue — a word, phrase, syntactic pattern, or discourse move that signals the code in natural language (MacQueen 1998, p. 33).

- **PASS** if every entry has at least one cue.
- **WARN** if any entry has no cues.
- **FAIL** if >25% of entries have no cues — coders will be guessing.

### 6. Size guardrails

- `flat` codebooks: total code count
  - 5–30 codes → **PASS**
  - 30–40 → **WARN**, suggest staged partitioning (MacQueen 1998, p. 35).
  - >40 → **FAIL**, refuse delivery; require staged partitioning.
  - <5 for a non-trivial source → **WARN**, likely too coarse.
- `scheme` codebooks: total variable count
  - 3–12 variables → **PASS**
  - 12–20 → **WARN**, consider hierarchical partition.
  - >20 → **FAIL**.
- Categories at the top level (when hierarchy exists): 10–15 → **PASS** (Morse & Field via Hsieh & Shannon 2005, p. 1279). Outside this range → **WARN** with one-line justification expected.

### 7. Hierarchy coherence (if hierarchy present)

For codebooks with parent/child structure:
- Every child is a genuine specialization of its parent (a coded child instance is necessarily an instance of the parent).
- No orphans (every non-top code has a stated parent).
- Hierarchy depth ≤3 levels above leaf — deeper hurts coder learnability.

### 8. Residual-code policy present

Hsieh & Shannon (2005, p. 1281) explicitly require this for any codebook applied to data. The policy says what coders do with text that fits no code. Must be either:
- A single `EMERGENT` / `OTHER` code with usage rules, OR
- An explicit rule to grow new codes during application (with criteria), OR
- An explicit strict-drop rule (uncommon, but allowed if the user is intentional).

- **PASS** if the policy is on the page (frontmatter `notes`, or a top-level section, or an explicit `EMERGENT` code).
- **WARN** if absent — coders will improvise.
- **FAIL** if absent in a codebook intended for any non-trivial corpus.

### 9. Learnability check

The codebook should be one a fresh competent coder can internalize "within a few hours" (MacQueen 1998, p. 35). Heuristic checks:
- Total length is manageable (rough cap: 8000 words for a 30-code flat codebook; 12000 words for a 10-variable scheme).
- Definitions are written in the active voice and at the reading level of the intended coder community.
- Examples are concrete and short.
- Cross-references between codes are explicit (no "see above" without a target).

- **PASS** if the heuristic checks are met.
- **WARN** if length is over the rough cap or readability is impaired.

**Example-quality recommendation (not a gate).** Beyond length, good examples are **self-contained** — a coder reading only the codebook (never the corpus) can see why each example applies — and positive examples are tagged `[prototype]` (the obvious central case) or `[boundary]` (a fine detail decides it), with at least one `[prototype]` per code/value. See `SHARED-CONTRACT.md` §10. This is surfaced in the handoff as a recommendation; **no PASS/WARN/FAIL verdict is assigned for it** — a codebook is never blocked for example tagging.

### 10. Audit-log completeness

Per Smirnov (2024, pp. 20–21):
- Model id and version recorded.
- Prompt path or excerpt recorded.
- Temperature / seed recorded if set.
- Raw output saved.
- Decisions logged.
- Pre-coding interview Q&A saved verbatim.

- **PASS** if all are present.
- **WARN** if any is absent (do not block delivery, but flag).

## Mode-specific addenda

### Deductive mode

- **Theory-coverage check.** Every named construct in the source theory's user-selected scope maps to at least one code (or has explicit exclusion rationale in the audit). PASS / WARN / FAIL.
- **Bias-mitigation check.** The codebook either includes a residual-code policy that allows disconfirming evidence to surface, or the audit explicitly documents that the user chose strict deductive constraint (with rationale). Flag confirmation-bias risk in handoff regardless.

### Inductive mode

- **Trustworthiness — credibility.** Heterogeneous sample documented in `notes`; meaning-unit size justified; representative quotes attached.
- **Trustworthiness — dependability.** Analytic decisions logged in audit.
- **Trustworthiness — transferability.** `applies_to` and `notes` describe culture, language, participant selection, data collection.
- **Saturation status.** Audit log records whether saturation was reached on the coded subset, and if not, what remains open.

### Normalize mode

- **Mapping-table completeness.** Audit contains a mapping table per code/variable showing filled-verbatim / reshaped / MISSING per slot.
- **Loss accountability.** Any dropped non-canonical content is logged with user consent.
- **MISSING markers do not fail validation in normalize mode** — they are the expected output (normalize surfaces gaps; it does not fill them).

## Decision: ready for piloting?

After running all checks:

- **All PASS, no FAIL.** Codebook is ready for `codebook-validate` piloting. State this explicitly in handoff.
- **Some WARN, no FAIL.** Codebook is ready for piloting; surface the WARNs in handoff as priorities for piloting attention.
- **Any FAIL.** Codebook is **not** ready. Either fix and re-validate, or ship with a banner in `notes` and an explicit recommendation to the user (rebuild in another mode, rerun the interview, etc.). Never deliver a FAIL silently.

## Red flags requiring rebuild before piloting

These should be FAILs that block delivery without explicit user override:

- Any code missing exclusion criteria *and* no `MISSING:` marker (per MacQueen 1998).
- Two or more codes whose full definitions are paraphrases of each other (overlap test catastrophic).
- >40 codes in a `flat` codebook without staged partitioning (MacQueen 1998 cap).
- No example anywhere in the codebook (deductive without piloting still requires at least paraphrased examples).
- `deductive` codebook drafted from a source the analyst did not read in full (audit log shows source was skimmed).
- `inductive` codebook drafted before reading any data (Hruschka 2004, p. 320 — premature codebook is the dominant failure mode in their study).

## Output format

Save the validation report to the audit log under `## Desk-validation`:

```markdown
## Desk-validation

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Structural completeness | PASS | 12/12 entries have all subsections; 3 with MISSING markers |
| 2 | Exclusion criteria present | WARN | 4/12 entries marked MISSING: needs piloting |
| 3 | Non-overlap | PASS | All pairs disambiguated |
| 4 | Vagueness check | WARN | 2/12 entries (CODE_A, CODE_B) inherit source phrasing |
| 5 | Linguistic recognizability | PASS | every entry has ≥1 cue |
| 6 | Size guardrails | PASS | 12 codes, 4 categories |
| 7 | Hierarchy coherence | PASS | 2 levels, all children specialize parents |
| 8 | Residual-code policy | PASS | EMERGENT code present with usage rule |
| 9 | Learnability | PASS | ~3200 words, active voice |
| 10 | Audit-log completeness | PASS | all required fields present |

**Decision.** Ready for piloting. Priorities for piloting attention: tighten CODE_A and CODE_B against source theory wording; resolve MISSING exclusion criteria in entries X, Y, Z, W.
```
