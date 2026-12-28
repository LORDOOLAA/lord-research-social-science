"""Tests for compute_saturation.

Synthetic fixtures in pytest's ``tmp_path``; nothing is written to the repo.

The cases that matter are the ones where a plausible-looking number would be wrong:
meaning units mistaken for interviews, a scheme codebook whose *values* rather than
whose variables are the new information, and a judgement rule that must refuse to
produce a figure at all.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import compute_saturation as m


# --- fixtures -----------------------------------------------------------------


def write_codings(path: Path, header: list[str], rows: list[list[str]]) -> Path:
    lines = [",".join(header)] + [",".join(str(c) for c in row) for row in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def flat_codebook(path: Path, codes: list[str], **frontmatter) -> Path:
    fm = {"name": "cb", "type": "flat", "version": 0.1, "schema_version": 1}
    fm.update(frontmatter)
    body = "\n".join(f"## {c}\n\n**Brief definition.** A code.\n" for c in codes)
    front = "\n".join(f"{k}: {v}" for k, v in fm.items())
    path.write_text(f"---\n{front}\n---\n\n{body}", encoding="utf-8")
    return path


def scheme_codebook(path: Path, variables: list[str]) -> Path:
    body = "\n".join(f"## {v}\n\n**Variable type.** categorical\n" for v in variables)
    body += "\n## Cross-checks\n\nNot a variable.\n"
    path.write_text(
        "---\nname: cb\ntype: scheme\nversion: 0.1\nschema_version: 1\n---\n\n" + body, encoding="utf-8"
    )
    return path


def steps_from(unit_themes: list[set[str]]) -> list[m.Step]:
    units = [m.CollectionUnit(key=f"u{i}", rows=1, themes=t) for i, t in enumerate(unit_themes, start=1)]
    return m.accumulate(units)


# --- accumulation -------------------------------------------------------------


class TestAccumulation:
    def test_new_themes_are_counted_once(self):
        steps = steps_from([{"A", "B"}, {"B", "C"}, {"A"}])
        assert [s.n_new for s in steps] == [2, 1, 0]
        assert [s.cumulative for s in steps] == [2, 3, 3]

    def test_new_themes_are_listed_for_the_audit_trail(self):
        steps = steps_from([{"A"}, {"B", "C"}])
        assert steps[1].new_themes == ["B", "C"]


# --- Guest --------------------------------------------------------------------


class TestGuest:
    def test_saturation_is_found_at_the_first_qualifying_run(self):
        # Base of 4 units yields 10 themes; the run at positions 5-6 adds nothing.
        themes = [{"A", "B", "C"}, {"D", "E"}, {"F", "G"}, {"H", "I", "J"}, set(), set(), set()]
        result = m.guest(steps_from(themes), base_size=4, run_length=2, threshold=0.05)
        assert result["computed"] and result["reached"]
        assert result["base_set_themes"] == 10
        assert result["reached_at_position"] == 6
        assert result["reported_as"] == "4+2"

    def test_a_run_above_the_threshold_does_not_count(self):
        themes = [{"A", "B", "C", "D"}, set(), set(), set(), {"E"}, set(), set()]
        result = m.guest(steps_from(themes), base_size=4, run_length=2, threshold=0.05)
        # positions 5-6 add one new theme out of a base of 4 = 25%, so the first
        # qualifying run is 6-7.
        assert result["reached_at_position"] == 7

    def test_never_reaching_the_threshold_is_reported_not_faked(self):
        themes = [{f"t{i}"} for i in range(10)]
        result = m.guest(steps_from(themes), base_size=4, run_length=2, threshold=0.0)
        assert result["computed"] and not result["reached"]
        assert result["reached_at_position"] is None

    def test_too_few_units_is_explained_not_errored(self):
        result = m.guest(steps_from([{"A"}, {"B"}]), base_size=4, run_length=2, threshold=0.05)
        assert result["computed"] is False and "fewer than" in result["reason"]

    def test_an_empty_base_set_makes_the_percentage_undefined(self):
        result = m.guest(steps_from([set()] * 8), base_size=4, run_length=2, threshold=0.05)
        assert result["computed"] is False and "undefined" in result["reason"]

    def test_percentage_uses_the_base_set_as_denominator(self):
        themes = [{"A", "B"}, set(), set(), set(), {"C"}, set()]
        result = m.guest(steps_from(themes), base_size=4, run_length=2, threshold=1.0)
        first = result["runs"][0]
        assert first["new_themes"] == 1
        assert first["pct_new"] == pytest.approx(0.5)  # 1 new / 2 in the base set


# --- Francis ------------------------------------------------------------------


class TestFrancis:
    def test_three_consecutive_empty_units_after_the_initial_sample(self):
        themes = [{f"t{i}"} for i in range(10)] + [set(), set(), set()]
        result = m.francis(steps_from(themes), initial_sample=10, stopping_n=3)
        assert result["reached"] and result["reached_at_position"] == 13
        assert result["themes_after_initial_sample"] == 10

    def test_a_new_theme_inside_the_window_resets_the_count(self):
        themes = [{f"t{i}"} for i in range(10)] + [set(), {"x"}, set(), set(), set()]
        result = m.francis(steps_from(themes), initial_sample=10, stopping_n=3)
        assert result["reached_at_position"] == 15

    def test_too_few_units_is_explained(self):
        result = m.francis(steps_from([{"A"}] * 5), initial_sample=10, stopping_n=3)
        assert result["computed"] is False

    def test_the_stratification_caveat_is_always_carried(self):
        result = m.francis(steps_from([{f"t{i}"} for i in range(10)] + [set()] * 3), 10, 3)
        assert "stratification" in result["note"]


# --- loading ------------------------------------------------------------------


class TestLoading:
    def test_flat_codes_come_from_the_codebook(self, tmp_path: Path):
        cb = flat_codebook(tmp_path / "cb.md", ["ALPHA", "BETA"])
        codings = write_codings(
            tmp_path / "c.csv",
            ["unit_id", "content", "ALPHA", "BETA", "coder_id"],
            [["u1", "x", 1, 0, "llm_a"], ["u2", "y", 0, 1, "llm_a"]],
        )
        units, columns, _ = m.load_units(codings, m.parse_codebook(cb), group_by=None, order_by=None)
        assert set(columns) == {"ALPHA", "BETA"}
        assert units[0].themes == {"ALPHA"} and units[1].themes == {"BETA"}

    def test_reserved_columns_are_never_treated_as_codes(self, tmp_path: Path):
        codings = write_codings(
            tmp_path / "c.csv",
            ["unit_id", "content", "confidence", "coder_id", "REAL"],
            [["u1", "x", "0.9", "llm_a", 1]],
        )
        _, columns, warnings = m.load_units(codings, None, group_by=None, order_by=None)
        assert set(columns) == {"REAL"}
        assert any("no codebook supplied" in w for w in warnings)

    def test_scheme_themes_are_variable_value_pairs(self, tmp_path: Path):
        cb = scheme_codebook(tmp_path / "cb.md", ["coherence", "mode"])
        codings = write_codings(
            tmp_path / "c.csv",
            ["unit_id", "coherence", "mode"],
            [["u1", "1", "R"], ["u2", "1", "IC"]],
        )
        units, _, _ = m.load_units(codings, m.parse_codebook(cb), group_by=None, order_by=None)
        assert units[0].themes == {"coherence=1", "mode=R"}
        assert units[1].themes == {"coherence=1", "mode=IC"}

    def test_secondary_codes_split_on_the_comma(self, tmp_path: Path):
        cb = scheme_codebook(tmp_path / "cb.md", ["mode"])
        codings = write_codings(tmp_path / "c.csv", ["unit_id", "mode"], [["u1", '"R, IC"']])
        units, _, _ = m.load_units(codings, m.parse_codebook(cb), group_by=None, order_by=None)
        assert units[0].themes == {"mode=R", "mode=IC"}

    def test_aliases_bridge_to_legacy_column_names(self, tmp_path: Path):
        cb = flat_codebook(tmp_path / "cb.md", ["ALPHA"], aliases="{ALPHA: alpha_col}")
        codings = write_codings(tmp_path / "c.csv", ["unit_id", "alpha_col"], [["u1", 1]])
        units, columns, _ = m.load_units(codings, m.parse_codebook(cb), group_by=None, order_by=None)
        assert columns == {"ALPHA": "alpha_col"} and units[0].themes == {"ALPHA"}

    def test_grouping_collapses_meaning_units_into_interviews(self, tmp_path: Path):
        """The failure mode this guards: one rich interview counting as many units."""
        codings = write_codings(
            tmp_path / "c.csv",
            ["unit_id", "interview_id", "A", "B"],
            [["u1", "i1", 1, 0], ["u2", "i1", 0, 1], ["u3", "i2", 1, 1]],
        )
        ungrouped, _, _ = m.load_units(codings, None, group_by=None, order_by=None)
        grouped, _, _ = m.load_units(codings, None, group_by="interview_id", order_by=None)
        assert len(ungrouped) == 3
        assert len(grouped) == 2
        assert grouped[0].themes == {"A", "B"} and grouped[0].rows == 2

    def test_ungrouped_loading_warns_about_the_assumption(self, tmp_path: Path):
        codings = write_codings(tmp_path / "c.csv", ["unit_id", "A"], [["u1", 1]])
        _, _, warnings = m.load_units(codings, None, group_by=None, order_by=None)
        assert any("unit of collection" in w for w in warnings)

    def test_order_by_sorts_the_units(self, tmp_path: Path):
        codings = write_codings(
            tmp_path / "c.csv",
            ["unit_id", "collected", "A", "B"],
            [["u1", "2026-03-02", 1, 0], ["u2", "2026-03-01", 0, 1]],
        )
        units, _, _ = m.load_units(codings, None, group_by=None, order_by="collected")
        assert [u.key for u in units] == ["u2", "u1"]

    def test_a_bad_order_column_fails_cleanly(self, tmp_path: Path):
        codings = write_codings(tmp_path / "c.csv", ["unit_id", "A"], [["u1", 1]])
        with pytest.raises(m.SaturationError, match="--order-by"):
            m.load_units(codings, None, group_by=None, order_by="nope")

    def test_missing_codebook_columns_are_reported_not_dropped_silently(self, tmp_path: Path):
        cb = flat_codebook(tmp_path / "cb.md", ["ALPHA", "GHOST"])
        codings = write_codings(tmp_path / "c.csv", ["unit_id", "ALPHA"], [["u1", 1]])
        _, _, warnings = m.load_units(codings, m.parse_codebook(cb), group_by=None, order_by=None)
        assert any("GHOST" in w for w in warnings)

    def test_an_empty_csv_fails_cleanly(self, tmp_path: Path):
        path = tmp_path / "c.csv"
        path.write_text("unit_id,A\n", encoding="utf-8")
        with pytest.raises(m.SaturationError, match="no data rows"):
            m.load_units(path, None, group_by=None, order_by=None)


class TestCodebookParsing:
    def test_structural_sections_are_not_mistaken_for_variables(self, tmp_path: Path):
        cb = m.parse_codebook(scheme_codebook(tmp_path / "cb.md", ["coherence"]))
        assert cb.entries == ["coherence"]  # "## Cross-checks" is skipped

    def test_an_unsupported_schema_version_fails_loudly(self, tmp_path: Path):
        path = flat_codebook(tmp_path / "cb.md", ["A"], schema_version=9)
        with pytest.raises(m.SaturationError, match="unsupported schema_version"):
            m.parse_codebook(path)

    def test_frontmatter_is_required(self, tmp_path: Path):
        path = tmp_path / "cb.md"
        path.write_text("# no frontmatter\n", encoding="utf-8")
        with pytest.raises(m.SaturationError, match="frontmatter"):
            m.parse_codebook(path)

    def test_epistemology_is_carried_through(self, tmp_path: Path):
        cb = m.parse_codebook(flat_codebook(tmp_path / "cb.md", ["A"], epistemology="constructivist"))
        assert cb.epistemology == "constructivist"


# --- CLI ----------------------------------------------------------------------


class TestCli:
    def _run(self, capsys, *argv) -> tuple[int, dict, str]:
        code = m.main(list(argv))
        captured = capsys.readouterr()
        payload = json.loads(captured.out) if captured.out.strip() else {}
        return code, payload, captured.err

    def test_a_judgement_rule_refuses_to_produce_a_number(self, capsys, tmp_path: Path):
        codings = write_codings(tmp_path / "c.csv", ["unit_id", "A"], [["u1", 1]])
        code, payload, _ = self._run(capsys, "--codings", str(codings), "--rule", "information_power")
        assert code == 0
        assert payload["computed"] is False
        assert "judgement" in payload["reason"]

    def test_a_full_guest_run_reports_order_and_caveats(self, capsys, tmp_path: Path):
        cb = flat_codebook(tmp_path / "cb.md", ["A", "B", "C", "D", "E"])
        rows = [
            ["u1", 1, 1, 0, 0, 0],
            ["u2", 0, 0, 1, 1, 0],
            ["u3", 0, 0, 0, 0, 1],
            ["u4", 1, 0, 0, 0, 0],
            ["u5", 0, 0, 0, 0, 0],
            ["u6", 0, 0, 0, 0, 0],
        ]
        codings = write_codings(tmp_path / "c.csv", ["unit_id", "A", "B", "C", "D", "E"], rows)
        code, payload, _ = self._run(
            capsys, "--codings", str(codings), "--codebook", str(cb), "--rule", "guest_base_run_threshold"
        )
        assert code == 0
        assert payload["units"] == 6 and payload["total_themes"] == 5
        assert payload["result"]["reached"] is True
        assert payload["order"]["assumed"] == "CSV row order"
        assert "unobserved" in payload["interpretation_note"]

    def test_an_uncomputable_run_exits_one(self, capsys, tmp_path: Path):
        codings = write_codings(tmp_path / "c.csv", ["unit_id", "A"], [["u1", 1], ["u2", 0]])
        code, payload, _ = self._run(capsys, "--codings", str(codings))
        assert code == 1 and payload["result"]["computed"] is False

    def test_a_missing_file_exits_two_with_a_clean_message(self, capsys, tmp_path: Path):
        code, _, err = self._run(capsys, "--codings", str(tmp_path / "nope.csv"))
        assert code == 2
        assert "error:" in err

    def test_the_accumulation_csv_is_written(self, capsys, tmp_path: Path):
        codings = write_codings(
            tmp_path / "c.csv", ["unit_id", "A", "B"], [[f"u{i}", i % 2, 0] for i in range(8)]
        )
        out_dir = tmp_path / "audit"
        _, payload, _ = self._run(capsys, "--codings", str(codings), "--output-dir", str(out_dir))
        written = Path(payload["per_unit_csv_path"])
        assert written.exists()
        assert "cumulative_themes" in written.read_text(encoding="utf-8")

    def test_never_applied_codes_are_surfaced(self, capsys, tmp_path: Path):
        cb = flat_codebook(tmp_path / "cb.md", ["USED", "UNUSED"])
        codings = write_codings(
            tmp_path / "c.csv", ["unit_id", "USED", "UNUSED"], [[f"u{i}", 1, 0] for i in range(8)]
        )
        _, payload, _ = self._run(capsys, "--codings", str(codings), "--codebook", str(cb))
        assert payload["never_applied"] == ["UNUSED"]
