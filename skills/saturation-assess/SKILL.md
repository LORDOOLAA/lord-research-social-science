---
name: saturation-assess
description: Assesses whether a declared stopping rule was actually met, against real coded data. Use this skill after codebook-apply has produced codings and a stopping rule has been declared — typically the typed rule preregistered through osf-prereg — to compute per-unit code accumulation, the new-information percentage, and the unit at which the criterion was first satisfied, for the two rule types that are computable (guest_base_run_threshold and francis_initial_plus_stopping); and to structure the researcher's own judgement against their declared criteria for the rules that are not computable (information_power, conceptual_depth, theoretical_saturation, situated_interpretive_judgement, resource_constraint). Trigger on phrases like "did we reach saturation", "check the stopping rule", "have I collected enough interviews", "compute thematic saturation", "when did new codes stop appearing", "was the 10+3 criterion met", "plot the saturation curve", "code accumulation", "justify my sample size", "did we meet the registered stopping criterion", "how do I evidence that I stopped at the right point", or any request to evidence, audit, or write up a decision to halt data collection. Reports what was declared, what was computed, and where the two diverge; never converts a non-computable rule into a number, never back-fills a rule that was not declared, and says plainly when a numeric assessment is inappropriate under a reflexive frame.
---

# saturation-assess

Assess a **declared** stopping rule against **real** coded data, and write down honestly what that assessment does and does not establish. For the two rule types that can be computed from a codings CSV, the skill computes the accumulation curve and the criterion state at every unit. For the rest, it structures the researcher's own judgement against the criteria they declared — rather than manufacturing a number that would look like evidence and be none.

This skill is the results-stage counterpart of the stopping rule that `osf-prereg` records at the design stage. Its output is the thing a reviewer asks for when a paper says "data collection continued until saturation": the rule as declared, the data as coded, and the point at which the two meet or fail to.

> Canonical cross-skill definitions (codings-CSV schema, `flag_reason`, confidence, `unit_focus`, provenance, schema versioning, epistemology): see `references/SHARED-CONTRACT.md`. The typed `stopping_rule` object, its closed `rule_type` vocabulary, and the stage model: see `references/STUDY-RECORD-CONTRACT.md` §8.4. Full bibliographic records: `references/REFERENCES.md`.

## Use this skill when

- A stopping rule was preregistered and you now have codings, and you want to know whether the rule was met and at which unit.
- You are writing the Method section and need the halt rationale evidenced rather than asserted — JARS–Qual's element is "describe the rationale for decision to halt data collection", with saturation offered only as one parenthetical example (Levitt et al. 2018).
- You are mid-collection and want a decision aid: on the units coded so far, has the criterion fired yet.
- Your declared rule is not computable, and you want the judgement structured, recorded, and attached to evidence instead of left as a sentence in a draft.
- The achieved stopping point differs from the registered one and you need that difference documented before it becomes an undisclosed deviation.

Do **not** use this skill to *declare* or preregister a stopping rule — that is `osf-prereg`, which types it (`references/STUDY-RECORD-CONTRACT.md` §8.4). Do not use it to file the divergence between registered and achieved as a disclosed deviation — that is `osf-prereg-amend`. Do not use it to find which units carried the late-arriving codes (`case-finder`), to write the interpretive argument that the categories are developed (`memo-write`), to diagnose a codebook whose codes are too coarse or never applied (`codebook-validate`, then `codebook-iterate`), or to compute reliability (`irr-report`).

## Three interaction levels

Ask up front; default to `milestone` unless the user signals otherwise.

| Level | When to use | What it looks like |
|---|---|---|
| `autonomous` | The rule, its parameters, the ordering column, and the unit of accumulation are already settled — typically a re-run after a fresh coding pass | Compute, write the report, deliver |
| `milestone` *(default)* | Most cases | Stop at 3 checkpoints: (1) after the interview, before computing; (2) after the accumulation table, before writing a verdict; (3) before any handoff that touches another artifact |
| `interactive` | The rule is non-computable, the declared parameters and the data disagree, or the frame is reflexive | Walk criterion by criterion, or unit by unit around the criterion point, confirming each reading |

Whatever the level, **never** skip the interview. Computing a saturation curve on a CSV whose row order is not collection order takes seconds and is worthless; one round of questions prevents it.

## The interview

Ask these before running anything. Where an answer does not exist, write `MISSING: <what, and what evidence would resolve it>` into the report — never guess.

1. **Which rule was declared, and where is it written down?** A study-record path and field (`participants_or_sources.stopping_rule`), a preregistration URL, a protocol, or "not declared".
2. **What are its parameters, verbatim as declared?** Not as remembered, and not as they would need to be for the criterion to fire.
3. **Which column is collection order, and is the CSV in it?** See *Three limits*, below.
4. **What is the unit of accumulation** — interview, participant, focus group, document, meaning unit? A CSV that went through `segment` has many rows per interview; accumulating over segments answers a different question than accumulating over interviews. The answer names the `--group-by` column.
5. **Was the sample stratified, and on what factors?** Required for `francis_initial_plus_stopping`; informative for every other rule.
6. **Is collection complete, or is this a mid-collection check?** Mid-collection, the output is a decision aid. Post-hoc, it is a report someone will cite.
7. **Epistemology and approach to inquiry** — read from the codebook and the study record if present, confirm with the researcher (`references/SHARED-CONTRACT.md` §9).

**If no rule was declared, say so and stop there before computing.** The skill will still produce the accumulation curve, but labelled **descriptive only** — and it will not select a rule that the curve happens to satisfy. Choosing the criterion after seeing the data is the specific thing preregistration exists to prevent; doing it here, silently, would be worse than not preregistering at all.

## Which rules are computable

The `rule_type` vocabulary is closed and lives in `references/STUDY-RECORD-CONTRACT.md` §8.4. What this skill does with each:

| `rule_type` | This skill | Source |
|---|---|---|
| `guest_base_run_threshold` | **Computes.** New codes per unit, cumulative uniques, % new over the run ÷ uniques in the base set, first unit where the threshold holds | Guest et al. 2020 |
| `francis_initial_plus_stopping` | **Computes.** Initial analysis sample, then the first run of N consecutive units with no new codes; tested after each unit | Francis et al. 2010 |
| `hennink_range` | **Checks a count** against the declared range, and reports the accumulation curve as context — not as the criterion | Hennink & Kaiser 2022; Hennink et al. 2017 |
| `inclusion_criteria_satisfied`, `enriching_answer`, `other` | **Records what was declared** and asks for the evidence; the codings are context | OSF Qualitative form |
| `information_power` | **Structures the judgement** across Malterud's five dimensions | Malterud et al. 2016 |
| `conceptual_depth` | **Structures the judgement** across Nelson's five criteria | Nelson 2017 |
| `theoretical_saturation` | **Structures the judgement per category**, not per unit — and raises Charmaz's fast-saturation warning | Charmaz 2014, Ch. 8 |
| `situated_interpretive_judgement` | **Records the account** — what was decided, when, on what grounds. No number is asked for | Braun & Clarke 2021 |
| `resource_constraint` | **Records the constraint** and what it left unexplored. A first-class, complete answer | OSF Qualitative form |

`references/rules.md` has the formulas, the parameter defaults, the edge conditions, the per-criterion prompt structures, and what "a new code" means for `flat` versus `scheme` codebooks.

## Input contract

- **Codings CSV** (required) — canonical schema, output of `codebook-apply` (`references/SHARED-CONTRACT.md` §1).
- **Codebook** (optional but recommended) — lets the tool distinguish evaluated-and-absent (`0`) from not-evaluated (empty), name codes never applied anywhere, resolve `aliases:`, and fail loudly on an unsupported `schema_version` (§7).
- **The declared rule** — from a study record, a preregistration, or the interview.
- **A grouping column** — whichever column identifies the unit of collection, whenever the CSV has more than one row per unit (`--group-by`).
- **An ordering column** — whichever column carries collection order, if it is not the CSV's row order (`--order-by`).

## How to run

The script ships under this skill's `scripts/` directory and runs via `uv`, which provisions an isolated environment per run — no global installs. Invoke the `compute-saturation` console entry point so the command resolves regardless of the current working directory (a bare `.py` filename does **not** resolve — `uv run` treats it as a path):

```
uv run --project <this-skill>/scripts compute-saturation \
  --codings <codings.csv> \
  [--codebook <codebook.md>] \
  --rule <rule_type> \
  [--group-by <column>] \
  [--order-by <column>] \
  [--base-size N --run-length N --threshold F] \
  [--initial-sample N --stopping-n N] \
  [--output-dir ./audit]
```

`<this-skill>/scripts` is the `scripts/` directory beside this `SKILL.md`. `--group-by` names the column identifying the unit of **collection** — it is how question 4 of the interview reaches the tool. Without it every CSV row is one unit, so a segmented corpus saturates far too early. `--base-size`, `--run-length` and `--threshold` are `guest_base_run_threshold`'s parameters; `--initial-sample` and `--stopping-n` are `francis_initial_plus_stopping`'s. Passing a non-computable `--rule` returns `computed: false` with an explanation rather than a manufactured number.

The script prints JSON to stdout: the `order` assumption and its caveat, the per-unit `accumulation` table (new codes named, count, running total), `never_applied` codes, the rule's own `result` (base-set size, every run with its percentage and whether it meets the threshold, and the unit at which the criterion first held), and `warnings`. The skill turns that JSON into prose and supplies the diagnostics the tool cannot — ties in the ordering column, the empty-versus-`0` reading, run truncation at the end of the corpus, strata coverage. The arithmetic belongs to tested code; the interpretation does not.

Exit codes: `0` computed, `1` not computable from these data (too few units, an empty base set) — a statement about the corpus, not a failure — and `2` an error (missing file, unknown column, unsupported `schema_version`). Full flag reference: `scripts/README.md`.

## Three limits, stated before the number

**Order matters, and the tool assumes CSV row order is collection order** unless `--order-by` names a column. An accumulation curve is entirely order-dependent: shuffle the same corpus and the "saturation point" moves. A CSV sorted by `unit_id`, grouped by coder, or round-tripped through a spreadsheet produces a curve that is arithmetically correct and substantively meaningless. Guest et al. (2020) run over interviews in the order they were conducted. Confirm the ordering before believing the result; an unstated ordering is a warning in the report, not a footnote.

**A code is not a category.** What the tool counts is code columns firing for the first time. Charmaz (2014, Ch. 8) locates saturation in *categories* having conceptual depth and robust properties, not in data ceasing to surprise: defining it as "nothing new happening" yields a false conclusion, and the acid test is whether the categories are rich. A code that has fired once has been *applied*, not *developed*. "No new codes" is a claim about the coding frame; it is a lower bound on the question the researcher actually cares about, and the report says so.

**Under a reflexive frame the exercise is inappropriate, and the skill says so rather than obliging quietly.** When `epistemology: constructivist`, or the declared approach is reflexive thematic analysis, open with it: saturation concepts are "not consistent with the values and assumptions of reflexive TA", meaning is "generated through interpretation of, not excavated from, data", and stopping judgements cannot be determined *(wholly)* in advance (Braun & Clarke 2021). Offer to structure the judgement instead, per `references/rules.md`. Compute only if the user asks, and frame the output as computed on request rather than as a warrant. Note the parenthetical *(wholly)*: the objection is to determinacy, not to planning — which is why this is a caveat and never a block, and why the same authors endorse information power.

Underneath all three: a met criterion evidences that **the declared rule was satisfied on this corpus in this order**. It does not evidence that nothing further would have been found. Saturation's logic is "a statement about the unobserved… an uncertain predictive claim" (Saunders et al. 2018), and a bare "no new information" offers no didactic guidance and is, strictly, a logical fallacy (Low 2019). The report carries that paragraph every time, under `epistemology: positivist` as much as under any other.

## Output

A single Markdown file at `./audit/saturation-assess-<UTC timestamp>.md` — report and audit log in one document — plus a sidecar `saturation-assess-<UTC timestamp>-accumulation.csv` carrying the per-unit table for plotting. Structure, verdict vocabulary, the softening under `epistemology: constructivist`, and the handoffs: see `references/report-format.md`.

## Human ratification

The report is written freely into `audit/`. Nothing else is touched without explicit ratification: the skill **proposes** the text for `participants_or_sources.stopping_rule.halt_rationale_achieved` and **proposes** a deviation when the achieved stopping point differs from the registered rule, but writing into `prereg/stages/*.json` is `osf-prereg`'s job and filing the deviation is `osf-prereg-amend`'s, both after the user accepts. A registered stage is frozen upstream and must not be edited in place (`references/STUDY-RECORD-CONTRACT.md` §7).

## Audit trail

The report **is** the audit entry, at `./audit/saturation-assess-<UTC timestamp>.md` (create `audit/` if absent; recommend adding it to the project `.gitignore`). It records what cannot be recovered from the codings alone: the rule as declared and where it was declared, the parameters actually used and any divergence from the declared ones, the ordering column and its provenance, the unit of accumulation, every diagnostic the script emitted, the researcher's answers in the interview, every `MISSING:` marker, and — for non-computable rules — the researcher's per-criterion judgement, attributed to them. Interpretive text drafted by a model is marked as draft to be owned by the researcher, following `memo-write`'s convention.

## What NOT to do

- Do not compute a number for a rule that does not have one. `information_power`, `conceptual_depth`, `theoretical_saturation`, `situated_interpretive_judgement`, and `resource_constraint` are structured, never scored.
- Do not select a rule after seeing the curve, and do not let the user do it silently. If no rule was declared, the output is labelled descriptive and the report says the rule was undeclared.
- Do not trust row order without asking. Report the ordering column and its provenance in every run.
- Do not report "saturation reached" when what was computed is "the declared criterion held at unit k". Name the rule, the parameters, the order, and the unit.
- Do not treat a criterion that fired *after* collection stopped as a pass. That is exactly the case that needs disclosing, and it routes to `osf-prereg-amend`.
- Do not suppress the Charmaz warning when a criterion fires very early. Raise it as a question about the analysis, not as a verdict on it.
- Do not modify the codings CSV, the codebook, or any registered stage record.
- Do not present a resource constraint or a "will not continue, because…" as a failure. Honestly stated, it discharges the reporting element; JARS–Qual asks for a rationale, not a threshold (Levitt et al. 2018).

## References

Canonical records and verified locators: see `references/REFERENCES.md`. Procedural detail and the per-rule prompt structures: `references/rules.md`.

- **Guest et al. 2020** — the `guest_base_run_threshold` rule; base size, run length, new-information threshold; % new = new codes in the run ÷ unique codes in the base set.
- **Francis et al. 2010** — the `francis_initial_plus_stopping` rule; initial analysis sample plus a stopping criterion, tested after each unit; the pre-specified stratification requirement.
- **Hennink & Kaiser 2022; Hennink et al. 2017** — the `hennink_range` count check; code saturation versus meaning saturation.
- **Malterud et al. 2016** — information power and its five dimensions; the only framework designed for use before the data exist.
- **Nelson 2017** — the five conceptual-depth criteria used as the prompt structure for `conceptual_depth`.
- **Charmaz 2014, Ch. 8** — saturation as a property of *categories*, not of data; the fast-saturation warning.
- **Saunders et al. 2018** — the four models of saturation; saturation as a statement about the unobserved.
- **Low 2019** — why a bare "no new information" is rejected as a warrant.
- **Braun & Clarke 2021** — the reflexive-frame caveat; "dwell with uncertainty"; determinacy, not planning, is the objection.
- **Levitt et al. 2018** — JARS–Qual: the element is a rationale for halting, with saturation parenthetical; no agreed minimum number of participants.
- **Willroth & Atherton 2024** — the deviation vocabulary used when the achieved stopping point differs from the registered rule.
- **Smirnov 2024** — audit-trail requirements for LLM-assisted steps.
