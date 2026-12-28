# irr-report scripts

Python reference implementation that computes inter-rater reliability for qualitative coding CSVs. Invoked by the `irr-report` skill; can also be run directly.

## Install

Requires `uv` (https://docs.astral.sh/uv/). The script is meant to be run with `uv run`, which provisions an isolated environment per invocation — no global installs.

## Run

```bash
uv run --project skills/irr-report/scripts compute-irr \
  --codings path/to/coder_A.csv path/to/coder_B.csv \
  --codebook path/to/codebook.md \
  --output-dir ./audit
```

`compute-irr` is the console entry point declared in `pyproject.toml`
(`[project.scripts]`); invoking it this way resolves regardless of the current
working directory. A bare `compute_irr.py` argument does **not** work — `uv run`
treats a `.py` argument as a filesystem path relative to the CWD, not the
`--project` directory.

Two or more `--codings` CSVs are required. The CSVs must be in the canonical `codebook-apply` schema (see `skills/codebook-apply/references/output-format.md`).

The script:

1. Parses the codebook's YAML frontmatter and body to determine `type` (`flat` | `scheme`) and the code/variable list.
2. Aligns the CSVs on `unit_id` (computes on the overlap).
3. Computes percent agreement, pairwise Cohen's κ, and Krippendorff's α with 95% bootstrap CI per code (flat) or per variable (scheme).
4. For scheme codebooks with a secondary-code policy, computes both strict-primary and lenient-primary-or-secondary α.
5. Writes a per-code CSV under `--output-dir` and prints a JSON payload to stdout.

The `irr-report` skill consumes the stdout JSON to compose the human-readable markdown report.

The script reads the codebook frontmatter `schema_version` and **fails loudly** (clean error, exit 2) if it is outside the supported set (currently `{1}`) rather than mis-parsing. A missing `schema_version` is treated as `1` for backward compatibility.

## Options

- `--alpha-level {nominal,ordinal,interval,ratio}` — override per-variable alpha level. Default: read from codebook variable frontmatter (or `nominal` if unspecified).
- `--bootstrap-iterations N` — default 1000. Bootstrap CI for α and for Cohen's κ.
- `--strict-only` — skip lenient-match computation even if the codebook has a secondary-code policy.
- `--include-ac1` / `--no-include-ac1` — compute Gwet's AC1/AC2 + PABAK alongside κ/α. **Default on.** AC1/AC2 carry an analytic CI (no bootstrap). Use AC2 (ordinal weights) is selected automatically for ordinal scheme variables.
- `--seed N` — random seed for bootstrap reproducibility. Default 42.

## Output

### Stdout — JSON

Structure:

```json
{
  "codebook": {"name": "...", "version": "...", "type": "scheme", "secondary_policy": true, "language": "en"},
  "inputs": [{"path": "...", "sha256": "...", "rows": 213}, ...],
  "coverage": {"coder_A": 200, "coder_B": 195, "overlap": 180},
  "bootstrap_iterations": 1000,
  "seed": 42,
  "alpha_level_override": null,
  "results": [
    {
      "metric_unit": "causal_coherence",
      "n_units": 180,
      "n_coders": 2,
      "percent_agreement": 0.91,
      "kappa_mean": 0.82,
      "kappa_pairs": {"coder_A_vs_coder_B": 0.82},
      "alpha": 0.81,
      "alpha_ci_lower": 0.74,
      "alpha_ci_upper": 0.87,
      "alpha_level": "nominal",
      "missing_rate": 0.02,
      "lenient_alpha": 0.88,
      "lenient_alpha_ci_lower": 0.81,
      "lenient_alpha_ci_upper": 0.93,
      "kappa_ci_lower": 0.71,
      "kappa_ci_upper": 0.90,
      "kappa_pairs_ci": {"coder_A_vs_coder_B": [0.71, 0.90]},
      "lenient_alpha_pairs": {"coder_A_vs_coder_B": 0.88},
      "ac1": 0.86,
      "ac1_ci_lower": 0.79,
      "ac1_ci_upper": 0.93,
      "ac1_coefficient_name": "AC1",
      "pabak": 0.84,
      "pabak_ci_lower": 0.76,
      "pabak_ci_upper": 0.92,
      "applied_prevalence": 0.31,
      "paradox_flag": false,
      "landis_koch_band": "almost perfect",
      "notes": ""
    },
    ...
  ],
  "pooled": {
    "alpha": 0.79,
    "alpha_ci_lower": 0.72,
    "alpha_ci_upper": 0.85,
    "alpha_level": "nominal",
    "mean_kappa": 0.80,
    "landis_koch_band": "substantial",
    "n_units": 180,
    "n_coders": 2,
    "n_codes": 9,
    "n_items": 1620,
    "missing_rate": 0.02
  },
  "diagnostics": {
    "schema_version": 1,
    "n_entries_parsed": 9,
    "duplicate_unit_ids": {"coder_A": {"count": 2, "ids": ["u17", "u43"]}},
    "warnings": []
  },
  "per_code_csv_path": "..."
}
```

All fields beyond the original set are **additive** — existing consumers that read `alpha`, `kappa_mean`, `percent_agreement`, etc. are unaffected. New fields: `kappa_ci_lower/upper`, `kappa_pairs_ci`, `lenient_alpha_pairs`, `ac1`/`ac1_ci_lower`/`ac1_ci_upper`/`ac1_coefficient_name`, `pabak`/`pabak_ci_lower`/`pabak_ci_upper`, `applied_prevalence`, `paradox_flag`, `landis_koch_band`, the top-level `diagnostics` block, and the top-level `pooled` object (`null` when nothing is poolable).

### Per-code CSV

Spreadsheet-friendly form of `results[]` for direct opening in Numbers / Excel / pandas. Schema as in `references/report-format.md`.

## Handling notes

- **Missing `unit_id` overlap.** Script computes on the overlap and reports coverage. If the overlap is empty (or zero coders, or a CSV lacks `unit_id`), it exits with a clean error (exit 2) — it does not crash.
- **Duplicate `unit_id`.** Dropped keep-first (unchanged behaviour) but **never silently**: a per-coder count + id list is written to `diagnostics.duplicate_unit_ids` and warned to stderr.
- **Schema version.** Reads `schema_version`; fails loudly if unsupported (see above).
- **Zero codes/variables parsed.** If the codebook body parses to zero entries (usually a schema mismatch), a loud warning goes to stderr and `diagnostics.warnings`; the script does not proceed to mis-compute on an empty list silently.
- **Codes/variables missing in one CSV.** Reported per-code with `n_units = 0` and a `notes` field; not silently dropped.
- **Secondary-code parsing.** Single cell with `"primary, secondary"` is split on commas; first token is primary, others are secondaries. Quoting allowed.
- **All-same data.** When a code/variable has zero variance, α and κ are undefined and returned as `null` (reported as N/A). AC1/PABAK still return a value (they do not degenerate); their CI bounds become `null`.
- **Kappa paradox.** High percent agreement + low κ sets `paradox_flag = true` and a `notes` string; read AC1/PABAK in that case.
- **Pooled α.** A single overall α across the whole codebook is reported in the top-level `pooled` object and as a trailing `POOLED (all codes/variables)` row in the per-code CSV. Each (unit, code) — flat — or (unit, variable) — scheme — is one item; scheme values are namespaced by variable (`var=value`); the level is always nominal; the CI bootstraps whole units. It is **supplementary** — per-code/variable metrics are the headline (O'Connor & Joffe 2020). `null` when nothing is poolable.
- **α level override.** `--alpha-level` is applied per run to every code/variable (and reflected in each result's `alpha_level`). `interval`/`ratio` require numeric values; on non-numeric (categorical) data the α is returned as `null` (N/A) rather than silently falling back to nominal. Ordinal encoding respects the codebook's declared value order.
- **Landis & Koch band.** Each code/variable carries a `landis_koch_band` label (poor / slight / fair / moderate / substantial / almost perfect) computed from the mean pairwise κ.
- **Bootstrap reproducibility.** Same seed + same inputs produce same CIs (α and κ).

## Tests

Synthetic-fixture tests live in `tests/` and run via `uv`:

```bash
uv run --group dev pytest -q
```

They cover: 2-coder flat, 2-coder scheme with secondaries, 3-coder per-pair κ, empty overlap (clean error), duplicate `unit_id` (warning + recorded drop), zero-variance code (N/A), kappa-paradox (flag + AC1), unsupported `schema_version` (clean failure), `--no-include-ac1`, zero-entries parse warning, the Landis & Koch band, pooled α (+ CSV row), the `--alpha-level interval` override (applied, and N/A on non-numeric data), and ordinal partial-credit vs a nominal override. Fixtures are generated into pytest's `tmp_path`; nothing is written to the repo.

## Dependencies

- `krippendorff` — α implementation, follows Krippendorff (2011) directly.
- `scikit-learn` — Cohen's κ.
- `irrCAC` — Gwet's AC1/AC2 and Brennan-Prediger (PABAK) with analytic CIs.
- `numpy`, `scipy`, `pandas` — numerics and IO.
- `pyyaml` — codebook frontmatter parsing.

Pinned in `pyproject.toml` and locked in `uv.lock`. `pytest` is in the `dev` dependency group.

## Limitations

- Lenient-match α for **N ≥ 3** coders with secondary codes is reported as the **mean of pairwise lenient αs** (per-pair values in `lenient_alpha_pairs`), because lenient matching is asymmetric/non-transitive across >2 coders and a single "true" multi-rater lenient coefficient is not standardly defined. For N = 2 it is the exact single-pair lenient α (unchanged).
- Bootstrap resamples **units**, the standard approximation; Krippendorff's coincidence-based bootstrap is theoretically preferred but marginal at pilot N (see `references/metrics.md`).
- Conger's κ (a multi-rater point statistic) is not yet reported; for N ≥ 3 the per-pair κ table plus α cover the same ground.
