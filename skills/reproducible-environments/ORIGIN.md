# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `Pratikrishi97/sciagent-skills`
- Commit: `32662bbd17d09852073ddb26f38c5be9e28c022a`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/reproducible-environments`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/Pratikrishi97/sciagent-skills /tmp/up && cd /tmp/up && git checkout 32662bbd17d09852073ddb26f38c5be9e28c022a
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/reproducible-environments skills/reproducible-environments
```
