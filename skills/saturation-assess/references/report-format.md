# Report format

The report is a single Markdown file at `./audit/saturation-assess-<UTC timestamp>.md`. It serves three functions: the human-readable answer for the researcher, the audit entry for the run, and the source text for the halt rationale that will appear in the Method section. A sidecar `saturation-assess-<UTC timestamp>-accumulation.csv` carries the per-unit table for plotting.

Structure is stable across runs so that two runs on the same corpus — before and after a coding revision, say — can be diffed.

## Canonical sections

```markdown
# saturation-assess — <study or codebook name>

**Run timestamp.** <UTC ISO 8601>
**Codings.** <path>, N rows=<N>, N accumulation units=<N> (<unit of accumulation>)
**Codebook.** <path>, <name>, v<version>, type=<flat|scheme>  — or "not supplied"
**Rule declared.** <rule_type> — <where it was declared: study record path + stage + field, prereg URL, or "not declared">
**Parameters as declared.** <verbatim>
**Ordering.** <column name> (<from --order-by | CSV row order, unconfirmed | CSV row order, confirmed by researcher>)
**Epistemology.** positivist | constructivist | pragmatic | unset (treated as pragmatic)
**Interaction level.** autonomous | milestone | interactive
**Verdict.** <one line, from the vocabulary below>

---

## What was declared

<The rule and its parameters, reproduced verbatim from the source, with the source named.
The declared rationale, verbatim — JARS's actual reporting element is the rationale, not the number.
Stratification factors, if any. Any MISSING: markers for what was declared vaguely or not at all.>

## What was computed

<The parameters actually used, and every place they differ from the declared ones, with why.
The formula instantiated with this study's numbers — e.g.
"% new = new codes in units 5–6 ÷ unique codes in units 1–4 = 1 ÷ 23 = 4.3%".
The unit of accumulation and how rows were aggregated to it.
For tier-3 rules this section reads "not computed — see Judgement below" and says why.>

## Accumulation

| # | unit_id | codes applied | new codes | cumulative unique | % new over run | criterion |
|---|---|---|---|---|---|---|
| 1 | P01 | 7 | RESPITE, DRIFT, … (7) | 7 | — | not yet testable |
| … | | | | | | |
| 6 | P06 | 5 | LATE_DISCLOSURE (1) | 24 | 4.3% | holds |

<Name the new codes, do not only count them. A named late arrival is the thing a
reader will want to look at, and the thing case-finder can retrieve.>

## Verdict

<Two to four sentences. Name the rule, the parameters, the ordering, and the unit — never
"saturation was reached" unqualified. State separately whether the criterion held and whether
the *actual stop* is evidenced by it.>

## Judgement (tier-3 rules; also required under epistemology: constructivist)

<One block per declared criterion: the criterion verbatim, the prompt asked, the researcher's
answer, the evidence attached (unit ids, quotes, memo paths), and their verdict for that
criterion in their words. No aggregation, no score. Model-drafted text marked as draft to be
owned by the researcher.>

## Diagnostics

- Ordering source and whether it was confirmed
- Ties in the ordering column, and whether any spans the criterion point
- Rows aggregated per accumulation unit (min / median / max)
- Unevaluated cells (empty vs `0`) and whether the codebook was available to tell them apart
- Base set size against corpus size; run truncation at the end of the corpus
- Codes never applied anywhere in the corpus (with the codebook)
- Residual-code policy, or its absence
- Strata coverage at the criterion point (`francis_initial_plus_stopping`)
- Script exit code and any warnings it emitted

## What this does not establish

<The standing paragraph. Present in every report, every epistemology.>

## Handoff

<Only the routes that apply, each with the specific reason it applies here.>

## Reproducibility appendix

- Codings file path and SHA-256
- Codebook path, version, and `schema_version`
- Exact command line invoked
- Script version and full JSON output path
- Ordering column, unit of accumulation, aggregation rule
- Interview answers, verbatim
```

## Verdict vocabulary

Five states. The distinction between "the criterion held" and "the stop is evidenced" is the one that matters, and collapsing them is the most common way a saturation claim goes wrong.

| Verdict | Meaning |
|---|---|
| `MET at unit <k> of <N>` | The declared criterion first held at ordered unit k, and collection stopped at or after k. The stop is evidenced by the rule. |
| `MET at unit <k>, AFTER COLLECTION STOPPED at unit <m>` | k > m. The criterion holds on the corpus as coded, but it had not fired when the researcher stopped. This is a divergence between the registered rule and the achieved stopping point — route to `osf-prereg-amend`. |
| `NOT MET within the corpus` | The criterion never held over N units. Not a failure of the study; a fact about the rule and this corpus, and often a finding worth reporting in its own right. |
| `NOT ASSESSED — judgement recorded` | Tier-3 rule. The Judgement section carries the researcher's account. |
| `DESCRIPTIVE ONLY — no rule was declared` | The accumulation table is reported as description. No rule is selected retrospectively, and the report says the rule was undeclared. |

Never write "saturation was reached." Write which rule, at which parameters, over which ordering, at which unit.

## Framing by epistemology

The flag tunes framing and never blocks (`SHARED-CONTRACT.md` §9).

**`positivist`** — the verdict vocabulary as written. The *What this does not establish* section still appears; it is not a constructivist courtesy but a property of the inference.

**`pragmatic` or unset** — as above, plus a line noting that thresholds and parameter defaults are conventions, and, if the flag is unset, that it was undeclared and pragmatic was assumed.

**`constructivist`** — soften and reorder, in this order of operations:

- **Open with the caveat, do not bury it.** Before the verdict: *"Under a reflexive frame, saturation concepts are not consistent with the values and assumptions of reflexive TA; meaning is generated through interpretation of, not excavated from, data, and stopping judgements cannot be determined (wholly) in advance of analysis (Braun & Clarke 2021). I can compute the declared criterion as one lens, and I can structure your own account of the stopping judgement instead — or both. Which do you want?"* Wait for the answer.
- **Replace the verdict vocabulary with descriptive language.** "MET at unit 8" becomes "the declared criterion was satisfied at ordered unit 8, over this ordering and these 24 codes." The five states remain as structure; the imperative mood goes.
- **The Judgement section becomes required even for a computable rule.** The number is context for the researcher's account, not a substitute for it.
- **Foreground the accumulation table as a description of how the coding frame filled up**, not as a warrant for having stopped.
- **Point to `memo-write`** in the handoff regardless of what else applies. Under this frame the analytic claim belongs in a memo the researcher owns.

Keep the adaptation proportionate. One caveat, well placed, is the whole intervention; repeating it in every section is lecturing.

## The standing paragraph

Present in every report, worded to the run but making all three points:

> What was computed is that **the declared rule held on this corpus, in this order, over these codes**. It is not evidence that nothing further would have been found. Saturation's logic is a statement about the unobserved and therefore an uncertain predictive claim (Saunders et al. 2018), and a bare "no new information" gives no guidance and is strictly a logical fallacy (Low 2019). What the count tracks is codes in the coding frame, not categories with properties — theoretical saturation is a claim about categories being robust, and "nothing new happening" in the data is not the same claim (Charmaz 2014, Ch. 8). The ordering used was <X>; a different ordering of the same units would move the criterion point.

## Handoff

Emit only the routes that apply, each with the reason it applies in this run.

- **`osf-prereg-amend`** — whenever the achieved stopping point differs from the registered rule: the criterion fired after collection stopped, the criterion never fired, the parameters used differ from those declared, or a declared stratum was unsampled at the criterion point. Supply the material and let that skill do the filing: `field_path: participants_or_sources.stopping_rule`, `type: sample size` from the Willroth & Atherton (2024) vocabulary, `original_wording` from the registered stage, and a `deviation_description` drawn from the Verdict section. **Propose; do not write.** A registered stage is frozen (`STUDY-RECORD-CONTRACT.md` §7), and the deviations record is ratified before anything lands.
- **`case-finder`** — when the question is *which units* rather than *how many*. A code arriving late is a case to read (`exemplar`, or `outlier` if its configuration is unusual); a stretch of units contributing nothing new may be units that fit no code at all rather than units that confirmed the frame (`negative`). Route here before concluding anything about the flat tail.
- **`memo-write`** — when the question is interpretive rather than numeric: whether the categories have properties, whether the analysis kept its criticality, what the researcher actually knew at the moment they stopped. That argument belongs in a memo under `memos/`, owned by the researcher — not in the audit log, which is the machine's record (`SHARED-CONTRACT.md` §6).
- **`codebook-validate` → `codebook-iterate`** — when the curve flattens because the codebook is too coarse rather than because the corpus stopped surprising anyone. The tell is a small code set with high per-code applicability, or codes never applied sitting beside a flat tail.
- **Back to the study record** — the report supplies candidate text for `participants_or_sources.stopping_rule.halt_rationale_achieved`, which sits `deferred` until the results stage. The researcher writes the final wording; `osf-prereg` puts it in the record.

## Sidecar CSV

`saturation-assess-<UTC timestamp>-accumulation.csv`, written by the script into `--output-dir`, one row per accumulation unit. Its columns are the script's, and they are stable — this is what gets plotted and what a second run is diffed against:

`position` · `unit` · `rows` (how many CSV rows aggregated into this unit) · `n_new_themes` · `cumulative_themes` · `new_themes` (`; `-joined names)

The per-run percentage and criterion state are **not** in the sidecar; they live in the JSON payload's `result.runs[]`, keyed by `run_start_position` / `run_end_position`. Carry them into the report's Accumulation table rather than expecting them in the CSV.

## Style

- Name the rule and its parameters every time a number appears. A percentage without its denominator is not interpretable, and the denominator here is a choice.
- Name the new codes, not just their count. The count answers the rule; the names are what a reader wants.
- Prefer "the declared criterion held at unit 8" over "saturation at 8". The first is checkable.
- Say what was assumed. Ordering, unit of accumulation, and the empty-versus-zero reading are all assumptions, and all three change the answer.
- Surface uncertainty rather than resolving it silently — "the criterion point depends on how the three same-day interviews are ordered; on one ordering it is unit 7, on another unit 9."
- Do not congratulate. A met criterion is a fact about a rule, not an achievement.

## Length

A report on a 20-interview corpus with a computable rule is typically 700–1500 words including the table. A tier-3 report is usually longer, because the Judgement section carries the researcher's own text — that length is content, not padding. Reports over 3000 words on a computable rule usually mean the accumulation table should move to the sidecar CSV and be summarized here.
