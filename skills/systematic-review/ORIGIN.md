# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `mronkko/claude-academic-research`
- Commit: `9f4c4c1b892b67205feb8cecb5b29f3a4aa12146`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/systematic-review`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/mronkko/claude-academic-research /tmp/up && cd /tmp/up && git checkout 9f4c4c1b892b67205feb8cecb5b29f3a4aa12146
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/systematic-review skills/systematic-review
```
