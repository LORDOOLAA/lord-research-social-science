# Changelog

## v1.0.0 - 2026-12-28

First release of this repository as its own area.

- Shared lifecycle pipeline at core commit `d67fd6b` (d67fd6b866dce621627515ed32f5d143d8ca2208): the entry interview and project branch, the doer/checker pairs, and the nine-seat review panel.
- 20 field skills vendored byte-for-byte from `Lambenthan/mixed-methods-instrument-design` at `4da17b48e6ab`; `brycewang-stanford/AER-Skills` at `99e1672550a3`; `keemanxp/thematic-analysis-skill` at `b4f30e32bdd5`; `pedrohcgs/claude-code-my-workflow` at `fe7077463c06`; `questionpunk/research-skills` at `668a5d0755ad`; `smirik/psy-qm-skills` at `fb1474734255`; `sshtomar/claude-code-skills-social-science` at `cedc827e2ade`, each with `ORIGIN.md` and `LICENSE-UPSTREAM`.
- `CREDITS.md` and `upstream.lock` cover every vendored skill, including the field layer.
- `skills.json`: one machine-readable entry per skill, with stage, input, hand-off and boundary.
- MIT for the pipeline and everything written here.
