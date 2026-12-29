# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `K-Dense-AI/scientific-agent-skills`
- Commit: `e4e38c16181e688f379e7fbe287a9fae882b447d`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/exploratory-data-analysis`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/K-Dense-AI/scientific-agent-skills /tmp/up && cd /tmp/up && git checkout e4e38c16181e688f379e7fbe287a9fae882b447d
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/exploratory-data-analysis skills/exploratory-data-analysis
```
