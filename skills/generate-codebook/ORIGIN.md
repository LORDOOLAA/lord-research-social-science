# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `Aperivue/medsci-skills`
- Commit: `b26b586d3ee7ef7405e2d111735477e31aed5de0`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/generate-codebook`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/Aperivue/medsci-skills /tmp/up && cd /tmp/up && git checkout b26b586d3ee7ef7405e2d111735477e31aed5de0
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/generate-codebook skills/generate-codebook
```
