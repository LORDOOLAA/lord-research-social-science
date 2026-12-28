# Multi-agent option — parallel drafting and reconciliation

When justified, spawn multiple LLM subagents to construct the codebook in parallel (or to audit a draft from an independent perspective), then reconcile differences into a single v0.1. This mirrors the team-based human practice of independent drafting + reconciliation (MacQueen 1998, Hruschka 2004) and uses the multi-LLM-agent design of Smirnov (2024) explicitly.

Multi-agent is **not** the default. It adds tokens, time, and reconciliation overhead. Use it when the criteria below are met.

## When multi-agent is justified

From O'Connor & Joffe (2020) and Smirnov (2024):

- **Applied or policy-relevant work.** Codings will inform decisions outside the research team.
- **Cross-cultural or cross-linguistic corpus.** Different perspectives are substantively informative, not noise.
- **Multi-disciplinary audience.** Multiple stakeholder framings will be required to defend the codebook.
- **High-stakes publication.** Reviewer scrutiny will be high; pre-empt with documented reconciliation.
- **Large or heterogeneous corpus.** No single perspective can map the variation; sampling perspectives helps.
- **User signals strong analyst preconceptions** in the interview and wants them challenged.

When **not** justified (use single-agent draft, optional auditor pass):

- Exploratory or pilot work.
- Small homogeneous corpus.
- User explicitly works in an interpretive grounded-theory frame where reflexive single-coder analysis is the goal (Braun & Clarke 2013 / Stenbacka 2001 line, surveyed in O'Connor & Joffe 2020).
- Cost or latency constraints make the overhead disproportionate to the benefit.

Default behavior: single drafting agent + optional auditor subagent on v0.1. Escalate to N parallel drafting agents only on user request or when the above criteria are explicitly met.

## Three patterns

### Pattern A — independent parallel drafts → reconcile

The strongest design for high-stakes work. N agents (typically 2–3, occasionally up to 5) independently draft a codebook from the same source under varied conditions. Outputs are reconciled into a single v0.1.

**When.** Applied/policy work, cross-cultural corpora, contested constructs.

**Setup.**
- N agents, N ∈ {2, 3, 5}. Even N is fine; odd N enables majority-vote on individual decisions.
- Vary at least one of: temperature (0.0, 0.3, 0.7), prompt framing (analyst persona, disciplinary stance, etic vs emic preference), or seed.
- All agents receive the **same** source material and the **same** schema. Differences come from the lens, not from the input.
- Each agent runs to completion (full v0.1 draft) before reconciliation begins.

**Reconciliation.** Produce a structured discrepancy table:

| Item | Agent A | Agent B | Agent C | Disagreement type | Resolution |
|---|---|---|---|---|---|
| code list — `EXTRINSIC_MOTIVATION` | yes | yes | no (merged into `INSTRUMENTAL_GOALS`) | code-level split/merge | keep both, mark Edge note for piloting |
| `code X`, exclusion criteria — visa-as-driver | included | included | excluded | criterion-level | include; consistent with literature |
| `code Y`, top-level vs subcategory | top | top | subcategory under Z | hierarchy-level | top (matches Agent A & B, theory-supported) |

Disagreement types (track for downstream pattern detection):
- **Segmentation / scope** — different identification of the codable phenomenon.
- **Code naming / boundary** — same phenomenon, different label/split.
- **Definition** — different operational wording.
- **Inclusion criterion** — different sufficient conditions.
- **Exclusion criterion** — different boundary-marking.
- **Example** — different exemplar selection. (Reconcile by self-coding each candidate against the resolved entry and tagging it `[prototype]` / `[boundary]` per SHARED-CONTRACT §10; prefer a clean prototype, and surface to the user when no candidate self-codes cleanly.)
- **Hierarchy** — different parent/child relations.

**Resolution rules** (in priority order):
1. **Theory-anchored.** If one agent's choice is more faithful to the source theory (deductive) or the corpus (inductive), prefer it; document why.
2. **Majority for odd N.** If theory-anchoring is neutral, take the majority for odd N.
3. **Lead-agent decision for even N or tie.** Designate one agent as lead (MacQueen 1998 p. 35); lead resolves with documented rationale.
4. **Escalate to user** at `interactive` and `milestone` levels for any disagreement not resolvable by rules 1–3.

Mandatory: every disagreement, whatever the resolution, goes into the audit log. This is the documentation that lets a reviewer or future user understand why v0.1 has the shape it does.

### Pattern B — single draft + auditor pass

The default "soft" multi-agent design. Recommended for any non-exploratory work. One drafting agent produces v0.1; a second agent reviews from an independent perspective.

**When.** Most non-exploratory codebooks. Low overhead, high value.

**Setup.**
- Drafting agent runs normally.
- Auditor agent receives: the draft, the original source, the schema, and an audit prompt (see below).
- Auditor's job is *not* to redraft. It is to surface gaps, overlap, vagueness, and inconsistencies that the drafting agent missed.

**Auditor prompt (lean):**

```
You are auditing a draft qualitative codebook against the source material.
Do NOT rewrite the codebook. Produce a critique only.

Source: <theory or data>
Draft: <draft codebook content>
Schema: <schema block from schemas.md>

Identify, with evidence and a one-line rationale each:
1. Source constructs that have no code (deductive) OR data segments that fit no code (inductive).
2. Definitions that are no more specific than the source's wording.
3. Pairs of codes whose definitions plausibly overlap.
4. Empty or weak exclusion criteria.
5. Missing linguistic cues.
6. Examples that contradict their own code (real defect, common). Also: for each positive example, self-code it and report whether it is a clean `[prototype]` or a `[boundary]` (SHARED-CONTRACT §10), and flag any whose self-coding is uncertain or that is not self-contained.
7. Anything else that looks like a defect.

Format the output as a numbered list of issues, ordered by severity (high → low).
```

**Reconciliation.** Drafting agent (or the analyst) receives the auditor's report and addresses each issue:
- Fix in v0.1 if the fix is structural (add missing exclusion criterion, tighten vague definition).
- Defer to piloting if the fix requires data (mark `MISSING: <what>` or `Edge notes:`).
- Reject with rationale if the auditor was wrong.

All audit + reconciliation moves logged.

### Pattern C — persona-varied agents for diverse perspective coverage

A variant of Pattern A specifically for contexts where the *diversity* of perspectives matters substantively, not just the convergence.

**When.** Cross-cultural corpora; codebooks that will be applied across populations; phenomena where disciplinary stance matters.

**Setup.** Each agent receives a different persona prompt explicitly. Examples:
- "You are a clinical psychologist with 20 years of CBT practice."
- "You are an anthropologist who has worked on folk-religious narratives in Eastern Europe."
- "You are a quantitative psychologist focused on validated scales."
- "You are a humanities-trained narrative scholar with no statistical training."

The personas should be relevant to the codebook's domain, not random.

**Reconciliation.** As Pattern A, but pay particular attention to *systematic* disagreements (Agent A always wants finer codes than Agent B). Those signal a real disciplinary boundary that the codebook may need to surface as Edge notes or as an explicit framework declaration in YAML `notes`.

## Atomic prompts (Smirnov 2024 best practice)

Smirnov (2024, p. 21, best practice 5): *"Maintain simplicity in inputs and outputs. … if the researcher needs to assess the existence of the features A and B in the text, it is recommended to use two separate requests instead of just one."*

Apply to codebook construction: for tasks within a single agent run (e.g., "draft the inclusion criteria" then "draft the exclusion criteria" then "list linguistic cues"), prefer multiple atomic prompts over a single bundled prompt. This improves auditability and reduces the chance of subtle contamination across decisions.

For Pattern A multi-agent, each agent's *draft* is itself an atomic unit — they should not see each other's drafts during construction.

## Reconciliation table format (canonical)

Save under `## Multi-agent reconciliation` in the audit log:

```markdown
## Multi-agent reconciliation

**Pattern.** A | B | C
**Agents.** N=<count>, configurations: <list of personas / temperatures / seeds>
**Source.** <theory / data / draft>

### Discrepancy table

| Item | Agent A | Agent B | Agent C | Disagreement type | Resolution | Rationale |
|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... |

### Systematic patterns observed
- Agent A consistently produced finer-grained codes than Agent B. Likely reason: <...>. Action: <...>.
- ...

### Net effect on v0.1
- Codes added: <list>
- Codes merged: <list>
- Exclusion criteria tightened in: <list>
- Edge notes added: <list>

### Items escalated to user
- ...
```

## Hard rules for multi-agent runs

1. **One file, one writer.** Only one agent — the lead, or the reconciliation step — writes the final `codebook.md`. Concurrent writers corrupt the artifact.
2. **No cross-agent context during drafting.** Agents in Pattern A must not see each other's drafts; that defeats the independence that justifies the design.
3. **Reconcile in code-space, not prose.** The reconciliation output is a structured table with explicit decisions, not a narrative summary. Tables are auditable; prose is not.
4. **Log everything.** Every agent's full draft is saved (as a sibling file or inline in audit), not just the reconciled output. Without raw drafts, the reconciliation cannot be audited.
5. **Token budget guardrail.** Multi-agent runs can balloon. Set an explicit token / cost budget with the user in the interview before starting; refuse to start a 5-agent run on a 100k-word source without confirmation.

## When the agents disagree more than expected

If discrepancy density is high (>30% of codes contested), this is a signal that the source itself is ambiguous or that the pre-coding interview underspecified the analytic frame. Do **not** force reconciliation. Instead:

1. Pause; surface the pattern to the user.
2. Re-run the interview phase, tightening the underdetermined parameters (often: construct selection, etic/emic balance, manifest/latent depth).
3. Re-run the multi-agent draft with the tightened interview.

A multi-agent run that produces unanimous output on every decision is *also* a signal — either the agents weren't independent enough (raise temperature / vary personas) or the codebook is trivial.

## Key citations

Canonical records and verified locators: see `REFERENCES.md`.

- MacQueen et al. 1998 — lead/editor role; team review (p. 35).
- Hruschka et al. 2004 — multi-coder pipeline; lead-coder pattern.
- O'Connor & Joffe 2020 — when ICR/multi-coder is justified; minimum 2 coders; "false precision" (p. 5).
- Smirnov 2024 — multi-LLM-agent design; atomic prompts; audit-trail requirements.
