"""Tests for compute_irr.py. Run with: uv run --group dev pytest (from scripts/).

Fixtures are written into pytest's tmp_path so the suite is self-contained and
leaves no artifacts in the repo. Covers the Phase 3 bug-fixes and new metrics.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import compute_irr as m

# --- Fixture builders -------------------------------------------------------

FLAT_CODEBOOK = """\
---
name: test-flat
type: flat
schema_version: 1
version: 0.1
language: en
---

## CODE_A

**Brief definition.** First code.

## CODE_B

**Brief definition.** Second code.
"""

SCHEME_CODEBOOK = """\
---
name: test-scheme
type: scheme
schema_version: 1
version: 0.1
language: en
---

## var_one

**Variable type.** categorical

**Values.**
- `P` — primary value P
- `R` — primary value R
- `S` — primary value S

## Secondary codes and reconciliation

**Reconciliation procedure for IRR comparison.**
- Strict match.
- Lenient match.
"""

SCHEME_NO_SECONDARY = SCHEME_CODEBOOK.split("## Secondary codes")[0]

ORDINAL_CODEBOOK = """\
---
name: test-ordinal
type: scheme
schema_version: 1
version: 0.1
language: en
---

## sev

**Variable type.** ordinal

**Values.**
- `1` — low
- `2` — mid
- `3` — high
"""

BAD_SCHEMA_CODEBOOK = FLAT_CODEBOOK.replace("schema_version: 1", "schema_version: 99")


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def _write_csv(path: Path, header: list[str], rows: list[list[str]]) -> Path:
    import csv

    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


def _run_json(tmp_path: Path, codebook: Path, csvs: list[Path], *extra) -> dict:
    """Invoke main() and capture the stdout JSON. Returns the parsed payload."""
    import contextlib
    import io

    argv = [
        "--codebook", str(codebook),
        "--codings", *[str(c) for c in csvs],
        "--output-dir", str(tmp_path / "audit"),
        "--bootstrap-iterations", "50",
        *extra,
    ]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = m.main(argv)
    assert rc == 0, f"expected success, got rc={rc}"
    return json.loads(buf.getvalue())


def _result(payload: dict, name: str) -> dict:
    return next(r for r in payload["results"] if r["metric_unit"] == name)


# --- Tests ------------------------------------------------------------------


def test_two_coder_flat(tmp_path):
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [
        ["u1", "1", "0", "human_a"],
        ["u2", "0", "1", "human_a"],
        ["u3", "1", "1", "human_a"],
        ["u4", "0", "0", "human_a"],
    ])
    b = _write_csv(tmp_path / "b.csv", header, [
        ["u1", "1", "0", "human_b"],
        ["u2", "0", "1", "human_b"],
        ["u3", "1", "0", "human_b"],
        ["u4", "0", "0", "human_b"],
    ])
    payload = _run_json(tmp_path, cb, [a, b])
    assert payload["codebook"]["type"] == "flat"
    assert payload["coverage"]["overlap"] == 4
    res_a = _result(payload, "CODE_A")
    assert res_a["percent_agreement"] == 1.0
    assert res_a["n_coders"] == 2


def test_scheme_with_secondaries_lenient(tmp_path):
    cb = _write(tmp_path / "cb.md", SCHEME_CODEBOOK)
    header = ["unit_id", "var_one", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [
        ["u1", "P", "human_a"],
        ["u2", "R", "human_a"],
        ["u3", "P, R", "human_a"],
        ["u4", "S", "human_a"],
    ])
    b = _write_csv(tmp_path / "b.csv", header, [
        ["u1", "P", "human_b"],
        ["u2", "R", "human_b"],
        ["u3", "R", "human_b"],   # primary R is in A's {P,R} -> lenient match
        ["u4", "S", "human_b"],
    ])
    payload = _run_json(tmp_path, cb, [a, b])
    assert payload["codebook"]["secondary_policy"] is True
    res = _result(payload, "var_one")
    # lenient >= strict alpha because the dual-character unit now agrees.
    assert res["lenient_alpha"] is not None


def test_three_coder(tmp_path):
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    rows = lambda who: [[f"u{i}", str(i % 2), str((i + 1) % 2), who] for i in range(1, 9)]
    a = _write_csv(tmp_path / "a.csv", header, rows("c_a"))
    b = _write_csv(tmp_path / "b.csv", header, rows("c_b"))
    c = _write_csv(tmp_path / "c.csv", header, rows("c_c"))
    payload = _run_json(tmp_path, cb, [a, b, c])
    res = _result(payload, "CODE_A")
    assert res["n_coders"] == 3
    # 3 pairwise kappas stored.
    assert len(res["kappa_pairs"]) == 3
    # N=3 -> single-pair kappa_ci_* not populated; per-pair CIs available.
    assert res["kappa_ci_lower"] is None


def test_empty_overlap_clean_error(tmp_path, capsys):
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [["u1", "1", "0", "a"]])
    b = _write_csv(tmp_path / "b.csv", header, [["x9", "1", "0", "b"]])
    argv = [
        "--codebook", str(cb),
        "--codings", str(a), str(b),
        "--output-dir", str(tmp_path / "audit"),
    ]
    rc = m.main(argv)
    assert rc == 2
    err = capsys.readouterr().err
    assert "No overlapping unit_id" in err


def test_duplicate_unit_id_loud(tmp_path, capsys):
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [
        ["u1", "1", "0", "a"],
        ["u1", "0", "1", "a"],   # duplicate
        ["u2", "1", "1", "a"],
    ])
    b = _write_csv(tmp_path / "b.csv", header, [
        ["u1", "1", "0", "b"],
        ["u2", "1", "1", "b"],
    ])
    payload = _run_json(tmp_path, cb, [a, b])
    err = capsys.readouterr().err
    assert "duplicate" in err.lower()
    dups = payload["diagnostics"]["duplicate_unit_ids"]
    assert dups["a"]["count"] == 1
    assert "u1" in dups["a"]["ids"]


def test_all_same_zero_variance(tmp_path):
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    # CODE_A is 0 for every unit and every coder -> no variance.
    a = _write_csv(tmp_path / "a.csv", header, [[f"u{i}", "0", "1", "a"] for i in range(1, 6)])
    b = _write_csv(tmp_path / "b.csv", header, [[f"u{i}", "0", "1", "b"] for i in range(1, 6)])
    payload = _run_json(tmp_path, cb, [a, b])
    res = _result(payload, "CODE_A")
    assert res["kappa_mean"] is None
    assert res["alpha"] is None


def test_kappa_paradox_flag(tmp_path):
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    # Skewed: CODE_A applied to 1/20 by each coder, disagree on the rare one.
    a_rows = [["u1", "1", "0", "a"]] + [[f"u{i}", "0", "0", "a"] for i in range(2, 21)]
    b_rows = [["u1", "0", "0", "b"]] + [[f"u{i}", "0", "0", "b"] for i in range(2, 20)] + [["u20", "1", "0", "b"]]
    a = _write_csv(tmp_path / "a.csv", header, a_rows)
    b = _write_csv(tmp_path / "b.csv", header, b_rows)
    payload = _run_json(tmp_path, cb, [a, b])
    res = _result(payload, "CODE_A")
    assert res["percent_agreement"] >= 0.85
    assert res["paradox_flag"] is True
    assert "kappa paradox" in res["notes"]
    # AC1 should be high where kappa is depressed.
    assert res["ac1"] is not None and res["ac1"] > 0.8


def test_unsupported_schema_version(tmp_path, capsys):
    cb = _write(tmp_path / "cb.md", BAD_SCHEMA_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [["u1", "1", "0", "a"]])
    b = _write_csv(tmp_path / "b.csv", header, [["u1", "1", "0", "b"]])
    rc = m.main([
        "--codebook", str(cb), "--codings", str(a), str(b),
        "--output-dir", str(tmp_path / "audit"),
    ])
    assert rc == 2
    assert "Unsupported schema_version: 99" in capsys.readouterr().err


def test_no_ac1_flag_skips_ac1(tmp_path):
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [["u1", "1", "0", "a"], ["u2", "0", "1", "a"]])
    b = _write_csv(tmp_path / "b.csv", header, [["u1", "1", "0", "b"], ["u2", "0", "1", "b"]])
    payload = _run_json(tmp_path, cb, [a, b], "--no-include-ac1")
    assert payload["include_ac1"] is False
    res = _result(payload, "CODE_A")
    assert res["ac1"] is None


def test_landis_koch_band(tmp_path):
    # CODE_A is coded identically by both coders -> kappa 1.0 -> "almost perfect".
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [
        ["u1", "1", "0", "a"], ["u2", "0", "1", "a"],
        ["u3", "1", "0", "a"], ["u4", "0", "1", "a"],
    ])
    b = _write_csv(tmp_path / "b.csv", header, [
        ["u1", "1", "1", "b"], ["u2", "0", "1", "b"],
        ["u3", "1", "0", "b"], ["u4", "0", "0", "b"],
    ])
    payload = _run_json(tmp_path, cb, [a, b])
    res_a = _result(payload, "CODE_A")
    assert res_a["kappa_mean"] == 1.0
    assert res_a["landis_koch_band"] == "almost perfect"


def test_pooled_alpha_present(tmp_path):
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [
        ["u1", "1", "0", "a"], ["u2", "0", "1", "a"],
        ["u3", "1", "1", "a"], ["u4", "0", "0", "a"],
    ])
    b = _write_csv(tmp_path / "b.csv", header, [
        ["u1", "1", "0", "b"], ["u2", "0", "1", "b"],
        ["u3", "1", "0", "b"], ["u4", "0", "0", "b"],
    ])
    payload = _run_json(tmp_path, cb, [a, b])
    pooled = payload["pooled"]
    assert pooled is not None
    assert pooled["n_codes"] == 2
    assert pooled["n_items"] == 8  # 4 units x 2 codes
    assert pooled["alpha"] is not None
    assert pooled["alpha_level"] == "nominal"
    # A POOLED summary row is appended to the sidecar CSV.
    csv_text = Path(payload["per_code_csv_path"]).read_text(encoding="utf-8")
    assert "POOLED (all codes/variables)" in csv_text


def test_alpha_level_override_interval_flat(tmp_path):
    # 0/1 flat codes are numeric, so an interval override is computable.
    cb = _write(tmp_path / "cb.md", FLAT_CODEBOOK)
    header = ["unit_id", "CODE_A", "CODE_B", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [
        ["u1", "1", "0", "a"], ["u2", "0", "1", "a"], ["u3", "1", "1", "a"],
    ])
    b = _write_csv(tmp_path / "b.csv", header, [
        ["u1", "1", "0", "b"], ["u2", "0", "1", "b"], ["u3", "0", "1", "b"],
    ])
    payload = _run_json(tmp_path, cb, [a, b], "--alpha-level", "interval")
    assert payload["alpha_level_override"] == "interval"
    res = _result(payload, "CODE_A")
    assert res["alpha_level"] == "interval"
    assert res["alpha"] is not None  # the override is actually applied, not inert


def test_alpha_level_interval_nonnumeric_is_na(tmp_path):
    # Categorical (non-numeric) values cannot carry an interval alpha -> N/A,
    # not a silent fallback to nominal.
    cb = _write(tmp_path / "cb.md", SCHEME_NO_SECONDARY)
    header = ["unit_id", "var_one", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [["u1", "P", "a"], ["u2", "R", "a"], ["u3", "S", "a"]])
    b = _write_csv(tmp_path / "b.csv", header, [["u1", "P", "b"], ["u2", "R", "b"], ["u3", "P", "b"]])
    payload = _run_json(tmp_path, cb, [a, b], "--alpha-level", "interval")
    res = _result(payload, "var_one")
    assert res["alpha_level"] == "interval"
    assert res["alpha"] is None


def test_ordinal_gives_partial_credit(tmp_path):
    # Adjacent-rank disagreements should score higher under ordinal alpha than
    # under a nominal override on the same data (partial credit for near-misses).
    cb = _write(tmp_path / "cb.md", ORDINAL_CODEBOOK)
    header = ["unit_id", "sev", "coder_id"]
    a_rows = [["u1", "1", "a"], ["u2", "2", "a"], ["u3", "3", "a"],
              ["u4", "1", "a"], ["u5", "2", "a"], ["u6", "3", "a"]]
    b_rows = [["u1", "2", "b"], ["u2", "3", "b"], ["u3", "3", "b"],
              ["u4", "1", "b"], ["u5", "2", "b"], ["u6", "2", "b"]]
    a = _write_csv(tmp_path / "a.csv", header, a_rows)
    b = _write_csv(tmp_path / "b.csv", header, b_rows)
    ordinal_payload = _run_json(tmp_path, cb, [a, b])            # default: ordinal
    nominal_payload = _run_json(tmp_path, cb, [a, b], "--alpha-level", "nominal")
    ord_res = _result(ordinal_payload, "sev")
    nom_res = _result(nominal_payload, "sev")
    assert ord_res["alpha_level"] == "ordinal"
    assert nom_res["alpha_level"] == "nominal"
    assert ord_res["alpha"] is not None and nom_res["alpha"] is not None
    assert ord_res["alpha"] > nom_res["alpha"]


def test_zero_entries_parse_warning(tmp_path, capsys):
    # A scheme codebook read as flat-by-default but with no Brief definition.
    cb = _write(tmp_path / "cb.md", """\
---
name: empty
type: flat
schema_version: 1
version: 0.1
language: en
---

## NOT_A_CODE

Some prose without the canonical subsection.
""")
    header = ["unit_id", "coder_id"]
    a = _write_csv(tmp_path / "a.csv", header, [["u1", "a"]])
    b = _write_csv(tmp_path / "b.csv", header, [["u1", "b"]])
    payload = _run_json(tmp_path, cb, [a, b])
    assert payload["diagnostics"]["n_entries_parsed"] == 0
    assert any("Parsed 0" in w for w in payload["diagnostics"]["warnings"])
    assert "Parsed 0" in capsys.readouterr().err
