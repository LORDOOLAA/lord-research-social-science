# Origin

**Sourced.** This skill is vendored verbatim from another project.

- Upstream: `fangdididi/chart-says-so`
- Commit: `f25acbc936e5b69b47ad0efe228aa5bb030825a3`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Vendored: 2026-12-28
- Modifications: none

Every file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is
original to this repository, and nothing in it should be edited in place: send fixes
upstream, or record a patch in the repository's `patches/` directory and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/fangdididi/chart-says-so /tmp/up && cd /tmp/up && git checkout f25acbc936e5b69b47ad0efe228aa5bb030825a3
diff -r --exclude=.git /tmp/up 06-chart-says-so
```
