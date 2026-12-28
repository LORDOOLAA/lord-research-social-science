# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `Marazii/research-co-pilot`
- Commit: `f824e6c1a7d243c5b6efa0765f302fc68a7e5ae8`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `examples/talk-builder`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/Marazii/research-co-pilot /tmp/up && cd /tmp/up && git checkout f824e6c1a7d243c5b6efa0765f302fc68a7e5ae8
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/examples/talk-builder examples/talk-builder
```
