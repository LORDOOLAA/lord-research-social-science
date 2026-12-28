# Codebook-type-specific IRR procedures

The IRR computation adapts to whether the codebook is `flat` or `scheme`. The differences are not cosmetic — they affect what gets compared, how missing data is handled, and what reconciliation procedures apply.

## `flat` codebooks

### Unit of comparison

For each code, build a binary vector across coders × units:

```
            unit_1  unit_2  unit_3  ...
coder_A      1       0       1
coder_B      1       0       0
coder_C      0       1       1
```

### Metrics computed per code

- Percent agreement (across coder pairs).
- Pairwise κ (averaged across pairs if N ≥ 3; report each pair too).
- Krippendorff's α on the per-code binary vector with `level=nominal`. Bootstrap CI.

### Pooled metric

Krippendorff's α computed across all (coder, unit, code) tuples as a single 3-mode reliability problem — gives the "overall agreement on the codebook" number. Reported as supplementary, not headline.

### What to look for

- **Reliable codes** — high α with CI lower bound above threshold.
- **Unreliable codes** — low α or CI lower bound below threshold.
- **Asymmetric codes** — high κ but low α (happens when one coder almost never applies a code; the agreement is mostly on "neither applies"). Surface.
- **Codes with high agreement and high prevalence** — these are the codebook's reliable backbone.
- **Codes with high agreement and very low prevalence** (e.g., applied to 1 of 30 units) — agreement is dominated by joint non-application; metric is essentially uninformative. Surface with a "low information" note.

### Combination metrics

Average κ / α across all codes — reported as a "codebook-level summary" but explicitly framed as inferior to per-code reporting.

## `scheme` codebooks

### Unit of comparison (per variable)

For each variable, build the cross-coder value matrix:

```
                unit_1  unit_2  unit_3  ...
coder_A           R       P       S
coder_B           R       R       S
coder_C           P       P       AU
```

### Metrics computed per variable

- Percent agreement.
- Pairwise κ.
- Krippendorff's α with `level=nominal` (default) or `level=ordinal` (when the variable's frontmatter declares ordinal). Bootstrap CI.

### Cross-variable analysis

Per-unit, compute the fraction of variables on which the coders agreed. Distribution of this fraction across units is reported — e.g., "70% of units had agreement on ≥80% of variables." Surfaces whether disagreement is concentrated on a few units (consistent coding overall, a few hard units) or spread across all units (codebook-wide unclarity).

For scheme codebooks with explicit cross-check rules (e.g., a narrative-coherence scheme with a dozen cross-checks), the skill computes:

- **Cross-check violation rate per coder** — how often each coder produced a configuration that the cross-check flags as unusual.
- **Cross-check agreement** — when both coders produced configurations that triggered the same cross-check.

Surfaced as input to `codebook-iterate` if cross-checks are systematically violated by one coder more than another (signals coder calibration or codebook ambiguity in the cross-check rule itself).

### Pooled metric

Krippendorff's α over the full (coder, unit, variable, value) array, treating each (variable, value) as a discrete category in a nominal scheme. Reported as supplementary.

## Secondary codes — strict vs lenient matching

When a scheme codebook supports secondary codes (the `## Secondary codes and reconciliation` section in the codebook body), the skill reports **two** sets of metrics:

### Strict match

Primary-vs-primary only. The reference Reese et al. (2011) procedure for "strict" agreement.

A unit is "agreement" on a variable if both coders' primary values match. Secondary codes are ignored.

### Lenient match

The reference Reese et al. (2011) procedure for "lenient" agreement. A unit is "agreement" on a variable if the secondary coder's primary value matches *either* the reference coder's primary OR secondary.

- For 2-coder symmetric comparison, the lenient match is symmetric: agreement iff one coder's primary is in the other coder's primary-or-secondary set.
- For N ≥ 3 coders, the skill computes lenient agreement pairwise and reports per-pair.

Both strict and lenient are reported by default. Practitioners typically report strict as the headline (more conservative); lenient as supplementary to show how much disagreement comes from secondary-code-only differences (often interpretively meaningful but not technically "different").

### Binary variables

Binary variables have no secondary codes by definition. The skill reports strict-only for binaries; "lenient match" is undefined and the report says so.

### Mixed CSVs

If one coder's CSV has secondary-code columns and another's doesn't, the lenient match for those variables uses the available coder's primary-or-secondary set against the other's primary alone. The asymmetry is flagged in the report.

## Cross-check reconciliation (scheme only)

When the codebook has cross-checks, each unit can be tagged with which cross-checks it triggered for each coder. For example, codebook cross-check #4: "narration_mode = interpreting → causal_coherence usually 1".

The skill computes:

- For each coder, what proportion of their codings violated cross-check #4 (narration_mode = interpreting coded with causal_coherence = 0).
- Whether coders agree on which cross-checks they violated. If both coders violated #4 on the same unit, that suggests genuine corpus deviation from the cross-check expectation; if only one did, that's a coder-calibration signal.

Reported in a sub-section "Cross-check audit" in the report.

## Numeric / ordinal / interval variables

If a variable's codebook declares `type: ordinal`, α is computed with the ordinal difference function (disagreements between adjacent values get partial credit), and the encoding respects the codebook's declared value order rather than the order values happen to appear in the data. The script's `--alpha-level` flag overrides the level per run and is applied to every code/variable (reflected in each result's `alpha_level`).

For `type: interval` or `type: ratio` (less common in qualitative coding), the corresponding α difference functions apply. The `krippendorff` package supports all of these and the skill passes the level through. `interval`/`ratio` require numeric values; on non-numeric (categorical) data the α is returned as N/A (`null`) rather than silently falling back to nominal.

## When data is sparse

Some scheme variables apply only to a subset of units (e.g., variables that are NaN when MD=AU per cross-check rules). The skill computes α on the subset where both coders assigned a value, and reports the subset size. If the subset is < 10 units, the metric is flagged as "low N — interpret with caution" and the CI will be very wide.

## Per-coder marginals

For each coder, the report includes the per-code applicability rate (flat) or per-variable value distribution (scheme). Compare these distributions across coders — large differences suggest coder calibration issues (e.g., one coder consistently applies a code more freely than another) independent of the κ/α metric.

## Report integration

All of the above feed into the structure documented in `report-format.md`. The skill orchestrates: it picks the right metrics for the codebook type, calls the Python script with the right flags, parses the script's JSON output, composes the markdown report, and writes the sidecar CSV.
