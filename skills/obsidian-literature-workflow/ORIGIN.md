# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `Galaxy-Dawn/claude-scholar`
- Commit: `edc023c5a072be702ec743a79f5e32ce64fa8c6c`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/obsidian-literature-workflow`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/Galaxy-Dawn/claude-scholar /tmp/up && cd /tmp/up && git checkout edc023c5a072be702ec743a79f5e32ce64fa8c6c
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/obsidian-literature-workflow skills/obsidian-literature-workflow
```
