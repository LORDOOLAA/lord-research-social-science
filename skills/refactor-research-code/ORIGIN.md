# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `ShaishavMaisuria/research-paper-lifecycle-skills`
- Commit: `cf30d6452cc6fd0570dd760eb65696f4a3485398`
- Licence: Apache-2.0 (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/refactor-research-code`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/ShaishavMaisuria/research-paper-lifecycle-skills /tmp/up && cd /tmp/up && git checkout cf30d6452cc6fd0570dd760eb65696f4a3485398
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/refactor-research-code skills/refactor-research-code
```
