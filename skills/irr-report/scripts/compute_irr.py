"""Compute inter-rater reliability metrics from qualitative coding CSVs.

Reads 2+ coder CSVs in the canonical codebook-apply schema plus the codebook
Markdown file, and emits per-code/per-variable reliability metrics (percent
agreement, Cohen's kappa with bootstrap CI, Krippendorff's alpha with bootstrap
CI, and optionally Gwet's AC1/AC2 + PABAK) as JSON to stdout and as a per-code
CSV to the output directory.

Designed to be invoked by the irr-report skill. The skill parses the JSON
output and composes the human-readable markdown report.

Canonical cross-skill definitions (CSV schema, provenance, schema versioning):
see ../references/SHARED-CONTRACT.md. This script supports codebook ``schema_version``
in SUPPORTED_SCHEMA_VERSIONS and fails loudly on anything else.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import re
import sys
import warnings
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable

import krippendorff
import numpy as np
import pandas as pd
import yaml
from sklearn.metrics import cohen_kappa_score

# Structural-contract versions this script can parse (SHARED-CONTRACT.md §7).
SUPPORTED_SCHEMA_VERSIONS = {1}

# Kappa-paradox detector thresholds (conventions; see references/metrics.md).
PARADOX_PA_MIN = 0.85
PARADOX_KAPPA_MAX = 0.40
PARADOX_AC1_GAP = 0.30
# Rare-code flag: applied to fewer than this fraction of units.
RARE_CODE_MAX_PREVALENCE = 0.05


class IRRError(Exception):
    """Clean, user-facing error (printed to stderr; non-zero exit)."""


# --- Codebook parsing -------------------------------------------------------


@dataclass
class Variable:
    """A scheme variable parsed from the codebook body."""

    name: str
    type: str  # "binary" | "ordinal" | "categorical"
    values: list[str]
    secondary_allowed: bool


@dataclass
class Codebook:
    name: str
    version: str
    type: str  # "flat" | "scheme"
    language: str
    units: list[str]  # codes (flat) or variable names (scheme)
    variables: dict[str, Variable]  # for scheme; empty for flat
    secondary_policy: bool
    aliases: dict[str, str]  # canonical_name → csv_column_name (if differs)
    schema_version: int = 1
    epistemology: str = "pragmatic"


def parse_codebook(path: Path) -> Codebook:
    text = path.read_text(encoding="utf-8")
    fm_match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not fm_match:
        raise IRRError(f"Codebook {path} has no YAML frontmatter")
    frontmatter = yaml.safe_load(fm_match.group(1)) or {}
    body = fm_match.group(2)

    # Schema-version gate (SHARED-CONTRACT.md §7). Missing field => 1 for
    # backward compatibility with codebooks written before the field existed.
    raw_schema_version = frontmatter.get("schema_version", 1)
    try:
        schema_version = int(raw_schema_version)
    except (TypeError, ValueError):
        raise IRRError(
            f"Codebook {path} has a non-integer schema_version: "
            f"{raw_schema_version!r}"
        )
    if schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        supported = ", ".join(str(v) for v in sorted(SUPPORTED_SCHEMA_VERSIONS))
        raise IRRError(
            f"Unsupported schema_version: {schema_version} (this tool supports "
            f"{{{supported}}}). The codebook's structural schema is newer than "
            f"this skill; update the skill or export to schema_version 1."
        )

    cb_type = frontmatter.get("type", "flat")
    raw_entries = re.findall(r"^## ([^\n]+)$", body, re.MULTILINE)

    variables: dict[str, Variable] = {}
    entries: list[str] = []
    for name in (e.strip() for e in raw_entries):
        section_match = re.search(
            rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)",
            body,
            re.DOTALL | re.MULTILINE,
        )
        section = section_match.group(1) if section_match else ""
        if cb_type == "scheme":
            # An entry is a variable iff it has a "Variable type." subsection.
            # Skips structural sections (Cross-checks, Secondary codes,
            # Closing notes, Inclusion criteria, Multi-unit texts, etc.).
            vtype_raw = _extract_field(section, "Variable type")
            if vtype_raw is None:
                continue
            vtype = vtype_raw.split("|")[0].strip().lower() or "categorical"
            values = _extract_values(section)
            variables[name] = Variable(
                name=name,
                type=vtype,
                values=values,
                secondary_allowed=True,
            )
            entries.append(name)
        else:
            # flat: an entry is a code iff it has a "Brief definition." subsection.
            if _extract_field(section, "Brief definition") is None:
                continue
            entries.append(name)

    secondary_policy = (
        re.search(r"^## Secondary codes and reconciliation", body, re.MULTILINE)
        is not None
    )

    aliases = frontmatter.get("aliases") or {}
    if not isinstance(aliases, dict):
        aliases = {}
    return Codebook(
        name=str(frontmatter.get("name", path.stem)),
        version=str(frontmatter.get("version", "unknown")),
        type=cb_type,
        language=str(frontmatter.get("language", "en")),
        units=entries,
        variables=variables,
        secondary_policy=secondary_policy,
        aliases={str(k): str(v) for k, v in aliases.items()},
        schema_version=schema_version,
        epistemology=str(frontmatter.get("epistemology", "pragmatic")),
    )


def _extract_field(section: str, field_name: str) -> str | None:
    match = re.search(rf"\*\*{re.escape(field_name)}\.\*\*\s*([^\n]+)", section)
    return match.group(1).strip() if match else None


def _extract_values(section: str) -> list[str]:
    """Pull the value labels out of the Values subsection (best-effort)."""
    values_match = re.search(
        r"\*\*Values\.\*\*\s*\n((?:[-*]\s.+\n?)+)",
        section,
    )
    if not values_match:
        return []
    block = values_match.group(1)
    labels: list[str] = []
    for line in block.splitlines():
        m = re.match(r"^[-*]\s*[`']?([^`'\s,()]+)[`']?", line.strip())
        if m:
            labels.append(m.group(1))
    return labels


# --- Codings loading --------------------------------------------------------


def load_codings(csv_paths: list[Path]) -> dict[str, pd.DataFrame]:
    dfs: dict[str, pd.DataFrame] = {}
    for path in csv_paths:
        df = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])
        coder = _resolve_coder_id(df, path)
        dfs[coder] = df
    return dfs


def _resolve_coder_id(df: pd.DataFrame, path: Path) -> str:
    if "coder_id" in df.columns and df["coder_id"].notna().any():
        unique = df["coder_id"].dropna().unique()
        if len(unique) == 1:
            return str(unique[0])
        return f"{path.stem}_multi"
    return path.stem


# --- Metric computation -----------------------------------------------------


@dataclass
class CodeResult:
    metric_unit: str
    n_units: int
    n_coders: int
    percent_agreement: float | None
    kappa_mean: float | None
    kappa_pairs: dict[str, float]
    alpha: float | None
    alpha_ci_lower: float | None
    alpha_ci_upper: float | None
    alpha_level: str
    missing_rate: float
    notes: str = ""
    lenient_alpha: float | None = None
    lenient_alpha_ci_lower: float | None = None
    lenient_alpha_ci_upper: float | None = None
    # --- Additive fields (backward-compatible; see irr-research audit). ---
    kappa_ci_lower: float | None = None
    kappa_ci_upper: float | None = None
    kappa_pairs_ci: dict[str, list] = field(default_factory=dict)
    lenient_alpha_pairs: dict[str, float] = field(default_factory=dict)
    ac1: float | None = None
    ac1_ci_lower: float | None = None
    ac1_ci_upper: float | None = None
    ac1_coefficient_name: str | None = None
    pabak: float | None = None
    pabak_ci_lower: float | None = None
    pabak_ci_upper: float | None = None
    paradox_flag: bool = False
    applied_prevalence: float | None = None
    landis_koch_band: str | None = None


def _percent_agreement(matrix: np.ndarray) -> float | None:
    """Mean pairwise percent agreement, ignoring units with any NaN cell."""
    coders, units = matrix.shape
    if coders < 2 or units == 0:
        return None
    valid_units = ~np.any(pd.isna(matrix), axis=0)
    if not valid_units.any():
        return None
    sub = matrix[:, valid_units]
    agreement_counts = 0
    total = 0
    for i, j in itertools.combinations(range(coders), 2):
        agreement_counts += int(np.sum(sub[i] == sub[j]))
        total += sub.shape[1]
    return agreement_counts / total if total else None


def _pairwise_kappas(
    matrix: np.ndarray,
    coder_ids: list[str],
    bootstrap_iters: int = 0,
    seed: int = 42,
) -> tuple[dict[str, float], float | None, dict[str, list]]:
    """Pairwise Cohen's kappa with optional percentile bootstrap CI per pair.

    Returns (kappa_pairs, mean_kappa, kappa_pairs_ci). When bootstrap_iters is 0
    the CI dict is empty (point estimates only). Resamples units (columns) with
    replacement, preserving the pairing; degenerate resamples are skipped.
    """
    pairs: dict[str, float] = {}
    pairs_ci: dict[str, list] = {}
    values: list[float] = []
    rng = np.random.default_rng(seed)
    for (i, ci), (j, cj) in itertools.combinations(enumerate(coder_ids), 2):
        a, b = matrix[i], matrix[j]
        mask = (~pd.isna(a)) & (~pd.isna(b))
        if mask.sum() < 2:
            continue
        am, bm = a[mask], b[mask]
        try:
            score = _safe_kappa(am, bm)
        except ValueError:
            continue
        # Zero-variance pairs (e.g., both coders constant) yield NaN kappa;
        # report as undefined (N/A) rather than propagating NaN.
        if score is None or np.isnan(score):
            continue
        label = f"{ci}_vs_{cj}"
        pairs[label] = score
        values.append(score)
        if bootstrap_iters > 0:
            lo, hi = _kappa_ci(am, bm, bootstrap_iters, rng)
            if lo is not None:
                pairs_ci[label] = [lo, hi]
    mean = float(np.mean(values)) if values else None
    return pairs, mean, pairs_ci


def _safe_kappa(am: np.ndarray, bm: np.ndarray) -> float | None:
    """Cohen's kappa with sklearn's degenerate-data warnings suppressed.

    sklearn emits a UserWarning (single label) and a RuntimeWarning (0/0 divide)
    on zero-variance inputs; those are expected here and would otherwise pollute
    our intentional stderr diagnostics. Returns float (possibly NaN) or None.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        warnings.simplefilter("ignore", RuntimeWarning)
        return float(cohen_kappa_score(am, bm))


def _kappa_ci(
    am: np.ndarray, bm: np.ndarray, iters: int, rng: np.random.Generator
) -> tuple[float | None, float | None]:
    """Percentile bootstrap CI for Cohen's kappa on already-masked vectors."""
    n = len(am)
    if n < 2:
        return None, None
    samples: list[float] = []
    for _ in range(iters):
        idx = rng.integers(0, n, n)
        ra, rb = am[idx], bm[idx]
        # Both raters constant => kappa undefined; skip the resample.
        if len({str(x) for x in ra}) < 2 and len({str(x) for x in rb}) < 2:
            continue
        try:
            k = _safe_kappa(ra, rb)
        except ValueError:
            continue
        if k is not None and not np.isnan(k):
            samples.append(float(k))
    if not samples:
        return None, None
    return float(np.percentile(samples, 2.5)), float(np.percentile(samples, 97.5))


def _encode_for_alpha(
    matrix: np.ndarray, level: str = "nominal", order: list | None = None
) -> np.ndarray | None:
    """Encode an object matrix to the float array ``krippendorff.alpha`` needs.

    The encoding is level-aware, because the difference function alpha uses
    depends on it (SHARED-CONTRACT §metrics; the ``--alpha-level`` override):

    - ``nominal`` — only equality matters, so map each distinct label to a stable
      insertion-order integer (behaviour unchanged from the original script; alpha
      is invariant to the specific codes).
    - ``ordinal`` — rank order matters, so map each label to its rank. The rank
      comes from the codebook's declared value ``order`` when given, else from a
      numeric sort when every present label parses as a number, else a string
      sort (best effort, and the only case where the order may be wrong).
    - ``interval`` / ``ratio`` — magnitude matters, so map each label to its float
      value. Returns ``None`` when any present label is non-numeric (interval
      alpha is undefined for categorical data — the caller reports N/A rather
      than silently falling back to nominal).

    NaN cells are preserved as np.nan.
    """
    present = [c for c in (_cell_or_none(v) for v in matrix.reshape(-1)) if c is not None]

    if level in {"interval", "ratio"}:
        try:
            floatmap = {p: float(p) for p in set(present)}
        except (TypeError, ValueError):
            return None  # non-numeric data cannot carry an interval/ratio alpha
        return _map_cells(matrix, floatmap)

    if level == "ordinal":
        if order:
            base = [str(o) for o in order]
            ranked = base + [p for p in sorted(set(present)) if p not in base]
        else:
            try:
                ranked = sorted(set(present), key=lambda x: float(x))
            except (TypeError, ValueError):
                ranked = sorted(set(present))
        rankmap = {lab: i for i, lab in enumerate(ranked)}
        return _map_cells(matrix, rankmap)

    # nominal (default): stable insertion-order integer per distinct label.
    unique: dict[object, int] = {}
    for p in present:
        if p not in unique:
            unique[p] = len(unique)
    return _map_cells(matrix, unique)


def _map_cells(matrix: np.ndarray, valuemap: dict) -> np.ndarray:
    """Apply a label→float map cell-wise; NaN for missing / unmapped cells."""
    encoded = np.full(matrix.shape, np.nan, dtype=float)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            key = _cell_or_none(matrix[i, j])
            if key is not None and key in valuemap:
                encoded[i, j] = valuemap[key]
    return encoded


def _alpha_from_encoded(encoded: np.ndarray | None, level: str) -> float | None:
    """Krippendorff's alpha on an already-encoded float array. None if undefined."""
    if encoded is None or encoded.shape[0] < 2 or encoded.shape[1] == 0:
        return None
    try:
        alpha = float(
            krippendorff.alpha(
                reliability_data=encoded, level_of_measurement=level
            )
        )
    except (ValueError, ZeroDivisionError):
        return None
    return None if np.isnan(alpha) else alpha


def _alpha_with_ci(
    matrix: np.ndarray,
    level: str = "nominal",
    bootstrap_iters: int = 1000,
    seed: int = 42,
    order: list | None = None,
) -> tuple[float | None, float | None, float | None]:
    if matrix.shape[0] < 2 or matrix.shape[1] == 0:
        return None, None, None
    encoded = _encode_for_alpha(matrix, level, order)
    alpha = _alpha_from_encoded(encoded, level)
    if alpha is None:
        return None, None, None

    rng = np.random.default_rng(seed)
    n_units = encoded.shape[1]
    samples: list[float] = []
    for _ in range(bootstrap_iters):
        idx = rng.integers(0, n_units, n_units)
        a = _alpha_from_encoded(encoded[:, idx], level)
        if a is not None:
            samples.append(a)
    if not samples:
        return alpha, None, None
    return alpha, float(np.percentile(samples, 2.5)), float(np.percentile(samples, 97.5))


def _ac1_pabak(
    matrix: np.ndarray, ordinal: bool = False, confidence_level: float = 0.95
) -> dict[str, object]:
    """Gwet's AC1/AC2 and Brennan-Prediger (PABAK) via irrCAC.

    ``matrix`` is the internal (coders x units) object array. irrCAC wants a
    subjects x raters DataFrame, so transpose. Returns a dict of the relevant
    coefficients and analytic CIs; all values None when unavailable. Missing
    cells are passed as None (irrCAC handles them natively).
    """
    blank = {
        "ac1": None,
        "ac1_ci_lower": None,
        "ac1_ci_upper": None,
        "ac1_coefficient_name": None,
        "pabak": None,
        "pabak_ci_lower": None,
        "pabak_ci_upper": None,
    }
    try:
        from irrCAC.raw import CAC
    except ImportError:
        return blank

    n_coders, n_units = matrix.shape
    rows = [
        [_cell_or_none(matrix[c, u]) for c in range(n_coders)]
        for u in range(n_units)
    ]
    if not rows:
        return blank
    df = pd.DataFrame(rows, columns=[f"c{i}" for i in range(n_coders)])
    weights = "ordinal" if ordinal else "identity"
    with warnings.catch_warnings():
        # all-same data => divide-by-zero RuntimeWarning + NaN CI bound.
        warnings.simplefilter("ignore", RuntimeWarning)
        try:
            cac = CAC(df, weights=weights, confidence_level=confidence_level)
            g = cac.gwet()["est"]
            b = cac.bp()["est"]
        except (ValueError, ZeroDivisionError, KeyError, IndexError):
            return blank
    g_ci = g.get("confidence_interval") or [None, None]
    b_ci = b.get("confidence_interval") or [None, None]
    return {
        "ac1": _finite(g.get("coefficient_value")),
        "ac1_ci_lower": _finite(g_ci[0]),
        "ac1_ci_upper": _finite(g_ci[1]),
        "ac1_coefficient_name": g.get("coefficient_name"),
        "pabak": _finite(b.get("coefficient_value")),
        "pabak_ci_lower": _finite(b_ci[0]),
        "pabak_ci_upper": _finite(b_ci[1]),
    }


def _cell_or_none(v: object) -> object:
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    s = str(v).strip()
    return None if s == "" or s.lower() in {"nan", "none", "null"} else s


def _finite(x: object) -> float | None:
    try:
        x = float(x)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return None if np.isnan(x) or np.isinf(x) else x


def _landis_koch_band(value: float | None) -> str | None:
    """Landis & Koch (1977) interpretation band for a chance-corrected coefficient.

    Applied to the mean pairwise kappa (the coefficient the bands were defined
    for; see references/REFERENCES.md — Landis & Koch 1977). Returned as a
    machine-stable label so the markdown report and the sidecar CSV agree.
    """
    if value is None:
        return None
    if value < 0.0:
        return "poor"
    if value <= 0.20:
        return "slight"
    if value <= 0.40:
        return "fair"
    if value <= 0.60:
        return "moderate"
    if value <= 0.80:
        return "substantial"
    return "almost perfect"


def _missing_rate(matrix: np.ndarray) -> float:
    if matrix.size == 0:
        return 0.0
    return float(pd.isna(matrix).sum() / matrix.size)


def _present_cells(matrix: np.ndarray) -> list[str]:
    """Non-missing cells, normalized to stripped strings (see _cell_or_none)."""
    return [c for v in matrix.reshape(-1) if (c := _cell_or_none(v)) is not None]


def _applied_prevalence_flat(matrix: np.ndarray) -> float | None:
    """Fraction of non-missing flat cells equal to '1' (code applied)."""
    present = _present_cells(matrix)
    if not present:
        return None
    applied = sum(1 for v in present if v in {"1", "1.0"})
    return applied / len(present)


def _max_class_prevalence(matrix: np.ndarray) -> float | None:
    """Largest single-value share among non-missing cells (skew detector)."""
    present = _present_cells(matrix)
    if not present:
        return None
    return Counter(present).most_common(1)[0][1] / len(present)


def _diagnostic_notes(
    result: CodeResult, rare_share: float | None
) -> tuple[str, bool]:
    """Append rare-code and kappa-paradox notes. Returns (notes, paradox_flag).

    ``rare_share`` is the fraction of cells holding the rare/minority class
    (the applied fraction for flat codes; the non-modal share for scheme
    variables) — small values mean agreement is dominated by one class.
    """
    notes: list[str] = []
    if result.notes:
        notes.append(result.notes)
    paradox = False

    if rare_share is not None and rare_share < RARE_CODE_MAX_PREVALENCE:
        notes.append(
            "rare code; agreement dominated by joint non-application "
            f"(rare/applied class is {rare_share:.1%} of units)"
        )

    pa, k = result.percent_agreement, result.kappa_mean
    if (
        pa is not None
        and k is not None
        and pa >= PARADOX_PA_MIN
        and k < PARADOX_KAPPA_MAX
    ):
        paradox = True
    if (
        not paradox
        and result.ac1 is not None
        and k is not None
        and pa is not None
        and pa >= PARADOX_PA_MIN
        and (result.ac1 - k) >= PARADOX_AC1_GAP
    ):
        paradox = True
    if paradox:
        notes.append(
            "high agreement, low kappa — likely base-rate skew (kappa "
            "paradox); see AC1/PABAK"
        )
    return "; ".join(notes), paradox


def _align_units(
    dfs: dict[str, pd.DataFrame], id_col: str = "unit_id"
) -> tuple[list[str], dict[str, pd.DataFrame], dict[str, dict]]:
    """Align coder frames on unit_id. Returns (overlap, aligned, dup_report).

    Guards empty input/overlap (raises IRRError). Duplicate unit_ids are dropped
    keep-first (unchanged behaviour) but never silently: per-coder counts and ids
    are recorded in dup_report and warned to stderr.
    """
    if not dfs:
        raise IRRError("No coder CSVs supplied; IRR requires at least 2 coders.")
    for coder, df in dfs.items():
        if id_col not in df.columns:
            raise IRRError(
                f"Coder '{coder}' CSV has no '{id_col}' column; cannot align."
            )

    dup_report: dict[str, dict] = {}
    for coder, df in dfs.items():
        dup_mask = df[id_col].duplicated(keep="first")
        if dup_mask.any():
            dup_ids = sorted(set(df.loc[dup_mask, id_col].astype(str)))
            dup_report[coder] = {"count": int(dup_mask.sum()), "ids": dup_ids}
            print(
                f"WARNING: coder '{coder}' has {int(dup_mask.sum())} duplicate "
                f"'{id_col}' row(s) (kept first): {', '.join(dup_ids[:10])}"
                + (" …" if len(dup_ids) > 10 else ""),
                file=sys.stderr,
            )

    id_sets = [set(df[id_col]) for df in dfs.values()]
    overlap = sorted(set.intersection(*id_sets)) if id_sets else []
    if not overlap:
        raise IRRError(
            "No overlapping unit_id values across the supplied coder CSVs; "
            "there is nothing to compare. Check that the coders coded the same "
            "units and that unit_id values match exactly."
        )
    aligned: dict[str, pd.DataFrame] = {}
    for coder, df in dfs.items():
        aligned[coder] = (
            df.drop_duplicates(subset=id_col, keep="first")
            .set_index(id_col)
            .reindex(overlap)
            .reset_index()
        )
    return overlap, aligned, dup_report


def compute_flat(
    codebook: Codebook,
    dfs: dict[str, pd.DataFrame],
    bootstrap_iters: int,
    seed: int,
    include_ac1: bool,
    alpha_level_override: str | None = None,
) -> tuple[list[CodeResult], dict[str, int], dict[str, dict]]:
    overlap, aligned, dup_report = _align_units(dfs)
    coder_ids = list(aligned.keys())
    # Flat codes are binary; nominal by default. --alpha-level overrides per run.
    level = alpha_level_override or "nominal"
    results: list[CodeResult] = []
    for code in codebook.units:
        csv_col = codebook.aliases.get(code, code)
        if not all(csv_col in df.columns for df in aligned.values()):
            results.append(
                _missing_result(code, coder_ids, level, "code missing in at least one CSV")
            )
            continue
        matrix = _build_matrix(aligned, csv_col, _to_str)
        prevalence = _applied_prevalence_flat(matrix)
        results.append(
            _result_for_matrix(
                code, matrix, coder_ids, level,
                applied_prevalence=prevalence, rare_share=prevalence,
                bootstrap_iters=bootstrap_iters, seed=seed,
                include_ac1=include_ac1, ordinal=False,  # flat codes are binary
            )
        )
    coverage = {coder: len(df) for coder, df in dfs.items()}
    coverage["overlap"] = len(overlap)
    return results, coverage, dup_report


def compute_scheme(
    codebook: Codebook,
    dfs: dict[str, pd.DataFrame],
    bootstrap_iters: int,
    seed: int,
    include_ac1: bool,
    alpha_level_override: str | None = None,
) -> tuple[list[CodeResult], dict[str, int], dict[str, dict]]:
    overlap, aligned, dup_report = _align_units(dfs)
    coder_ids = list(aligned.keys())
    results: list[CodeResult] = []
    for var_name in codebook.units:
        variable = codebook.variables.get(var_name)
        # α level: declared variable type by default; --alpha-level overrides it.
        # Gwet AC1/AC2 weighting tracks the *declared* type, not the α override.
        declared_ordinal = variable is not None and variable.type == "ordinal"
        level = alpha_level_override or ("ordinal" if declared_ordinal else "nominal")
        order = variable.values if variable is not None else None
        csv_col = codebook.aliases.get(var_name, var_name)
        if not all(csv_col in df.columns for df in aligned.values()):
            results.append(
                _missing_result(var_name, coder_ids, level, "variable missing in at least one CSV")
            )
            continue
        matrix = _build_matrix(aligned, csv_col, _split_primary)
        lenient = None
        if codebook.secondary_policy:
            lenient = _lenient_alpha(aligned, csv_col, level, bootstrap_iters, seed, order)
        modal = _max_class_prevalence(matrix)
        rare_share = 1.0 - modal if modal is not None else None
        results.append(
            _result_for_matrix(
                var_name, matrix, coder_ids, level,
                applied_prevalence=modal, rare_share=rare_share,
                bootstrap_iters=bootstrap_iters, seed=seed,
                include_ac1=include_ac1, ordinal=declared_ordinal, lenient=lenient, order=order,
            )
        )
    coverage = {coder: len(df) for coder, df in dfs.items()}
    coverage["overlap"] = len(overlap)
    return results, coverage, dup_report


def _build_matrix(aligned: dict[str, pd.DataFrame], csv_col: str, extract) -> np.ndarray:
    """(coders x units) object matrix of one column, via the given cell extractor."""
    return np.array(
        [[extract(df.at[i, csv_col]) for i in df.index] for df in aligned.values()],
        dtype=object,
    )


def _result_for_matrix(
    metric_unit: str,
    matrix: np.ndarray,
    coder_ids: list[str],
    level: str,
    *,
    applied_prevalence: float | None,
    rare_share: float | None,
    bootstrap_iters: int,
    seed: int,
    include_ac1: bool,
    ordinal: bool,
    lenient: tuple | None = None,
    order: list | None = None,
) -> CodeResult:
    """Shared metric pipeline for one code/variable (flat and scheme paths).

    The flat/scheme callers differ only in the cell extractor used to build
    ``matrix``, the alpha ``level`` (and, for ordinal, the declared value
    ``order``), the prevalence notion, and the optional scheme-only ``lenient``
    alpha tuple — everything else is computed here.
    """
    pairs, kmean, pairs_ci = _pairwise_kappas(matrix, coder_ids, bootstrap_iters, seed)
    alpha, lo, hi = _alpha_with_ci(matrix, level, bootstrap_iters, seed, order)
    result = CodeResult(
        metric_unit=metric_unit,
        n_units=matrix.shape[1],
        n_coders=len(coder_ids),
        percent_agreement=_percent_agreement(matrix),
        kappa_mean=kmean,
        kappa_pairs=pairs,
        alpha=alpha,
        alpha_ci_lower=lo,
        alpha_ci_upper=hi,
        alpha_level=level,
        missing_rate=_missing_rate(matrix),
        kappa_pairs_ci=pairs_ci,
        applied_prevalence=applied_prevalence,
    )
    if lenient is not None:
        (
            result.lenient_alpha,
            result.lenient_alpha_ci_lower,
            result.lenient_alpha_ci_upper,
            result.lenient_alpha_pairs,
        ) = lenient
    _attach_kappa_ci(result)
    if include_ac1:
        _attach_ac1(result, matrix, ordinal=ordinal)
    result.notes, result.paradox_flag = _diagnostic_notes(result, rare_share)
    result.landis_koch_band = _landis_koch_band(result.kappa_mean)
    return result


def _missing_result(name: str, coder_ids: list[str], level: str, note: str) -> CodeResult:
    return CodeResult(
        metric_unit=name,
        n_units=0,
        n_coders=len(coder_ids),
        percent_agreement=None,
        kappa_mean=None,
        kappa_pairs={},
        alpha=None,
        alpha_ci_lower=None,
        alpha_ci_upper=None,
        alpha_level=level,
        missing_rate=1.0,
        notes=note,
    )


def _attach_kappa_ci(result: CodeResult) -> None:
    """For 2 coders (single pair) surface its CI as kappa_ci_*; for N>=3 leave
    None (per-pair CIs live in kappa_pairs_ci)."""
    if result.n_coders == 2 and len(result.kappa_pairs_ci) == 1:
        (ci,) = result.kappa_pairs_ci.values()
        result.kappa_ci_lower, result.kappa_ci_upper = ci[0], ci[1]


def _attach_ac1(result: CodeResult, matrix: np.ndarray, ordinal: bool) -> None:
    # _ac1_pabak's keys are exactly the matching CodeResult field names.
    for key, value in _ac1_pabak(matrix, ordinal=ordinal).items():
        setattr(result, key, value)


def _to_str(value: object) -> object:
    cell = _cell_or_none(value)
    return np.nan if cell is None else cell


def _split_primary(value: object) -> object:
    cell = _to_str(value)
    if isinstance(cell, float):
        return cell
    parts = [p.strip() for p in str(cell).split(",") if p.strip()]
    return parts[0] if parts else np.nan


def _value_set(value: object) -> set[str]:
    cell = _to_str(value)
    if isinstance(cell, float):
        return set()
    return {p.strip() for p in str(cell).split(",") if p.strip()}


def _lenient_pair_rows(
    df_i: pd.DataFrame, df_j: pd.DataFrame, var_name: str
) -> tuple[list[object], list[object]]:
    """Build the collapsed 2-row lenient reliability data for one coder pair.

    For each unit: if either coder's primary appears in the other coder's
    primary-or-secondary set, collapse both cells to a shared label (coder i's
    primary). Otherwise keep both primaries distinct. NaN cells preserved.
    """
    row_a: list[object] = []
    row_b: list[object] = []
    n_units = len(df_i)
    for unit_idx in range(n_units):
        prim_a = _split_primary(df_i.at[unit_idx, var_name])
        prim_b = _split_primary(df_j.at[unit_idx, var_name])
        if isinstance(prim_a, float) or isinstance(prim_b, float):
            row_a.append(prim_a)
            row_b.append(prim_b)
            continue
        set_a = _value_set(df_i.at[unit_idx, var_name])
        set_b = _value_set(df_j.at[unit_idx, var_name])
        if prim_a in set_b or prim_b in set_a:
            row_a.append(prim_a)
            row_b.append(prim_a)
        else:
            row_a.append(prim_a)
            row_b.append(prim_b)
    return row_a, row_b


def _lenient_alpha(
    aligned: dict[str, pd.DataFrame],
    var_name: str,
    level: str,
    bootstrap_iters: int,
    seed: int,
    order: list | None = None,
) -> tuple[float | None, float | None, float | None, dict[str, float]]:
    """Lenient-match alpha per Reese et al. (2011).

    For N=2 this is the single-pair lenient alpha (unchanged behaviour). For
    N>=3, lenient matching is asymmetric/non-transitive, so we report the mean
    of the pairwise lenient alphas (and expose per-pair values); the averaged CI
    bootstraps units once and recomputes the averaged-pairwise alpha per
    resample. See ../references/SHARED-CONTRACT.md and the irr-research audit for the
    rationale.
    """
    coder_ids = list(aligned.keys())
    # Encode each pair's collapsed lenient rows once; the bootstrap then only
    # slices columns (the encoding is invariant across resamples).
    pair_encoded: list[np.ndarray] = []
    pair_points: dict[str, float] = {}
    for ci, cj in itertools.combinations(coder_ids, 2):
        row_a, row_b = _lenient_pair_rows(aligned[ci], aligned[cj], var_name)
        encoded = _encode_for_alpha(np.array([row_a, row_b], dtype=object), level, order)
        if encoded is None:  # e.g. interval level requested on non-numeric labels
            continue
        pair_encoded.append(encoded)
        point = _alpha_from_encoded(encoded, level)
        if point is not None:
            pair_points[f"{ci}_vs_{cj}"] = point

    if not pair_points or not pair_encoded:
        return None, None, None, {}

    mean_point = float(np.mean(list(pair_points.values())))

    # Bootstrap units once; recompute averaged-pairwise lenient alpha.
    rng = np.random.default_rng(seed)
    n_units = pair_encoded[0].shape[1]
    samples: list[float] = []
    for _ in range(bootstrap_iters):
        idx = rng.integers(0, n_units, n_units)
        per_pair = [
            a
            for enc in pair_encoded
            if (a := _alpha_from_encoded(enc[:, idx], level)) is not None
        ]
        if per_pair:
            samples.append(float(np.mean(per_pair)))
    if samples:
        lo = float(np.percentile(samples, 2.5))
        hi = float(np.percentile(samples, 97.5))
    else:
        lo = hi = None
    return mean_point, lo, hi, pair_points


# --- Pooled metric ----------------------------------------------------------


def compute_pooled(
    codebook: Codebook,
    dfs: dict[str, pd.DataFrame],
    results: list[CodeResult],
    bootstrap_iters: int,
    seed: int,
) -> dict | None:
    """Pooled ("overall") Krippendorff's alpha across the whole codebook.

    A single reliability figure for the codebook, reported as *supplementary* to
    the per-code/variable results (which remain the headline; O'Connor & Joffe
    2020). Each (unit, code) — for flat — or (unit, variable) — for scheme —
    becomes one item in one big reliability matrix. Scheme values are namespaced
    by variable (``var=value``) so a value shared across variables is not
    conflated. Always nominal, because the pooled label space is heterogeneous.
    The CI bootstraps whole units (blocks of columns), preserving unit-level
    clustering. Returns None when there is nothing poolable.
    """
    try:
        _, aligned, _ = _align_units(dfs)
    except IRRError:
        return None
    coder_ids = list(aligned.keys())
    n_units = len(next(iter(aligned.values())))
    if len(coder_ids) < 2 or n_units == 0:
        return None

    namespace = codebook.type == "scheme"
    extract = _split_primary if namespace else _to_str
    cols = [codebook.aliases.get(u, u) for u in codebook.units]
    cols = [c for c in cols if all(c in df.columns for df in aligned.values())]
    n_codes = len(cols)
    if n_codes == 0:
        return None

    rows: list[list[object]] = []
    for df in aligned.values():
        row: list[object] = []
        for u in range(n_units):
            for col in cols:
                val = extract(df.at[u, col])
                if namespace and not isinstance(val, float):
                    val = f"{col}={val}"
                row.append(val)
        rows.append(row)
    matrix = np.array(rows, dtype=object)

    alpha, lo, hi = _pooled_alpha(matrix, n_units, n_codes, bootstrap_iters, seed)
    kappas = [r.kappa_mean for r in results if r.kappa_mean is not None]
    mean_kappa = float(np.mean(kappas)) if kappas else None
    return {
        "alpha": alpha,
        "alpha_ci_lower": lo,
        "alpha_ci_upper": hi,
        "alpha_level": "nominal",
        "mean_kappa": mean_kappa,
        "landis_koch_band": _landis_koch_band(mean_kappa),
        "n_units": n_units,
        "n_coders": len(coder_ids),
        "n_codes": n_codes,
        "n_items": n_units * n_codes,
        "missing_rate": _missing_rate(matrix),
    }


def _pooled_alpha(
    matrix: np.ndarray, n_units: int, n_codes: int, bootstrap_iters: int, seed: int
) -> tuple[float | None, float | None, float | None]:
    """Nominal alpha on the pooled matrix; CI resamples whole units (column blocks)."""
    encoded = _encode_for_alpha(matrix, "nominal")
    alpha = _alpha_from_encoded(encoded, "nominal")
    if alpha is None:
        return None, None, None
    rng = np.random.default_rng(seed)
    samples: list[float] = []
    for _ in range(bootstrap_iters):
        units = rng.integers(0, n_units, n_units)
        cols = np.concatenate(
            [np.arange(u * n_codes, (u + 1) * n_codes) for u in units]
        )
        a = _alpha_from_encoded(encoded[:, cols], "nominal")
        if a is not None:
            samples.append(a)
    if not samples:
        return alpha, None, None
    return alpha, float(np.percentile(samples, 2.5)), float(np.percentile(samples, 97.5))


# --- Output -----------------------------------------------------------------

PER_CODE_FIELDS = [
    "metric_unit",
    "n_units",
    "n_coders",
    "percent_agreement",
    "kappa_mean",
    "kappa_pairs",
    "kappa_ci_lower",
    "kappa_ci_upper",
    "kappa_pairs_ci",
    "alpha",
    "alpha_ci_lower",
    "alpha_ci_upper",
    "alpha_level",
    "ac1",
    "ac1_ci_lower",
    "ac1_ci_upper",
    "ac1_coefficient_name",
    "pabak",
    "pabak_ci_lower",
    "pabak_ci_upper",
    "missing_rate",
    "applied_prevalence",
    "lenient_alpha",
    "lenient_alpha_ci_lower",
    "lenient_alpha_ci_upper",
    "lenient_alpha_pairs",
    "paradox_flag",
    "landis_koch_band",
    "notes",
]


def write_per_code_csv(
    path: Path, results: list[CodeResult], pooled: dict | None = None
) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=PER_CODE_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for r in results:
            row = asdict(r)
            row["kappa_pairs"] = json.dumps(row["kappa_pairs"])
            row["kappa_pairs_ci"] = json.dumps(row["kappa_pairs_ci"])
            row["lenient_alpha_pairs"] = json.dumps(row["lenient_alpha_pairs"])
            writer.writerow(row)
        if pooled is not None:
            writer.writerow(
                {
                    "metric_unit": "POOLED (all codes/variables)",
                    "n_units": pooled.get("n_units"),
                    "n_coders": pooled.get("n_coders"),
                    "kappa_mean": pooled.get("mean_kappa"),
                    "alpha": pooled.get("alpha"),
                    "alpha_ci_lower": pooled.get("alpha_ci_lower"),
                    "alpha_ci_upper": pooled.get("alpha_ci_upper"),
                    "alpha_level": pooled.get("alpha_level"),
                    "missing_rate": pooled.get("missing_rate"),
                    "landis_koch_band": pooled.get("landis_koch_band"),
                    "notes": (
                        f"pooled across {pooled.get('n_codes')} entries, "
                        f"{pooled.get('n_items')} items — supplementary; "
                        "per-code/variable rows above are the headline"
                    ),
                }
            )


def write_json(payload: dict, fh: Iterable | None = None) -> None:
    if fh is None:
        json.dump(payload, sys.stdout, indent=2, default=_json_default)
        sys.stdout.write("\n")
    else:
        json.dump(payload, fh, indent=2, default=_json_default)


def _json_default(value: object) -> object:
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, set):
        return sorted(value)
    if hasattr(value, "__dict__"):
        return value.__dict__
    raise TypeError(f"Object of type {type(value)} is not JSON serializable")


def _file_hash(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


# --- CLI -------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--codings",
        nargs="+",
        required=True,
        type=Path,
        help="Two or more CSV files from codebook-apply",
    )
    parser.add_argument("--codebook", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("./audit"))
    parser.add_argument(
        "--alpha-level",
        choices=["nominal", "ordinal", "interval", "ratio"],
        default=None,
        help="Override per-run alpha level (default: from codebook frontmatter)",
    )
    parser.add_argument("--bootstrap-iterations", type=int, default=1000)
    parser.add_argument(
        "--strict-only",
        action="store_true",
        help="Skip lenient-match computation even if secondary policy is present",
    )
    parser.add_argument(
        "--include-ac1",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Compute Gwet's AC1/AC2 + PABAK alongside kappa/alpha (default: on)",
    )
    parser.add_argument(
        "--seed", type=int, default=42, help="Random seed for bootstrap"
    )
    args = parser.parse_args(argv)

    if len(args.codings) < 2:
        parser.error("At least 2 coding CSVs are required")

    try:
        return _run(args)
    except IRRError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


def _run(args: argparse.Namespace) -> int:
    args.output_dir.mkdir(parents=True, exist_ok=True)

    codebook = parse_codebook(args.codebook)
    dfs = load_codings(args.codings)

    warnings_emitted: list[str] = []

    # Post-parse sanity check: a codebook that parses to zero codes/variables is
    # almost always a parsing problem, not an empty codebook.
    if len(codebook.units) == 0:
        msg = (
            f"Parsed 0 {'variables' if codebook.type == 'scheme' else 'codes'} "
            f"from codebook '{codebook.name}'. The codebook body may not follow "
            f"the canonical schema (schema_version {codebook.schema_version}); "
            f"check that entries use '## ' headings with the expected "
            f"'**Variable type.**'/'**Brief definition.**' subsections."
        )
        print(f"WARNING: {msg}", file=sys.stderr)
        warnings_emitted.append(msg)

    include_ac1 = args.include_ac1
    if include_ac1:
        try:
            import irrCAC  # noqa: F401
        except ImportError:
            include_ac1 = False
            msg = (
                "--include-ac1 requested but the 'irrCAC' package is not "
                "installed; skipping AC1/PABAK. Install it (pyproject pins "
                "irrCAC==0.4.4) or pass --no-include-ac1."
            )
            print(f"WARNING: {msg}", file=sys.stderr)
            warnings_emitted.append(msg)

    n_coders = len(dfs)

    if codebook.type == "flat":
        results, coverage, dup_report = compute_flat(
            codebook, dfs, args.bootstrap_iterations, args.seed, include_ac1,
            alpha_level_override=args.alpha_level,
        )
    elif codebook.type == "scheme":
        if args.strict_only:
            codebook.secondary_policy = False
        if codebook.secondary_policy and n_coders >= 3:
            msg = (
                f"{n_coders} coders + a secondary-code policy: the N>=3 lenient "
                f"alpha is reported as the mean of pairwise lenient alphas (an "
                f"approximation; per-pair values are in 'lenient_alpha_pairs'). "
                f"See the irr-research audit for the rationale."
            )
            print(f"WARNING: {msg}", file=sys.stderr)
            warnings_emitted.append(msg)
        results, coverage, dup_report = compute_scheme(
            codebook, dfs, args.bootstrap_iterations, args.seed, include_ac1,
            alpha_level_override=args.alpha_level,
        )
    else:
        raise IRRError(f"Unknown codebook type: {codebook.type}")

    pooled = compute_pooled(
        codebook, dfs, results, args.bootstrap_iterations, args.seed
    )

    timestamp = pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H-%M-%SZ")
    csv_path = args.output_dir / f"irr-report-{timestamp}-per-code.csv"
    write_per_code_csv(csv_path, results, pooled)

    payload = {
        "codebook": {
            "name": codebook.name,
            "version": codebook.version,
            "schema_version": codebook.schema_version,
            "type": codebook.type,
            "language": codebook.language,
            "epistemology": codebook.epistemology,
            "secondary_policy": codebook.secondary_policy,
        },
        "inputs": [
            {"path": str(p.resolve()), "sha256": _file_hash(p)}
            for p in args.codings
        ],
        "coverage": coverage,
        "bootstrap_iterations": args.bootstrap_iterations,
        "seed": args.seed,
        "alpha_level_override": args.alpha_level,
        "include_ac1": include_ac1,
        "diagnostics": {
            "schema_version": codebook.schema_version,
            "n_entries_parsed": len(codebook.units),
            "duplicate_unit_ids": dup_report,
            "warnings": warnings_emitted,
        },
        "results": [asdict(r) for r in results],
        "pooled": pooled,
        "per_code_csv_path": str(csv_path.resolve()),
    }
    write_json(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
