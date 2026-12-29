# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `zjunlp/Mechanist`
- Commit: `67c887f82b2a471c641b1fc675eb034b455786c6`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/information-retrieval`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/zjunlp/Mechanist /tmp/up && cd /tmp/up && git checkout 67c887f82b2a471c641b1fc675eb034b455786c6
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/information-retrieval skills/information-retrieval
```
