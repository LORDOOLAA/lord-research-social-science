# Origin

**Sourced.** This skill is vendored verbatim from another project.

- Upstream: `adhiprib/citation-validator-prib`
- Commit: `27215cfd68c2aee4642d33dc0182df7783c508a2`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Vendored: 2026-12-28
- Modifications: none

Every file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is
original to this repository, and nothing in it should be edited in place: send fixes
upstream, or record a patch in the repository's `patches/` directory and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/adhiprib/citation-validator-prib /tmp/up && cd /tmp/up && git checkout 27215cfd68c2aee4642d33dc0182df7783c508a2
diff -r --exclude=.git /tmp/up 07-citation-audit
```
