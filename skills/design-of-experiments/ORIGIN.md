# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `jkitchin/knowhow`
- Commit: `4775feec8c945ab6337103ff1606e46c533de14c`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/scientific/design-of-experiments`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/jkitchin/knowhow /tmp/up && cd /tmp/up && git checkout 4775feec8c945ab6337103ff1606e46c533de14c
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/scientific/design-of-experiments skills/design-of-experiments
```
