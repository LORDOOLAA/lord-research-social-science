# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `nealcaren/social-data-analysis`
- Commit: `527018ce8d13fcb2eec5d1d53744137b391da35b`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `plugins/reading-agent/skills/reading-agent`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/nealcaren/social-data-analysis /tmp/up && cd /tmp/up && git checkout 527018ce8d13fcb2eec5d1d53744137b391da35b
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/plugins/reading-agent/skills/reading-agent skills/reading-agent
```
