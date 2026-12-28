---
name: irr-report
description: Computes inter-rater reliability metrics (percent agreement, Cohen's κ, Krippendorff's α with bootstrap CI) from two or more coders' coding CSVs and generates a markdown report with per-code reliability, disagreement typology, and concrete recommendations. Use this skill after codebook-apply has produced codings from two or more coders (human-vs-human, human-vs-LLM, LLM-vs-LLM-with-different-prompts), when you need to assess coding reliability for publication, identify which codes are reliable vs problematic, or feed disagreement data into codebook-iterate. Trigger on phrases like "compute IRR", "what's the kappa", "calculate Krippendorff's alpha", "intercoder reliability", "how reliable is my coding", "agreement between coders", "compare LLM and human coding", "IRR report", or any reliability-assessment task over codings. Supports flat codebooks (per-code κ + pooled α) and scheme codebooks (per-variable κ + pooled α + secondary-code lenient/strict matching per Reese et al. 2011 reconciliation procedure). Includes a Python reference implementation under scripts/ using the `krippendorff` and `scikit-learn` packages, runnable via `uv run`.
---

# irr-report

Compute inter-rater reliability from two or more coding CSVs and produce a markdown report with per-code metrics, threshold interpretation, disagreement typology, and revision recommendations.

The skill runs a Python script under `scripts/` (managed by `uv`) that does the heavy lifting (Krippendorff's α with bootstrap CI is not something to compute by hand). The skill itself handles inputs, configuration, the report's interpretive prose, and the handoff to `codebook-iterate`.

> Canonical cross-skill definitions (CSV schema, `flag_reason` tokens, confidence, provenance, schema versioning, multilingual policy, epistemology): see `references/SHARED-CONTRACT.md`.

## Use this skill when

- Two or more coders have applied the same codebook to the same units, and you want to assess reliability.
- Comparing LLM coding against human coding (or against another LLM coding under varied conditions per Smirnov 2024).
- Required for publication — most qualitative-and-mixed journals want at least per-code κ or α reported.
- Want to feed structured disagreement data into `codebook-iterate` for the next revision cycle.
- Running the multi-run robustness check (`codebook-apply` with `runs: N` produces N CSVs which become N "coders" for this skill).

Do **not** use this skill to surface specific disagreement cases (use `case-finder disagreement` — IRR gives the metric; case-finder gives the rows). Do **not** use to validate a codebook on single-coder data (use `codebook-validate`).

## When IRR is appropriate at all

Read `references/metrics.md` for the O'Connor & Joffe (2020) discussion of when reliability statistics are methodologically appropriate. Short version: any post-positivist / applied / publication-bound coding benefits from IRR; pure interpretive / constructivist grounded-theory work may not. The skill computes the metrics regardless; the user decides whether to report them.

### Epistemology check — run this *first*

Read the codebook frontmatter `epistemology` (see `references/SHARED-CONTRACT.md` §9) before running.

- **`constructivist`** — **open the run with the caveat, do not bury it.** State up front: *"Under a constructivist/interpretive frame, inter-coder reliability statistics may be conceptually inappropriate (the Braun & Clarke 2013 / Stenbacka 2001 position, surveyed in O'Connor & Joffe 2020) — agreement between coders who each construct meaning is not necessarily a quality signal. I can still compute κ/α if you want them as one lens among several. Compute them?"* Wait for confirmation. If yes, compute and frame the output as **"reliability metrics, computed on request"** — not as a PASS/FAIL quality gate. Point the user to `case-finder disagreement` and `memo-write` (reflexive memos on disagreement) as the more frame-appropriate companions.
- **`positivist`** — proceed normally; IRR is a meaningful quality signal and often required for publication.
- **`pragmatic` or unset** — proceed, but include the metrics.md caveats in the report framing (thresholds are conventions, pooled metrics hide per-code problems). If `epistemology` is unset, note it was undeclared.

This surfaces the metrics.md "when IRR is appropriate" discussion at the *top* of the run rather than leaving it buried. The flag tunes framing only; it never blocks computation.

## Input contract

- **2 or more codings CSVs** in the canonical `codebook-apply` schema. Must share the same `unit_id` set (overlapping subset is acceptable — the skill computes on the overlap and reports the coverage).
- **Codebook** (Markdown + YAML frontmatter) — the skill reads `type`, `name`, `version`, the variable enumerations, and the secondary-code policy if present.
- **Optional pre-registered thresholds** — user-specified κ / α targets per code (e.g., κ ≥ 0.8 for "essential" codes, κ ≥ 0.6 for "exploratory" codes). Default: Landis & Koch bands applied uniformly.

## Output contract

A single markdown file at `./audit/irr-report-<UTC timestamp>.md` (the audit and the user-facing report are one document). Structure: see `references/report-format.md`.

Also produces a sidecar CSV `irr-report-<UTC timestamp>-per-code.csv` with one row per code/variable and columns for each metric (% agreement, κ, α, lower/upper bootstrap CI, n_units, n_coders_compared). Easier to feed into spreadsheets and other tools.

## How metrics are chosen

See `references/metrics.md` for the full discussion. Summary:

- **Percent agreement** — always reported; intuitive but inflated by chance, especially for unbalanced codes.
- **Cohen's κ** — for pairwise comparison; chance-corrected. Reported per code (flat) or per variable (scheme) when N coders = 2.
- **Krippendorff's α** — generalized to N≥2 coders, supports different data levels (nominal / ordinal / interval), handles missing data. Reported per code/variable AND pooled. Default headline metric.
- **Bootstrap 95% CI** for α **and κ** — reported by default (1000 resamples). Without CI, point estimates are misleading on small N.
- **Gwet's AC1/AC2 + PABAK** — kappa-paradox remedies for skewed/rare codes; reported *alongside* κ (never instead of it), with analytic CIs. A `paradox_flag` fires automatically on high-agreement/low-κ codes. See `references/metrics.md`.
- **Per-code/per-variable always**, not just pooled (Hruschka 2004 p. 327; O'Connor & Joffe 2020 p. 9).

## How to run

The script ships under this skill's `scripts/` directory and is run via `uv`
(https://docs.astral.sh/uv/), which provisions an isolated environment per run —
no global installs. Invoke it through the `compute-irr` console entry point so
the command resolves regardless of the current working directory (a bare
`compute_irr.py` filename does **not** resolve — `uv run` treats it as a path):

```
uv run --project <this-skill>/scripts compute-irr \
  --codings <coder1.csv> <coder2.csv> [<coder3.csv> ...] \
  --codebook <codebook.md> \
  --output-dir ./audit \
  [--alpha-level nominal|ordinal|interval|ratio] \
  [--bootstrap-iterations 1000] \
  [--seed 42] \
  [--include-ac1 | --no-include-ac1] \
  [--strict-only]
```

`<this-skill>/scripts` is the `scripts/` directory beside this `SKILL.md` (e.g.
`skills/irr-report/scripts` from the repo root, or the installed skill's own
`scripts/`). The full flag set is in `scripts/README.md`.

The script reads the codebook's `schema_version` and fails loudly (exit 2) if it is unsupported (see `references/SHARED-CONTRACT.md` §7). Gwet's AC1/AC2 + PABAK are computed by default (`--no-include-ac1` to skip); Cohen's κ carries a bootstrap CI; a **pooled** α across all codes/variables and a Landis & Koch band per code are emitted alongside the per-code metrics; `--alpha-level` overrides the per-run level (nominal/ordinal/interval/ratio); duplicate `unit_id`s and zero-overlap inputs are surfaced rather than silently dropped (see `scripts/README.md`).

The skill assembles this command, invokes it, and reads the script's JSON output to compose the markdown report. See `scripts/README.md` for details.

## Codebook-type-specific behavior

See `references/per-codebook-type.md` for the detailed handling of:

- `flat` codebooks — per-code reliability across coders.
- `scheme` codebooks — per-variable reliability; cross-variable agreement; secondary-code reconciliation (strict vs lenient per Reese et al. 2011); cross-check violation rates between coders.
- Secondary-code handling for scheme: both strict-primary and lenient-primary-or-secondary metrics are reported.
- Binary variables (scheme): strict only — binaries have no secondaries.

## Threshold interpretation

Default Landis & Koch (1977) bands for κ:

| κ | Interpretation |
|---|---|
| < 0.00 | poor (worse than chance) |
| 0.00–0.20 | slight |
| 0.21–0.40 | fair |
| 0.41–0.60 | moderate |
| 0.61–0.80 | substantial |
| 0.81–1.00 | almost perfect |

For α, Krippendorff's own guidance is α ≥ 0.80 for "tentative conclusions" and α ≥ 0.667 for "drawing conclusions where bold inferences are not warranted."

The report applies the bands to each code/variable individually and includes O'Connor & Joffe (2020) caveats: thresholds are conventions, not laws; pre-registered thresholds matter more than post-hoc Landis & Koch lookup; pooled metrics can mask per-code problems.

Per-code reliability is also **one optional signal** for example tagging when iterating the codebook (`SHARED-CONTRACT.md` §10): a highly reliable code (κ ≥ 0.80) is a natural anchor for a `[prototype]` example; a code in the "fair"/"moderate" band may benefit from a `[boundary]` example. One lens among the report's outputs — never a required input.

## What NOT to do in this skill

- Do not compute α by hand or in markdown tables — use the Python script. Math errors in α are non-trivial and bootstrap CI by hand is error-prone.
- Do not report only pooled metrics. Per-code/per-variable is required (Hruschka 2004; O'Connor & Joffe 2020).
- Do not silently drop units with missing data. `krippendorff`'s α handles missing values; missing-data rates are reported per code.
- Do not interpret thresholds without surfacing the threshold's caveats — "κ = 0.62 is substantial" is incomplete; report n_units, missing rate, and confidence band.
- Do not modify the input CSVs.
- Do not produce a verdict "reliable" without naming which codes/variables hit the threshold and which did not.

## References

Canonical records and verified locators: see `references/REFERENCES.md`.

- **Krippendorff 2011 / 2019** — mathematical reference for α and bootstrap CI; α thresholds (2019, Ch. 12).
- **Hruschka et al. 2004** — κ ≥ 0.8 threshold tradition; per-code reporting; iterative revision.
- **O'Connor & Joffe 2020** — *pro-ICR* guidance: when IRR is appropriate; false precision; pooled-vs-per-code; pre-registered thresholds. (They *survey* the anti-ICR objections — see Braun & Clarke 2013.)
- **Braun & Clarke 2013** — the anti-ICR / reflexive position (reliability not an appropriate criterion under an interpretive frame).
- **Braun & Clarke 2023** — TA typology (coding-reliability / codebook / reflexive TA); "methodological incoherence" of bolting ICR onto reflexive TA.
- **Landis & Koch 1977** — conventional κ interpretation bands (also applied to AC1/AC2/PABAK).
- **Gwet 2014** — AC1/AC2; report alongside κ; probabilistic benchmarking.
- **Byrt et al. 1993** — PABAK.
- **Feinstein & Cicchetti 1990; Cicchetti & Feinstein 1990** — the kappa paradox.
- **Zapf et al. 2016** — comparison of κ/AC1; bootstrap CIs.
- **Cohen 1960** — Cohen's κ definition.
- **Reese et al. 2011** — lenient-match reconciliation for scheme codebooks with secondary codes.
- **Smirnov 2024** — multi-LLM-agent reliability design; LLM-vs-human IRR.
