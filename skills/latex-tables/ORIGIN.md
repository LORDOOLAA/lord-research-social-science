# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `sokolmarek/researcher`
- Commit: `e4ddbf4eb8a93565a222c48797ed3e0dc6cf0945`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/latex-tables`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/sokolmarek/researcher /tmp/up && cd /tmp/up && git checkout e4ddbf4eb8a93565a222c48797ed3e0dc6cf0945
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/latex-tables skills/latex-tables
```
