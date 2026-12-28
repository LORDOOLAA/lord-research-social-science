# Metrics — choice, computation, interpretation

Three reliability statistics, each with a specific role. They are not interchangeable, and reporting only one (or worse, picking the most favorable post-hoc) is the principal anti-pattern in qualitative reliability reporting (O'Connor & Joffe 2020, p. 5: *"false precision … merely including a high ICR figure may lead to unjustifiably positive judgments of otherwise weak studies"*).

## Percent agreement

**What it is.** Proportion of units where two (or more) coders assigned the same value.

**Strength.** Intuitive. Communicates well to non-technical audiences. Always reported alongside κ / α as a sanity check.

**Weakness.** Inflated by chance, especially when the value distribution is unbalanced. For a binary code applied to 5% of units (the typical "rare" code), two random coders agree 90.5% of the time by chance alone. Reporting only percent agreement on rare codes is misleading; κ corrects this.

**When to report.** Always, alongside κ / α. Never as the sole metric.

## Cohen's κ

**What it is.** Pairwise chance-corrected agreement statistic. κ = (P_observed − P_chance) / (1 − P_chance).

**Strength.** Chance-correction makes the metric comparable across codes with different value distributions. Well-understood in the literature.

**Weakness.** Only pairwise — for N coders ≥ 3, must be computed as N(N−1)/2 pairs and averaged (which has issues). Sensitive to value distribution under "the kappa paradox": high agreement can produce low κ when values are very unbalanced.

**When to report.** For pairwise comparisons (most common case: 2 coders). Per-code (flat) or per-variable (scheme). Pooled κ is reported but should not be the headline metric.

**Confidence interval.** κ is now reported with a **percentile bootstrap CI** (unit resampling, same iteration count and seed as α; default 1000). A point κ without a CI is as incomplete as a point α without one — the same small-sample caution applies. Degenerate resamples (a coder constant after resampling) are skipped. For **N ≥ 3 coders** the per-pair κs are the primary presentation (the per-pair CIs are in `kappa_pairs_ci`); the averaged `kappa_mean` is kept as a supplementary summary only, because averaging masks a single divergent coder. The headline multi-rater metric remains α.

**Default thresholds (Landis & Koch 1977).**

| κ | Interpretation | When acceptable |
|---|---|---|
| < 0.00 | poor (worse than chance) | never |
| 0.00–0.20 | slight | only for highly exploratory work |
| 0.21–0.40 | fair | exploratory |
| 0.41–0.60 | moderate | preliminary publication |
| 0.61–0.80 | substantial | most applied work (Hruschka et al. 2004 floor) |
| 0.81–1.00 | almost perfect | policy / high-stakes |

These bands are *conventions*, not laws. O'Connor & Joffe (2020, p. 9) recommend pre-registered, study-specific thresholds over post-hoc band lookup. Where the user has pre-registered, the report uses their thresholds; the bands are surfaced as background reference only.

## Gwet's AC1 / AC2 and PABAK (kappa-paradox remedies)

**What they are.** Alternative chance-corrected agreement coefficients that are robust to the **kappa paradox** — the well-documented failure (Feinstein & Cicchetti 1990; Cicchetti & Feinstein 1990) where, under skewed marginals, observed agreement is very high but κ collapses toward zero because κ's expected-agreement term is inflated by the skew. This is the *normal* condition for rare codes (the same 5%-prevalence case that inflates percent agreement deflates κ).

- **Gwet's AC1** replaces κ's marginal-product chance term with a more stable estimate; empirically far less prevalence- and bias-sensitive (Wongpakaran et al. 2013; Zapf et al. 2016). **AC2** is its weighted (ordinal/interval) generalization.
- **PABAK** (prevalence-adjusted bias-adjusted κ; Byrt, Bishop & Carlin 1993) = `2·p_o − 1` for the unweighted 2-rater nominal case, reported here as the Brennan-Prediger coefficient.

**How to read them.** Apply the **same Landis & Koch bands** as for κ (they are chance-corrected on the same −1…1 scale). The script reports AC1/AC2 with an **analytic** CI (Gwet's standard error — no bootstrap needed); apply the same CI-lower-bound reliability rule used for α.

**Anti-pattern to avoid.** AC1/PABAK are **reported alongside κ, never instead of it** (Gwet 2014, Ch. 6; O'Connor & Joffe 2020, p. 5 on false precision). Cherry-picking the most favorable coefficient post-hoc is exactly the misuse the suite guards against. The *diagnostic* value is the **gap**: high percent agreement + high AC1 + low κ is the signature of base-rate skew, not poor coding — the code is reliable but rare.

**Kappa-paradox auto-detector.** The script sets `paradox_flag = true` and a `notes` string when `percent_agreement ≥ 0.85` and `kappa_mean < 0.40` (and, when AC1 is available, also when `ac1 − kappa_mean ≥ 0.30` at high agreement). These thresholds are *conventions* (percent-agreement 0.85 ≈ Miles & Huberman's 0.80 floor with margin; κ 0.40 = the Landis & Koch fair/moderate boundary), surfaced as such — not hard science. When the flag fires, read AC1/PABAK before concluding the code is unreliable.

**When to use which weighting.** AC1 (`identity` weights) for nominal codes/variables; AC2 (`ordinal` weights) for ordinal scheme variables. The script picks automatically from the variable's declared type. AC1/PABAK are computed by default; pass `--no-include-ac1` to skip them.

## Krippendorff's α

**What it is.** Generalized agreement statistic that supports N ≥ 2 coders, missing values, and different data levels (nominal, ordinal, interval, ratio). α = 1 − D_observed / D_expected, where D is a coincidence-based disagreement measure.

**Strength.** The general-purpose default. Handles all the cases κ can't (3+ coders, missing units, ordinal data). Per-code α and pooled α both meaningful. Established mathematical reference (Krippendorff 2011).

**Weakness.** Less intuitive than κ. Bootstrap CI essential because α point estimates on small N are misleading. Computation is non-trivial; use the `krippendorff` Python package, do not implement by hand.

**When to report.** Headline metric in nearly all cases. Per-code (flat) or per-variable (scheme), plus pooled. With bootstrap 95% CI (default 1000 resamples).

**Thresholds (Krippendorff 2019, *Content Analysis*, Ch. 12).**

| α | Interpretation |
|---|---|
| < 0.667 | "data of doubtful reliability" |
| 0.667 ≤ α < 0.80 | "drawing tentative conclusions" |
| ≥ 0.80 | "drawing conclusions where bold inferences are warranted" |

Stricter than κ's "substantial" threshold (0.61) but corresponds well to "substantial" + "almost perfect" combined.

**Data level for α.** Default `nominal` for both flat codes and scheme categorical variables. For scheme variables with explicit ordering (the variable's `Values` subsection enumerates them in order, e.g., low → mid → high), use `ordinal` — disagreements between adjacent values count less than disagreements across the range.

The skill reads each variable's value enumeration from the codebook and defaults to `ordinal` if the variable's frontmatter specifies `type: ordinal`, else `nominal`. User can override per-variable.

## Bootstrap confidence intervals

α point estimates on small N (typical pilot sizes: 25–50 units) have wide uncertainty. Reporting α = 0.78 on N = 30 is incomplete without the CI; the true value could plausibly be anywhere from 0.60 to 0.90.

The script computes 95% CI via bootstrap (default 1000 resamples; user can override). For each code/variable, the report includes:

- α point estimate
- 95% CI (lower, upper)
- n_units
- n_coders

A code is "reliable" only if the lower bound of the CI is above the threshold. Reporting α = 0.78 [0.45, 0.92] with a threshold of 0.667 is *not* a reliable code — the lower bound is well below threshold. This catches small-sample over-confident claims that point estimates alone hide.

**Resampling scheme (caveat).** The bootstrap resamples *units* (columns) with replacement — the standard, widely-used approximation, applied consistently across α, κ, and lenient α. Krippendorff's own coincidence-based bootstrap (2019, Ch. 12; Hayes & Krippendorff 2007) resamples coincidences rather than whole units and is theoretically preferred; it can differ marginally from unit-resampling when missingness is very uneven across coders. For pilot-scale N (25–50) this approximation is acceptable (Zapf et al. 2016); the `krippendorff` package does not expose the coincidence-based scheme.

## When IRR is appropriate at all

From O'Connor & Joffe (2020), whose practical guidance *defends* ICR while flagging where it does not fit:

**IRR is appropriate when:**
- Codebook is conceptual / applied / replicable.
- Data is moderately large and split across coders.
- Cross-cultural or cross-linguistic — reliability across perspectives matters.
- Multi-disciplinary audience needs a quality signal.
- Content analysis / thematic analysis with manifest features.
- LLM is one of the coders.

**IRR may be less appropriate when:**
- Pure interpretive / constructivist analysis where reliability is theoretically uninteresting (Stenbacka 2001; Braun & Clarke 2013 positions cited in O'Connor & Joffe p. 4).
- Codebook is intentionally provisional and changing rapidly.
- The "second coder" is a co-author who collaborated on every coding decision — agreement here measures nothing.

**The skill always computes the metrics** — the user decides whether to report them. Surfacing this in the report's framing prevents misuse.

## Pre-registration

For publication-bound work, threshold pre-registration is increasingly expected (Open Science framing). The skill accepts pre-registered thresholds per code/variable as input. Where pre-registered, the report cites the pre-registration date and source. Where not pre-registered, the report explicitly notes "Thresholds applied post-hoc per Landis & Koch convention — for publication, consider pre-registering thresholds in advance of coding."

## Multiple comparisons

When N coders ≥ 3 and the report includes pairwise κs for all N(N−1)/2 pairs, the multiple-comparisons issue arises if any individual κ is treated as a hypothesis test. For descriptive reliability reporting (the default in qualitative work), this is not a concern — but the report flags it briefly when N ≥ 4 to remind the user.

## Pooled vs per-code

**Always per-code/per-variable. Pooled as supplementary.** Pooled metrics hide which codes are reliable and which are not. O'Connor & Joffe (2020, p. 9): *"codes with poor reliability can be 'hidden' or cancelled out by codes that perform very well."* Hruschka et al. (2004, p. 327): *"code-specific kappa should be included because it may be very different from the summary measure."*

The report's structure puts per-code in the headline section and pooled in the appendix.

## Missing data

Krippendorff's α handles missing data by construction. The skill computes α on the union of all coders' units, treating any (coder, unit) pair where the coder did not assign a value as missing.

The report includes missing-data rates per code/variable. High missing-data rates (>20%) on a specific code signal either coder fatigue / drop-off or an under-defined code (coders skipped because they couldn't decide); surface for analyst attention.

## Edge cases the script handles

- **All-same code distribution** — if every unit has the same value for a code, κ and α are undefined (no variance). Report N/A with explanation.
- **Single coder** — reject input; IRR requires ≥2.
- **Non-overlapping `unit_id` sets** — compute on the overlap, report the coverage percentage. If overlap < 30% of either coder's total, surface as a warning (low confidence in the reported metric).
- **Inconsistent value enumeration** — coder used a value not in the codebook's enumeration. Surface as a data-quality issue; do not silently coerce.
- **Secondary-code presence in one CSV but not another** — handled per `per-codebook-type.md` (only the primary is compared if one side lacks secondaries; flag the asymmetry).
