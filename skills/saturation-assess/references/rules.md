# Stopping rules — what is computable, and what to do with the rest

The `rule_type` vocabulary is closed and defined once, in `STUDY-RECORD-CONTRACT.md` §8.4. This file says what `saturation-assess` does with each value: which rules can be evaluated arithmetically against a codings CSV, which cannot, and how the non-computable ones are handled so that the researcher's judgement is *structured and recorded* rather than replaced by a number that would look like evidence.

Three tiers:

| Tier | Rules | What the skill produces |
|---|---|---|
| **Computable** | `guest_base_run_threshold`, `francis_initial_plus_stopping` | An accumulation table, a criterion state at every unit, and the first unit at which the criterion held |
| **Count check** | `hennink_range`, `inclusion_criteria_satisfied`, `enriching_answer`, `other` | A comparison against what was declared, with the accumulation table as context and not as the criterion |
| **Structured judgement** | `information_power`, `conceptual_depth`, `theoretical_saturation`, `situated_interpretive_judgement`, `resource_constraint` | The declared criteria restated verbatim, a prompt per criterion, the evidence the researcher attaches, and their own verdict per criterion — attributed to them |

The tier is a property of the rule, not of the study. A researcher with `epistemology: positivist` and an `information_power` rule still gets tier 3; a researcher with `epistemology: constructivist` and a `guest_base_run_threshold` rule still gets tier 1, framed per `report-format.md`.

---

## 1. Cross-cutting definitions

These hold for every tier and are stated in the report each run.

**What counts as a unit.** The row granularity of the codings CSV is not automatically the accumulation granularity. A corpus that went through `segment` has many rows per interview; a corpus with `unit_focus` (`SHARED-CONTRACT.md` §5) has several rows per source text. Accumulating over segments answers "when did the coding frame stop growing across segments", which is a different claim from "when did it stop growing across participants" — and the second is nearly always the one the stopping rule meant. Ask; then aggregate to the declared unit before accumulating, and record which aggregation was used.

**What counts as a new code.**

- **`flat` codebook** — a code column taking `1` for the first time in the ordering. A `0` is evaluated-and-absent; an empty cell is not-evaluated and is *not* the same thing (`SHARED-CONTRACT.md` §1). Without the codebook the tool cannot always tell them apart, which is why `--codebook` is recommended.
- **`scheme` codebook** — the analogue of a code is a **(variable, value) pair** assigned for the first time. A variable is not "new" after its first unit; its individual values are what accumulate. Secondary codes count as assignments of their value.
- Residual codes count as codes if the codebook defines them as codes; a `no_fit_no_residual` flag is not a code and never increments the count. Report the residual-code policy in the diagnostics, since a codebook without one systematically depresses the curve.

**Ordering.** The tool uses `--order-by` when given, and CSV row order otherwise; the payload's `order` block always states which, alongside the grouping column and a standing caveat. Row order is an *assumption*, and a wrong one is silent: a shuffled corpus yields a different criterion point on identical data. Guest et al. (2020) accumulate over interviews in the order they were conducted.

**Ties and same-day units.** The sort is stable, so units tied on the ordering column keep their CSV order — but **nothing flags a tie**. Check for them before believing a criterion point. Where a tie spans that point, the report says so and gives the range of units over which the answer depends on the tiebreak, rather than picking one and moving on.

**Truncation.** A run that would extend past the last unit is never evaluated: the windows stop at `n − run_length`, so a trailing stretch of quiet units shorter than the run is simply not a satisfied run. The tool does not say this in words — the report must, as "criterion not established within the corpus; the last N units are consistent with it but the run is incomplete." Never round up.

---

## 2. Computable: `guest_base_run_threshold`

Guest et al. (2020). Three declared parameters, all of which the report echoes verbatim as declared before echoing the values actually used.

| Parameter | Meaning | Values reported by the authors |
|---|---|---|
| `base_size` | The denominator — the first *k* units, whose unique codes form the base set | 4 is reported as sufficient |
| `run_length` | How many consecutive later units the new-information percentage is computed over | 2–3 |
| `new_information_threshold` | The percentage at or below which the criterion holds | ≤ 5%, or 0% for a strict reading |

**The formula.**

```
% new  =  (number of codes appearing for the first time within the run)
          ÷ (number of unique codes in the base set)
```

The denominator is the base set, fixed at unit `base_size`. It is *not* the running cumulative total, and it is not the corpus total — using either produces a smaller percentage and an earlier, wrong criterion point. The run slides forward one unit at a time; the criterion holds at the first unit where the completed run's percentage is at or below the threshold. At base 4 / run 2 / ≤5%, the authors' own corpora reach the criterion at roughly 6+2 to 9+2 interviews.

**What the tool emits.** Two levels. The `accumulation` table carries, per ordered unit, its `position`, its `unit` key, how many CSV `rows` aggregated into it, the `new_themes` by name, `n_new`, and the `cumulative` unique count. The rule's `result` carries `base_set_themes` (the fixed denominator) and a `runs[]` array — one entry per sliding window, with `run_start_position`, `run_end_position`, the units in it, `new_themes`, `pct_new`, and `meets_threshold` — then `reached`, `reached_at_position`, and `reported_as` in the authors' own `base+run` shorthand. The per-unit criterion state is not emitted; derive it from `runs[]` for the report's Accumulation table.

**Edge conditions the report must name.**

- Fewer units than `base_size + run_length` — the criterion cannot be evaluated yet. The tool returns `computed: false` with that reason and exit `1`; say so and stop, and say it is a statement about the data rather than a failure.
- The base set is empty (no codes applied in the first `base_size` units) — the denominator is zero, and the tool returns `computed: false`, "% new is undefined". Report `undefined`, never `0%` and never "criterion met". A zero base set usually means the ordering is wrong or coding started later than collection.
- The threshold holds, then stops holding, then holds again — `runs[]` carries every window, so report the **first** in which it held *and* the later non-holding ones. A criterion that un-fires is a finding about the corpus, not noise to smooth.
- Parameters were not declared in advance — the tool's defaults (base 4, run 2, threshold 0.05) may be used, but they are labelled as *defaults*, not as the researcher's commitment, and the verdict is descriptive.

---

## 3. Computable: `francis_initial_plus_stopping`

Francis et al. (2010). Two named a-priori commitments and one requirement that is easy to skip and is load-bearing.

| Parameter | Meaning |
|---|---|
| `initial_analysis_sample` | The minimum number of units analysed before the stopping criterion is tested at all |
| `stopping_criterion_n` | The number of *consecutive* further units that must yield no new codes |
| `stratification_factors` | The factors the sample was pre-specified to span |

Canonically "10+3": at least ten interviews, then three consecutive interviews with no new themes, **tested after each successive interview**. The tool implements exactly that — after each unit past the initial sample, it looks over a window of `stopping_criterion_n` units and asks whether any of them contributed a code appearing for the first time. The CLI flags are `--initial-sample` (default 10) and `--stopping-n` (default 3).

**What the tool emits.** `initial_analysis_sample`, `stopping_criterion_n`, `themes_after_initial_sample`, `reached`, `reached_at_position`, and a standing note that stratification is a design fact the program cannot check. It does **not** emit the near-misses — the runs that got close and broke — so read them off the `accumulation` table's `n_new` column and put them in the report. A run of 2 that broke at unit 14 in a 10+3 design is worth seeing.

**Stratification is a requirement, not a nicety.** Francis et al. require the stratification factors to be pre-specified, because otherwise "spurious early data saturation may be achieved due to spurious homogeneity of the sample" — a corpus that happens to run through similar participants first stops producing new codes for a reason that has nothing to do with the phenomenon. The skill therefore:

- asks for the stratification factors in the interview, and asks whether the codings CSV carries them as columns;
- when they are present, reports the strata coverage at the criterion point — which strata had been sampled by then, and which had not;
- when strata are unrepresented at the criterion point, states it in the verdict, because a criterion that fired before a declared stratum was sampled is the exact failure Francis et al. warn about;
- when no factors were declared, writes `MISSING: stratification factors were not pre-specified; the criterion point cannot be distinguished from spurious homogeneity` and qualifies the verdict rather than withholding it.

**Scope.** Francis et al. developed the rule for theory-based content analysis with pre-specified constructs. Applied to a wholly inductive analysis it still computes, but the report notes the mismatch — an inductive frame that keeps generating codes is behaving as it should, not failing a criterion.

---

## 4. Count checks

These are answered against declared numbers or declared conditions rather than against a curve. The accumulation table is still produced and still reported, as context — clearly labelled as description, never as the criterion.

- **`hennink_range`** — was the achieved N inside the declared range? Report the achieved N, the declared `range_low`/`range_high`, and the declared `saturation_type`. The empirical ranges the authors report are 9–17 interviews or 4–8 focus group discussions (Hennink & Kaiser 2022), and the type matters: code saturation arrives around nine interviews, meaning saturation between 16 and 24 (Hennink et al. 2017). A study that declared `meaning` and stopped at 10 is inside no range it declared; say so.
- **`inclusion_criteria_satisfied`** — the criterion is an eligibility ledger, not a code curve. Ask what the criteria were and which were satisfied when. The codings are irrelevant to the verdict.
- **`enriching_answer`** — a judgement in the form of a condition. Record the condition as declared and the researcher's account of when it was met.
- **`other`** — whatever was declared. A `rationale` is required at declaration time whatever the `rule_type` (`STUDY-RECORD-CONTRACT.md` §8.4), and for `other` it is the only statement of what the rule means; restate it and structure the assessment around its own terms.

---

## 5. Structured judgement — the general procedure

For tier 3 the skill runs the same shape whichever rule it is, and generates no verdict of its own:

1. **Restate the declared criteria verbatim**, from the study record or the interview. If the declaration was vague, that is the first finding — `MISSING: <criterion> was declared as "<text>", which does not state what would count as satisfying it`.
2. **One prompt per criterion**, in the researcher's own terms (below).
3. **Attach evidence to each answer** — unit ids, quotes, memo paths, codebook entries. An answer with no evidence attached is recorded as an assertion and labelled one.
4. **Record the researcher's verdict per criterion**, in their words, attributed to them.
5. **Never aggregate the criteria into a score.** Five satisfied criteria is not "5/5"; the criteria are not commensurable and the count would be read as a measurement.
6. **Flag model-drafted text.** Anything the LLM drafted is marked as draft to be owned by the researcher, following `memo-write`'s convention. The report may hold the researcher's judgement; it may not manufacture it.

The accumulation table may still be computed and shown for context if the researcher wants it — it is often genuinely informative — but it is not evidence for the declared rule and the report does not let it read as such.

### `information_power` — Malterud et al. 2016

Five dimensions, each a prompt. The governing principle is that "the more information the sample holds, the lower amount of participants is needed", so each dimension is asked as *how much information does this sample hold on this axis*, not as a quantity.

- **Aim of the study** — how broad or narrow is the aim? A narrow aim needs fewer participants; a broad one needs more.
- **Sample specificity** — how densely do these particular participants hold experience of the phenomenon? Highly specific samples carry more information per participant.
- **Use of established theory** — is the study supported by, or building, theory? Established theoretical support reduces the information the sample must supply on its own.
- **Quality of dialogue** — how strong was the actual communication in the interviews? Sharp, articulate dialogue carries more information than thin dialogue, and the researcher is the only one who can judge this.
- **Analysis strategy** — cross-case analysis over many participants, or in-depth analysis of a few? These need different amounts.

Note what this rule is for. Information power is the only framework designed for use **before** the data exist. At the results stage the honest question is therefore not "was the number hit" but "did the five dimensions turn out as anticipated, and where did they not?" — a dimension that came out weaker than expected (thin dialogue, a less specific sample than planned) is the finding, and often a deviation.

### `conceptual_depth` — Nelson 2017

Five prospectively-declarable criteria, used verbatim as the prompt structure:

- **Range** — does the analysis span the breadth of the phenomenon, or only part of it? What is out of range, and was that a choice?
- **Complexity** — do the categories have internal structure — properties, dimensions, conditions — or are they labels?
- **Subtlety** — does the analysis distinguish nuances that a coarse reading would collapse? Name one distinction the analysis can make that it could not make earlier.
- **Resonance** — do the concepts speak to, extend, or productively contradict what is already known? Against what?
- **Validity** — is the conceptual account defensible against the data, including the cases that do not fit it? Which cases were tested against it?

Each answer wants a concrete referent. `case-finder exemplar` supplies units for **range** and **complexity**; `case-finder negative-theoretical` supplies the disconfirming cases that **validity** requires; `memo-write` is where **resonance** actually gets argued. Route rather than paraphrase.

### `theoretical_saturation` — Charmaz 2014, Ch. 8

The single most important correction this file makes: **theoretical saturation is about categories, not about data.** Saturation means the categories are robust because no new *properties* are emerging from further comparison. Defining it as "nothing new happening" in the data yields, in Charmaz's terms, a false conclusion — the acid test is whether the categories are rich and have conceptual depth.

The prompt structure is therefore **per category, not per unit**:

- Which categories does the analysis claim? List them.
- For each: what are its properties and dimensions? Along which of them does it vary?
- For each: what was the last comparison that produced a new property, and where in the sequence did it fall?
- Which categories are still thin, and what would thicken them?
- What theoretical sampling was done *in response to* the developing categories, and what did it return?

**Raise the fast-saturation warning explicitly when it applies.** Charmaz's warning is that reaching saturation quickly signals an analysis that lacks criticality and complexity. When a researcher reports theoretical saturation at a small N, or when the computed curve (if one was run for context) flattens very early, the skill puts the question: *does the flatness reflect a saturated set of categories, or a coding frame that stopped being interrogated?* Ask it as a question about the analysis. It is not the skill's verdict to give, and stating it as one would be both rude and wrong.

### `situated_interpretive_judgement` — Braun & Clarke 2021

The rule declares, honestly, that the stopping judgement is situated and interpretive. There is nothing to compute and nothing to score, and asking for a number here would contradict the declaration the researcher made.

What the skill records: what was decided, when, by whom, on what grounds, and what was known at the time. The framing follows the source — "dwell with uncertainty"; meaning is "generated through interpretation of, not excavated from, data"; the judgement "cannot be determined *(wholly)* in advance of analysis". If the researcher wants something more articulated than a narrative account, the same authors endorse information power, and offering that is appropriate; pushing a numeric rule is not.

### `resource_constraint`

Common, honest, and a complete answer. Structure it and do not dress it up:

- What was the constraint — funding, time, access, ethics approval expiry, participant availability?
- When did it bind, and was that anticipated?
- What was achieved by then, and what was not?
- What remains unexplored as a consequence, and what would it take to explore it?

JARS–Qual asks for a *rationale* for halting, with saturation offered only as one parenthetical example, and there is no agreed minimum number of participants (Levitt et al. 2018). A clearly stated resource constraint discharges the reporting element. Presenting it as saturation would not — and the difference between the two is exactly the kind of thing a deviations register exists to capture (Willroth & Atherton 2024).

---

## 6. When the rule and the frame disagree

Two mismatches recur, and both are warnings rather than blocks:

- **A numeric rule under reflexive thematic analysis.** Already flagged at declaration time (`STUDY-RECORD-CONTRACT.md` §8.4); the skill repeats it at assessment time, because this is the moment the number is about to be written into a paper. Say it plainly, offer the structured-judgement path, and compute if asked.
- **A tier-3 rule paired with a demand for a number.** A researcher asking "so did we reach saturation, yes or no" about an `information_power` declaration is asking the skill to convert a judgement into a measurement. Decline the conversion, explain why in one sentence, and give them the structured account instead — it is what a reviewer will actually accept.

Neither mismatch is a reason to refuse to help. The skill's job is to make the assessment honest, not to make it hard.
