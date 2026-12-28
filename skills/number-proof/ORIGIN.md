# Origin

**Sourced.** This skill is vendored verbatim from another project.

- Upstream: `zch6a/paper-proof`
- Commit: `e9e89fc2db547fa7ed59d89348c845004f24faa7`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Vendored: 2026-12-28
- Modifications: none to any file. The skill file at `plugin/skills/paper-proof/SKILL.md` was copied, unchanged, to `SKILL.md` at this folder's root so the folder loads as a skill. Run it from the vendored source with `pip install -e .` instead of the `uvx --from git+...` line in the skill text.

Every file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is
original to this repository, and nothing in it should be edited in place: send fixes
upstream, or record a patch in the repository's `patches/` directory and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/zch6a/paper-proof /tmp/up && cd /tmp/up && git checkout e9e89fc2db547fa7ed59d89348c845004f24faa7
diff -r --exclude=.git /tmp/up 04-number-proof
```
