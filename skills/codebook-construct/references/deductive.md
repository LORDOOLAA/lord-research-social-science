# Deductive mode — codebook from theory

The researcher has a theoretical framework, model, or phenomenon description, and wants its constructs operationalized as codes. This is **directed content analysis** (Hsieh & Shannon 2005) and, in Saldaña's terminology, **Provisional Coding** (Saldaña 2016, p. 168). Codes are derived top-down from a named source; data is read with those codes in hand.

The strength of deductive design is theoretical grounding and comparability with prior work. The danger, named explicitly by Hsieh & Shannon (2005, p. 1283), is confirmation bias: *"researchers approach the data with an informed but, nonetheless, strong bias. Hence, researchers might be more likely to find evidence that is supportive rather than nonsupportive of a theory."* The skill mitigates this by requiring a residual-code policy and by flagging vague source definitions during drafting.

## Process

1. **Read the source theory in full.** Note central constructs, their named subdivisions, their relationships, and what the source says they are NOT. MacQueen et al. (1998, p. 31): the analyst must *"synthesize all that was known about each … construct, define what it was, what it was not, and, most importantly, learn how to recognize one in natural language."* You cannot draft a code from a construct you have only skimmed.

2. **Run the deductive pre-coding interview** (`interview-questions.md`, mode-specific questions 10–16). Block all subsequent steps until the theory, construct selection, validation/extension stance, vagueness flag, etic/emic balance, residual-code policy, and competing-theory stance are on the table.

3. **List candidate codes.** Extract every named construct from the source that maps to the user's chosen subset. Distinguish:
   - Constructs that map directly to a single code (flat) or to a single variable (scheme).
   - Constructs that need decomposition into subcodes or values (Hsieh & Shannon 2005, p. 1282: *"researchers might need to identify subcategories with subsequent analysis"*).
   - Constructs that the source itself only labels but does not operationalize — flag these for `MISSING:` and surface in the interview output to the user.

4. **Present the candidate list at milestone or interactive levels** before drafting full entries. Capture user adjustments (split / merge / drop / add). Saturating to user judgment now is much cheaper than fixing drift in v0.2.

5. **Draft each entry** in the canonical schema (`schemas.md`). For each code:
   - Operational definition derived from the source — *more specific* than the source's wording (Hsieh & Shannon 2005, p. 1283 vagueness test).
   - Inclusion criteria phrased as observable text properties.
   - Exclusion criteria — explicitly distinguish from neighboring codes. Empty exclusion is the modal defect (MacQueen 1998, p. 35).
   - Linguistic cues per code — surface markers in the language of the corpus.
   - Examples: real if the source provides them; paraphrased and marked otherwise; `MISSING: needs corpus example` if neither. Make each example self-contained (context + quote + reason). After selecting or paraphrasing, self-code it and tag positives `[prototype]` / `[boundary]` (`SHARED-CONTRACT.md` §10); counter-examples stay untagged. At `interactive`/`milestone` levels, ask the researcher to confirm any uncertain example; at `autonomous` level, log the tag in the audit.
   - Edge notes for known borderline configurations the source itself flags.

6. **Add a residual-code policy** explicitly in the YAML `notes` block or as a leading code entry called `EMERGENT`. Hsieh & Shannon (2005, p. 1281): *"Any text that could not be categorized with the initial coding scheme would be given a new code."* Without an explicit policy, coders silently force-fit or drop data.

7. **Hierarchy decision.** If candidate count > ~15 codes, sort into 10–15 top-level categories (Morse & Field via Hsieh & Shannon 2005, p. 1279). Hierarchy lets analysis happen at multiple scales (MacQueen 1998, p. 32). Do not invent hierarchy where the theory does not support it.

8. **Run desk-validation** (`validation.md`).

9. **Write the file and the audit log.** Hand off to `codebook-validate` for piloting.

## Questions to ask the researcher BEFORE writing any codes

These are in `interview-questions.md` under the Deductive section. Critical (will block drafting):
- Which theory / source?
- Which constructs are in scope?
- Validation, extension, or challenge framing?
- Residual-code policy?

Important (will be assumed if not asked):
- Etic / emic / both?
- Vague constructs the user already knows about?
- Competing theories to cross-reference?

## Granularity guardrails

- **30–40 codes maximum per coding pass.** MacQueen et al. (1998, p. 35): *"For the most part, coders can reasonably handle 30–40 codes at one time. If the codebook contains more than 40 codes, the coding process needs to be done in stages."* Above 40, partition into domains and produce a staged codebook (multiple coding passes over the corpus, one per domain).
- **10–15 categories at the top level** (Hsieh & Shannon 2005, p. 1279 citing Morse & Field 1995). For deductive bootstrap, this maps to a small number of theoretical "families" each containing several codes.
- **Below 5 codes** for a non-trivial theory is usually too coarse — push back unless the theory is explicitly minimal.
- **Hierarchy depth.** No source-backed cap. Two to three levels (category → subcategory → code) is the empirical norm; deeper hierarchies hurt coder learnability.

## What good looks like for a deductive v0.1

- Every source construct in the user's scope has a code (or is explicitly excluded with rationale).
- Every code traces to the source — via direct extraction, explicit extension, or marked "researcher-added" rationale.
- Every code passes the vagueness test: the operational definition is more specific than the source's prose.
- Every code has exclusion criteria distinguishing it from at least one neighbor.
- Every code has at least one linguistic cue.
- A residual-code policy is on the page (frontmatter `notes` or `EMERGENT` entry).
- Total code count is within 5–40; categories within 10–15.
- The audit log records why each subjective choice was made (which constructs decomposed, which dropped, which marked `MISSING`).

## LLM prompt template

A lean prompt the model assembles when applying this mode. Adapt freely; do not pad with rigid MUST-language.

```
You are operationalizing a theoretical framework as a qualitative codebook,
following directed content analysis (Hsieh & Shannon 2005).

Mode: deductive
Codebook type: <flat | scheme>
Validation stance: <validate | extend | challenge>
Etic/emic balance: <etic | emic | both>
Residual-code policy: <single EMERGENT | grow new codes | strict drop>

Schema for each <code | variable>: <paste the schema block from schemas.md>

Hard constraints:
- Do not invent inclusion criteria the source does not support. Mark MISSING.
- Each entry has every canonical subsection in order; gaps are MISSING, not silently absent.
- Operational definitions must be more specific than the source's wording.
- Each entry has at least one linguistic cue and one exclusion criterion — flag if you cannot produce them.

Think step by step:
1. List candidate <codes | variables> from the source.
2. For each, draft the canonical entry.
3. Review for overlap with neighbors; sharpen exclusion criteria.
4. Apply the residual-code policy.
5. Emit one Markdown file with YAML frontmatter.

---SOURCE---
<paste theory or framework>
---END---
```

## Common pitfalls (call them out in handoff)

- **Confirmation bias.** The user is now equipped to find the theory in the data; remind them in handoff to seek negative cases during pilot (`case-finder` is the matching tool).
- **Etic tunnel vision.** Codes built in the theory's vocabulary may miss participant-meaningful distinctions. Recommend a small inductive pilot (run `codebook-construct` again in `inductive` mode on a subset, compare candidate codes) for high-stakes work.
- **Vague-source inheritance.** If the source's own definitions are loose, the codebook inherits the looseness. Surface this explicitly in `notes` and tighten in v0.2 via piloting.
- **Residual code as escape valve.** If pilot coding sends >20% of segments to the EMERGENT bucket, the deductive frame is misfit for the corpus — recommend a partial rebuild in `inductive` mode rather than expanding the deductive codebook ad hoc.

## Key citations

Canonical records and verified locators: see `REFERENCES.md`.

- Hsieh & Shannon 2005 — directed-CA process; residual policy (p. 1281); vagueness risk (p. 1283).
- MacQueen et al. 1998 — six-component code structure; 30–40 code cap (p. 35); linguistic cues; codebook editor role.
- Saldaña 2016 — Provisional Coding as the named method for the deductive draft.
