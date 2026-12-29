# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `fkguo/nullius`
- Commit: `3188486f1eaf345dbe31827d08a50a9943e19b2b`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/idea-posterior`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/fkguo/nullius /tmp/up && cd /tmp/up && git checkout 3188486f1eaf345dbe31827d08a50a9943e19b2b
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/idea-posterior skills/idea-posterior
```
