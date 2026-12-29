# Changelog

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
