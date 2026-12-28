# IRR report format

Single markdown file at `./audit/irr-report-<UTC timestamp>.md`. Also emits a sidecar CSV `irr-report-<UTC timestamp>-per-code.csv` with the numeric results in spreadsheet-friendly form.

## Sidecar CSV schema

One row per code (flat) or per variable (scheme), then a trailing `POOLED (all codes/variables)` summary row. These are exactly the columns the script emits (`PER_CODE_FIELDS` in `compute_irr.py`); the `verdict` / `threshold` interpretation is composed by the skill in the **markdown** report, not stored in the CSV.

```
metric_unit,             # code label OR variable id (or "POOLED (all codes/variables)")
n_units,                 # units on which the metric was computed
n_coders,                # how many coders contributed
percent_agreement,       # 0..1
kappa_mean,              # pairwise mean across coder pairs
kappa_pairs,             # JSON: {"A_vs_B": 0.78, "A_vs_C": 0.65, ...}
kappa_ci_lower,          # bootstrap CI for the single-pair (N=2) kappa; blank for N>=3
kappa_ci_upper,
kappa_pairs_ci,          # JSON: per-pair [lo, hi]
alpha,                   # Krippendorff's α point estimate
alpha_ci_lower,          # 95% bootstrap CI lower bound
alpha_ci_upper,          # 95% bootstrap CI upper bound
alpha_level,             # nominal | ordinal | interval | ratio
ac1,                     # Gwet's AC1 (or AC2 with ordinal weights); blank if --no-include-ac1
ac1_ci_lower,
ac1_ci_upper,
ac1_coefficient_name,    # "AC1" | "AC2"
pabak,                   # Brennan–Prediger / PABAK
pabak_ci_lower,
pabak_ci_upper,
missing_rate,            # 0..1 — fraction of (coder, unit) cells with no value
applied_prevalence,      # applied fraction (flat) / modal-class share (scheme)
lenient_alpha,           # scheme only with secondaries; else blank
lenient_alpha_ci_lower,
lenient_alpha_ci_upper,
lenient_alpha_pairs,     # JSON: per-pair lenient α
paradox_flag,            # True when high-agreement/low-κ (read AC1/PABAK)
landis_koch_band,        # poor | slight | fair | moderate | substantial | almost perfect (from mean κ)
notes                    # short text — e.g., "low N", "rare code, agreement dominated by joint zero"
```

## Markdown report — canonical structure

```markdown
# Inter-rater reliability — <codebook name> v<version>

**Run timestamp.** <UTC ISO 8601>
**Codebook.** <path>, type=<flat|scheme>, version=<v>
**Coders.** <coder_id_1>, <coder_id_2>, [<coder_id_3>, ...]
**Units in overlap.** <n> (coverage: coder_1 <pct>%, coder_2 <pct>%, ...)
**Decision (TL;DR).** <e.g., "12 of 15 codes are reliable (α ≥ 0.667 with CI lower bound above threshold). 3 codes need revision: ...">

---

## Coverage and data quality

- **Coder pairs compared.** <list>
- **Units in each coder's CSV.** <table>
- **Overlap subset size.** <n>
- **Missing-data rates per code/variable.** <table or "all complete">
- **Value-distribution differences across coders.** <surface notable per-coder marginal differences, e.g., "coder_A applied CODE_X to 35% of units; coder_B to 12% — suggests calibration difference">

## Per-code reliability (flat) / Per-variable reliability (scheme)

A table per code/variable with the headline metrics:

| Code / Variable | n | % agreement | κ (mean pair) | α | α 95% CI | Verdict | Notes |
|---|---:|---:|---:|---:|---|---|---|
| CODE_A | 30 | 0.93 | 0.85 | 0.82 | [0.71, 0.91] | reliable | |
| CODE_B | 30 | 0.87 | 0.45 | 0.42 | [0.18, 0.62] | unreliable | high agreement inflated by rare base rate |
| ... | | | | | | | |

For scheme codebooks with secondary codes, two adjacent columns: `α (strict)` and `α (lenient)` with their CIs.

For each unreliable or borderline code/variable, a sub-section drilling into the disagreements:

```markdown
### Variable / Code: <id> — UNRELIABLE (α=0.42 [0.18, 0.62])

**Per-coder marginals.**
| coder | value distribution |
|---|---|
| A | P:0.40 / R:0.30 / S:0.20 / AU:0.10 |
| B | P:0.50 / R:0.10 / S:0.30 / AU:0.10 |

**Top disagreement patterns.**
| coder A → coder B | count | example unit_id |
|---|---:|---|
| P → R | 5 | S3-A1 |
| R → S | 3 | S7-A2 |

**Likely codebook defect.** <inferred from the pattern, e.g., "P vs R distinction relies on 'in-moment marking' criterion; coders apply this inconsistently — recommend tightening with additional examples">

**Recommendation for codebook-iterate.** <one-line directive>
```

## Cross-variable analysis (scheme only)

- **Per-unit fraction of variables in agreement.** Distribution / histogram.
- **Units with full agreement on all variables.** <count and unit_ids>
- **Units with disagreement on ≥50% of variables.** <count and unit_ids — these are candidates for `case-finder disagreement`>

## Cross-check audit (scheme only, when cross-checks defined)

For each cross-check rule in the codebook:

| Cross-check # | Rule | Coder A violation rate | Coder B violation rate | Agreement on violation |
|---|---|---:|---:|---:|
| 4 | narration_mode = interpreting → causal_coherence usually 1 | 12% | 8% | 80% |

Cross-checks with high disagreement on violation suggest either coder calibration issues OR cross-check rule ambiguity in the codebook.

## Pooled metrics (supplementary)

- Pooled Krippendorff's α (full array): <value> [<ci_lower>, <ci_upper>]
- Pooled mean κ across all codes/variables: <value>
- **Note.** Pooled metrics are reported for completeness but should not be the headline. Per-code/variable metrics above are the primary results.

## Disagreement typology

Aggregate across all codes/variables:

| Type | Count | % |
|---|---:|---:|
| Label/value divergence (primary) | ... | ... |
| Secondary-code divergence only | ... | ... |
| Confidence divergence (both same value, conf gap ≥0.3) | ... | ... |
| Rationale divergence (both same value, different reasoning) | ... | ... |

This typology is the natural input to `case-finder disagreement`.

## Decision and recommendations

**Verdict.** Per the headline TL;DR.

**Codes/variables passing threshold.** <list with α values and CIs>

**Codes/variables not passing threshold.** <list with recommended revision direction per item>

**Recommended path forward.**

- If all reliable → coding is sufficient for the planned analysis. State this explicitly.
- If 1–3 unreliable codes/variables → recommend running `codebook-iterate` with this report as input, then re-coding the same pilot subsample with the revised codebook (Hruschka 2004 loop), then re-running this skill. Document the iteration count.
- If many unreliable codes → suggest staged review:
  - First, check whether all coders received the same codebook version (frontmatter `version`).
  - Then, check per-coder value distributions for systematic skew (one coder consistently over- or under-applying).
  - Then, recommend `codebook-iterate` with focused attention on the unreliable codes.
  - If the codebook itself is in early development, more iteration is expected (Hruschka 2004 shows 3–9 iterations on real corpora).
- If overlap is low (<30%) → reliability is on too narrow a base; recommend expanding the doubly-coded subsample before drawing conclusions.

## Reproducibility appendix

- Script command line invoked.
- Script version (from `pyproject.toml`).
- Python version, package versions of `krippendorff`, `scikit-learn`, `numpy`, `scipy`.
- Bootstrap iterations used.
- Input CSV paths and SHA-256 hashes.
- Codebook path and version.

To replicate the report: run the same script command with the same inputs.
```

## Style conventions

- Round percentages to 2 significant digits (e.g., 0.87, not 0.8678) — false precision is misleading.
- Round κ / α to 2 decimal places.
- Round CIs to 2 decimal places.
- Surface a metric as N/A explicitly when undefined (e.g., variance is zero), don't print misleading zeros.
- Headline TL;DR should be readable to a non-statistician collaborator: "X of Y codes are reliable; Z need revision."

## Length

A well-formed report on 2 coders × 200 units × 12-variable scheme codebook is typically 1500–3000 words. Reports >5000 words usually have too much per-disagreement-pattern detail; move detail to the appendix or refer to `case-finder disagreement` for case-level review.
