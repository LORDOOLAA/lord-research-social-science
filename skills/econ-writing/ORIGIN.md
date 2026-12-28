# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `hanlulong/econ-writing-skill`
- Commit: `f2bf7a22c5e3b37921a5e6c73bd1fb380a5e00e8`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `.claude/skills/econ-write`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/hanlulong/econ-writing-skill /tmp/up && cd /tmp/up && git checkout f2bf7a22c5e3b37921a5e6c73bd1fb380a5e00e8
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/.claude/skills/econ-write skills/econ-writing
```
