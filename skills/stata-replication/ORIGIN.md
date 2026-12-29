# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `pedrohcgs/claude-code-my-workflow`
- Commit: `fe7077463c06e6d1572bb6c13d1b00525a4ff28e`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `.claude/skills/stata-replication`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/pedrohcgs/claude-code-my-workflow /tmp/up && cd /tmp/up && git checkout fe7077463c06e6d1572bb6c13d1b00525a4ff28e
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/.claude/skills/stata-replication skills/stata-replication
```
