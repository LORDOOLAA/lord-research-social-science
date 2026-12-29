# Origin

**Sourced.** These two templates are vendored verbatim from another project.

- Upstream: `pedrohcgs/claude-code-my-workflow`
- Commit: `fe7077463c06e6d1572bb6c13d1b00525a4ff28e`
- Licence: MIT
- Path in that repo: `templates/decision-record.md`, `templates/passport-template.yaml`
- Vendored: 2026-12-29
- Modifications: none

The vendored skills that cite them came from the same repository, where a skill sat at
`.claude/skills/<name>/SKILL.md` and reached these files with `../../../templates/`. Vendored
here at `skills/<name>/SKILL.md` that link climbs one level above this repository root, so
`scripts/check_repo.py` resolves a link that escapes the root against the root itself. The
files live at `templates/` so those links land on the document their author meant.
