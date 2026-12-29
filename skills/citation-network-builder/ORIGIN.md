# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `wentorai/research-plugins`
- Commit: `bf44b3cd617fa94c8a1b254c5d1987142ca3d631`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/tools/knowledge-graph/citation-network-builder`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/wentorai/research-plugins /tmp/up && cd /tmp/up && git checkout bf44b3cd617fa94c8a1b254c5d1987142ca3d631
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/tools/knowledge-graph/citation-network-builder skills/citation-network-builder
```
