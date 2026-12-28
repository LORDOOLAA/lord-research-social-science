# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `questionpunk/research-skills`
- Commit: `668a5d0755adac02ef01c31d306c47b6d3d08f8f`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/open-ended-coding`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/questionpunk/research-skills /tmp/up && cd /tmp/up && git checkout 668a5d0755adac02ef01c31d306c47b6d3d08f8f
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/open-ended-coding skills/open-ended-coding
```
