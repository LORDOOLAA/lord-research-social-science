# Changelog

## v1.0.2 - 2026-12-29

Core `15403be` carried down from the shared pipeline: three new skills, guard scripts in four review-panel seats, and the document that explains how the three fit together.

- `skills/run-record`, `skills/retro`, `skills/replay`: a run record of what one stage of one skill run actually did, a retro that clusters the failure and workaround events across records into proposals, and a replay that accepts a proposed edit only when its guard finds the recorded defect and every control case still passes. `run-record` carries a versioned schema and the records behind the proposals; `retro` carries its proposals; `replay` carries its checks, fixtures and results.
- `skills/review-panel/01-panel`, `02-section-reviewer`, `03-statistics-reviewer`, `06-figures-tables-reviewer`: each of the four seats now carries a guard script and the instruction for when to run it, covering manuscript pinning, construction traceability, p-value resolution and table cell counts.
- `docs/self-improvement.md`: how the record, retro and replay loop fits the rest of the pipeline.
- `skills.json`: 131 entries where it had 128, `core_commit` now `15403beb72fd8040e8bab6fa35b6fd0b1e7aa45b`.
- `CREDITS.md`: the licence split moved by one skill, one fewer MIT and one more Apache-2.0, and the count of skills written here is 24.
- `README.md`: the core commit pin, and nothing else.
- The field skills, the field section of `CREDITS.md` and the field entries in `skills.json` are unchanged.

## v1.0.1 - 2026-12-29

Core `5d2103f` carried down from the shared pipeline.

- `skills/review-panel/01-panel/SKILL.md`: every entry file now goes after a single `--manuscript`, with paths relative to the repository root. A second flag replaced the first, so `PIN.json` pinned only the last file and the rest of the paper's line numbers could not be checked; the skill now says to compare the `manuscripts pinned:` line against the entry files before dispatching, and that `--exclude` takes its patterns the same way, in one flag.
- `scripts/check_repo.py`: new structural check the repository can run on itself. It reports a skill folder with no `SKILL.md`, a skill folder missing from `skills.json` or listed there and not in the tree, a relative markdown link that does not resolve, and a vendored folder without `ORIGIN.md` and `LICENSE-UPSTREAM`. It runs clean here, with no errors.
- `README.md`, `SOURCES.md`, `upstream.lock` and `skills.json` now name core commit `5d2103f` (`5d2103f352596a5cafe91886802c20c6b7b75a2b`).
- The field skills, `CREDITS.md` and the field entries in `skills.json` are unchanged.

## v1.0.0 - 2026-12-28

First release of this repository as its own area.

- Shared lifecycle pipeline at core commit `d67fd6b` (d67fd6b866dce621627515ed32f5d143d8ca2208): the entry interview and project branch, the doer/checker pairs, and the nine-seat review panel.
- 20 field skills vendored byte-for-byte from `Lambenthan/mixed-methods-instrument-design` at `4da17b48e6ab`; `brycewang-stanford/AER-Skills` at `99e1672550a3`; `keemanxp/thematic-analysis-skill` at `b4f30e32bdd5`; `pedrohcgs/claude-code-my-workflow` at `fe7077463c06`; `questionpunk/research-skills` at `668a5d0755ad`; `smirik/psy-qm-skills` at `fb1474734255`; `sshtomar/claude-code-skills-social-science` at `cedc827e2ade`, each with `ORIGIN.md` and `LICENSE-UPSTREAM`.
- `CREDITS.md` and `upstream.lock` cover every vendored skill, including the field layer.
- `skills.json`: one machine-readable entry per skill, with stage, input, hand-off and boundary.
- MIT for the pipeline and everything written here.
