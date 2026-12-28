"""Compute saturation against real codings.

Two of the typed stopping rules in ``STUDY-RECORD-CONTRACT.md`` §8.4 are
arithmetic and can therefore be checked rather than asserted:

* ``guest_base_run_threshold`` — Guest, Namey & Chen's base size / run length /
  new-information threshold, where **% new = new themes in the run ÷ unique themes
  in the base set**.
* ``francis_initial_plus_stopping`` — Francis et al.'s initial analysis sample plus
  a stopping criterion of *k* consecutive units contributing nothing new.

The rest (``information_power``, ``conceptual_depth``, ``theoretical_saturation``,
``situated_interpretive_judgement``, ``resource_constraint``) are judgements, and
this program says so rather than manufacturing a number for them.

Two things it will not do, because doing them would be misleading:

* It will not treat *a code appearing again* as evidence that a **category** has
  properties. Theoretical saturation is about conceptual depth, not repetition, and
  reaching it quickly is a warning sign rather than a result.
* It will not guess collection order. Order is the whole of this computation, and
  the program states the assumption it made in every payload it prints.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import yaml

SUPPORTED_SCHEMA_VERSIONS = {1}

#: Rules this program can compute. Everything else is a judgement.
COMPUTABLE_RULES = ("guest_base_run_threshold", "francis_initial_plus_stopping")

JUDGEMENT_RULES = (
    "information_power",
    "conceptual_depth",
    "theoretical_saturation",
    "situated_interpretive_judgement",
    "resource_constraint",
    "inclusion_criteria_satisfied",
    "enriching_answer",
    "hennink_range",
    "other",
)

#: Columns that are never codes.
RESERVED_COLUMNS = {
    "unit_id",
    "content",
    "unit_focus",
    "rationale",
    "anchors",
    "flagged_for_review",
    "flag_reason",
    "coder_id",
    "codebook_version",
    "model",
    "mode",
    "timestamp",
    "confidence",
    "rationale_per_code",
    "anchor_quotes_per_code",
    "confidence_per_code",
    "cross_checks_applied",
    "coder_notes",
}


class SaturationError(Exception):
    """A clean, explained failure — never a traceback at the user."""


# --- codebook ------------------------------------------------------------------


@dataclass
class Codebook:
    name: str
    version: str
    type: str  # flat | scheme
    entries: list[str]
    aliases: dict[str, str]
    schema_version: int
    epistemology: str


def parse_codebook(path: Path) -> Codebook:
    """Parse the suite's canonical codebook (SHARED-CONTRACT.md §7, schemas.md)."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not match:
        raise SaturationError(f"codebook {path} has no YAML frontmatter")
    frontmatter = yaml.safe_load(match.group(1)) or {}
    body = match.group(2)

    raw_version = frontmatter.get("schema_version", 1)
    try:
        schema_version = int(raw_version)
    except (TypeError, ValueError):
        raise SaturationError(f"codebook {path} has a non-integer schema_version: {raw_version!r}")
    if schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        supported = ", ".join(str(v) for v in sorted(SUPPORTED_SCHEMA_VERSIONS))
        raise SaturationError(
            f"unsupported schema_version: {schema_version} (this tool supports {{{supported}}}). "
            "The codebook's structural schema is newer than this skill."
        )

    cb_type = frontmatter.get("type", "flat")
    marker = "Variable type" if cb_type == "scheme" else "Brief definition"
    entries: list[str] = []
    for name in (n.strip() for n in re.findall(r"^## ([^\n]+)$", body, re.MULTILINE)):
        section = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", body, re.DOTALL | re.MULTILINE)
        if section and re.search(rf"\*\*{re.escape(marker)}\.\*\*", section.group(1)):
            entries.append(name)

    aliases = frontmatter.get("aliases") or {}
    return Codebook(
        name=str(frontmatter.get("name", path.stem)),
        version=str(frontmatter.get("version", "unknown")),
        type=cb_type,
        entries=entries,
        aliases={str(k): str(v) for k, v in aliases.items()} if isinstance(aliases, dict) else {},
        schema_version=schema_version,
        epistemology=str(frontmatter.get("epistemology", "pragmatic")),
    )


# --- codings -------------------------------------------------------------------


@dataclass
class CollectionUnit:
    """One unit of *collection* — usually an interview, not a meaning unit."""

    key: str
    rows: int
    themes: set[str] = field(default_factory=set)


def _truthy(value: str) -> bool:
    return value.strip() not in ("", "0", "0.0", "false", "False", "no", "NA", "N/A", "null", "None")


def _themes_in_row(row: dict[str, str], columns: dict[str, str], cb_type: str) -> set[str]:
    """The themes a row evidences.

    For a ``flat`` codebook a theme is an applied code; for a ``scheme`` codebook it
    is a (variable, value) pair, since a variable is always present and it is the
    *value* that is new. Secondary codes split on the comma, per the shared CSV
    contract.
    """
    out: set[str] = set()
    for canonical, column in columns.items():
        raw = (row.get(column) or "").strip()
        if not _truthy(raw):
            continue
        if cb_type == "scheme":
            for part in (p.strip() for p in raw.split(",")):
                if part:
                    out.add(f"{canonical}={part}")
        else:
            out.add(canonical)
    return out


def load_units(
    path: Path,
    codebook: Codebook | None,
    *,
    group_by: str | None,
    order_by: str | None,
) -> tuple[list[CollectionUnit], dict[str, str], list[str]]:
    warnings: list[str] = []
    try:
        with path.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
    except OSError as exc:
        raise SaturationError(f"cannot read {path}: {exc}") from exc
    if not rows:
        raise SaturationError(f"{path} has no data rows")

    header = list(rows[0].keys())

    if codebook and codebook.entries:
        columns = {name: codebook.aliases.get(name, name) for name in codebook.entries}
        absent = [n for n, c in columns.items() if c not in header]
        if absent:
            warnings.append(
                f"{len(absent)} codebook entries have no column in the codings and are treated as never "
                f"applied: {', '.join(absent[:8])}" + ("…" if len(absent) > 8 else "")
            )
        columns = {n: c for n, c in columns.items() if c in header}
        cb_type = codebook.type
    else:
        # Without a codebook every non-reserved column is a candidate code — but the
        # columns naming the grouping and the ordering are structure, not content,
        # and counting them as themes would put a spurious theme in every unit.
        structural = {c for c in (group_by, order_by) if c}
        columns = {
            c: c
            for c in header
            if c not in RESERVED_COLUMNS and c not in structural and not c.endswith("_conf")
        }
        cb_type = "flat"
        warnings.append(
            "no codebook supplied, so every non-reserved column was treated as a flat code. Pass "
            "--codebook to use the codebook's own entry list, its type, and its aliases."
        )
    if not columns:
        raise SaturationError("no code columns found — check the codings CSV against the codebook")

    if order_by:
        if order_by not in header:
            raise SaturationError(f"--order-by column {order_by!r} is not in the codings CSV")
        rows.sort(key=lambda r: (r.get(order_by) or ""))

    if group_by and group_by not in header:
        raise SaturationError(f"--group-by column {group_by!r} is not in the codings CSV")

    units: list[CollectionUnit] = []
    index: dict[str, CollectionUnit] = {}
    for i, row in enumerate(rows):
        key = (row.get(group_by) or "").strip() if group_by else (row.get("unit_id") or f"row{i + 1}")
        if group_by and not key:
            key = f"(ungrouped row {i + 1})"
        unit = index.get(key)
        if unit is None:
            unit = CollectionUnit(key=key, rows=0)
            index[key] = unit
            units.append(unit)
        unit.rows += 1
        unit.themes |= _themes_in_row(row, columns, cb_type)

    if not group_by:
        warnings.append(
            "each CSV row was treated as one unit of collection. If the rows are meaning units within "
            "interviews, pass --group-by <source id column> — otherwise a single rich interview counts "
            "as many units and saturation will appear to arrive far too early."
        )
    return units, columns, warnings


# --- accumulation and rules ----------------------------------------------------


@dataclass
class Step:
    position: int
    unit: str
    rows: int
    new_themes: list[str]
    n_new: int
    cumulative: int


def accumulate(units: list[CollectionUnit]) -> list[Step]:
    seen: set[str] = set()
    steps: list[Step] = []
    for i, unit in enumerate(units, start=1):
        new = sorted(unit.themes - seen)
        seen |= unit.themes
        steps.append(Step(i, unit.key, unit.rows, new, len(new), len(seen)))
    return steps


def guest(steps: list[Step], base_size: int, run_length: int, threshold: float) -> dict:
    """Guest, Namey & Chen: % new = new themes in the run ÷ unique themes in the base set."""
    n = len(steps)
    if n < base_size + run_length:
        return {
            "computed": False,
            "reason": (
                f"{n} units is fewer than base_size + run_length ({base_size} + {run_length}). The "
                "criterion cannot be evaluated yet; that is a statement about the data, not a failure."
            ),
        }

    base_themes = steps[base_size - 1].cumulative
    if base_themes == 0:
        return {"computed": False, "reason": "the base set contains no themes, so % new is undefined"}

    runs = []
    reached_at = None
    for start in range(base_size, n - run_length + 1):
        window = steps[start : start + run_length]
        n_new = sum(s.n_new for s in window)
        pct = n_new / base_themes
        entry = {
            "run_start_position": window[0].position,
            "run_end_position": window[-1].position,
            "units": [s.unit for s in window],
            "new_themes": n_new,
            "pct_new": round(pct, 4),
            "meets_threshold": pct <= threshold,
        }
        runs.append(entry)
        if reached_at is None and pct <= threshold:
            reached_at = entry

    return {
        "computed": True,
        "base_size": base_size,
        "run_length": run_length,
        "threshold": threshold,
        "base_set_themes": base_themes,
        "runs": runs,
        "reached": reached_at is not None,
        "reached_at_position": reached_at["run_end_position"] if reached_at else None,
        "reported_as": (
            f"{reached_at['run_start_position'] - 1}+{run_length}" if reached_at else None
        ),
    }


def francis(steps: list[Step], initial_sample: int, stopping_n: int) -> dict:
    """Francis et al.: an initial analysis sample, then k consecutive units adding nothing."""
    n = len(steps)
    if n < initial_sample + stopping_n:
        return {
            "computed": False,
            "reason": (
                f"{n} units is fewer than the initial analysis sample plus the stopping criterion "
                f"({initial_sample} + {stopping_n})."
            ),
        }

    reached_at = None
    for start in range(initial_sample, n - stopping_n + 1):
        window = steps[start : start + stopping_n]
        if all(s.n_new == 0 for s in window):
            reached_at = window[-1].position
            break

    return {
        "computed": True,
        "initial_analysis_sample": initial_sample,
        "stopping_criterion_n": stopping_n,
        "themes_after_initial_sample": steps[initial_sample - 1].cumulative,
        "reached": reached_at is not None,
        "reached_at_position": reached_at,
        "note": (
            "Francis et al. also require the stratification factors to be pre-specified: without them, "
            "spurious early saturation can be achieved through spurious homogeneity of the sample. That "
            "is a design fact this program cannot check."
        ),
    }


# --- output --------------------------------------------------------------------


def write_per_unit_csv(steps: list[Step], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["position", "unit", "rows", "n_new_themes", "cumulative_themes", "new_themes"])
        for step in steps:
            writer.writerow(
                [step.position, step.unit, step.rows, step.n_new, step.cumulative, "; ".join(step.new_themes)]
            )


def build_payload(
    *,
    codings: Path,
    codebook: Codebook | None,
    steps: list[Step],
    columns: dict[str, str],
    rule: str,
    results: dict,
    warnings: list[str],
    group_by: str | None,
    order_by: str | None,
) -> dict:
    never_applied = sorted(set(columns) - {t.split("=")[0] for s in steps for t in s.new_themes})
    return {
        "codings": str(codings),
        "codebook": (
            {
                "name": codebook.name,
                "version": codebook.version,
                "type": codebook.type,
                "epistemology": codebook.epistemology,
                "entries": len(codebook.entries),
            }
            if codebook
            else None
        ),
        "order": {
            "assumed": "CSV row order" if not order_by else f"sorted by `{order_by}`",
            "grouped_by": group_by,
            "caveat": (
                "Order is the whole of this computation. If the CSV is not in collection order, every "
                "number below is meaningless."
            ),
        },
        "units": len(steps),
        "total_themes": steps[-1].cumulative if steps else 0,
        "never_applied": never_applied,
        "accumulation": [asdict(s) for s in steps],
        "rule": rule,
        "result": results,
        "warnings": warnings,
        "computed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "interpretation_note": (
            "A number is not a warrant. Saturation is a claim about the unobserved; a code recurring is "
            "not the same as a category acquiring properties; and under a reflexive frame the whole "
            "construct may be inappropriate. Report this alongside the reasoning, never instead of it."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="compute-saturation",
        description="Assess a declared stopping rule against real codings.",
    )
    parser.add_argument("--codings", required=True, type=Path)
    parser.add_argument("--codebook", type=Path)
    parser.add_argument("--rule", default="guest_base_run_threshold", choices=COMPUTABLE_RULES + JUDGEMENT_RULES)
    parser.add_argument("--base-size", type=int, default=4, help="Guest: units in the denominator set")
    parser.add_argument("--run-length", type=int, default=2, help="Guest: sliding window width")
    parser.add_argument("--threshold", type=float, default=0.05, help="Guest: new-information threshold")
    parser.add_argument("--initial-sample", type=int, default=10, help="Francis: initial analysis sample")
    parser.add_argument("--stopping-n", type=int, default=3, help="Francis: consecutive units adding nothing")
    parser.add_argument("--group-by", help="column identifying the unit of COLLECTION (e.g. interview id)")
    parser.add_argument("--order-by", help="column to sort by; default is CSV row order")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args(argv)

    try:
        if args.rule in JUDGEMENT_RULES:
            json.dump(
                {
                    "rule": args.rule,
                    "computed": False,
                    "reason": (
                        f"`{args.rule}` is a judgement, not an arithmetic criterion. This program does not "
                        "manufacture a number for it. Use the accumulation table as evidence and let the "
                        "researcher reason against their declared criteria."
                    ),
                    "computable_rules": list(COMPUTABLE_RULES),
                },
                sys.stdout,
                indent=2,
            )
            sys.stdout.write("\n")
            return 0

        codebook = parse_codebook(args.codebook) if args.codebook else None
        units, columns, warnings = load_units(
            args.codings, codebook, group_by=args.group_by, order_by=args.order_by
        )
        steps = accumulate(units)

        if args.rule == "guest_base_run_threshold":
            results = guest(steps, args.base_size, args.run_length, args.threshold)
        else:
            results = francis(steps, args.initial_sample, args.stopping_n)

        payload = build_payload(
            codings=args.codings,
            codebook=codebook,
            steps=steps,
            columns=columns,
            rule=args.rule,
            results=results,
            warnings=warnings,
            group_by=args.group_by,
            order_by=args.order_by,
        )

        if args.output_dir:
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
            csv_path = args.output_dir / f"saturation-assess-{stamp}-accumulation.csv"
            write_per_unit_csv(steps, csv_path)
            payload["per_unit_csv_path"] = str(csv_path)

        json.dump(payload, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        return 0 if results.get("computed") else 1

    except SaturationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
