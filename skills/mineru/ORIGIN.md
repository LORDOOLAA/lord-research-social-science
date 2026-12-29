# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `nebutra/mineru-skill`
- Commit: `02433d814f3da2a81b59cf9b8f3b8430aa05b21b`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/mineru`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/nebutra/mineru-skill /tmp/up && cd /tmp/up && git checkout 02433d814f3da2a81b59cf9b8f3b8430aa05b21b
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/mineru skills/mineru
```
