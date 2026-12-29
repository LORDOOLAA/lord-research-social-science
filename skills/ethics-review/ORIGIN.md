# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `poemswe/co-researcher`
- Commit: `a26f273b7eea68d9a05d3b93635f11b6314608a4`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/ethics-review`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/poemswe/co-researcher /tmp/up && cd /tmp/up && git checkout a26f273b7eea68d9a05d3b93635f11b6314608a4
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/ethics-review skills/ethics-review
```
