#!/usr/bin/env python3
"""Audit a research repository for collaboration and version-control problems.

Usage:
  repo_audit.py [--repo DIR] [--report FILE] [--max-mb 5] [--json]

Exit codes: 0 clean or warnings only, 1 serious problems, 2 not a git repo.
"""
import argparse, collections, hashlib, json, os, re, subprocess, sys

SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key id"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "OpenAI-style API key"),
    (re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"), "hardcoded credential"),
]
DATA_EXT = {".csv", ".tsv", ".parquet", ".h5", ".hdf5", ".npy", ".npz", ".pkl", ".feather",
            ".jsonl", ".sqlite", ".db", ".zip", ".tar", ".gz", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".wav", ".mp4"}
IGNORE_WANTED = ["__pycache__", "*.pyc", ".venv", "runs/", "*.ckpt", "*.pt", "*.pth", ".ipynb_checkpoints", ".DS_Store"]


def git(repo, *args):
    try:
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--report", default=None)
    ap.add_argument("--max-mb", type=float, default=5.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    if not os.path.isdir(os.path.join(repo, ".git")):
        print(f"{repo} is not a git repository", file=sys.stderr)
        return 2

    tracked = [f for f in git(repo, "ls-files").splitlines() if f]
    if not tracked:
        print("no tracked files: the repo is empty", file=sys.stderr)
        return 2

    errors, warnings = [], []
    big, data_files, secrets = [], [], []
    limit = a.max_mb * 1024 * 1024
    for f in tracked:
        p = os.path.join(repo, f)
        if not os.path.exists(p):
            continue
        size = os.path.getsize(p)
        if size > limit:
            big.append((f, size))
        ext = os.path.splitext(f)[1].lower()
        if ext in DATA_EXT:
            data_files.append((f, size))
        if size < 2_000_000 and ext not in {".png", ".jpg", ".jpeg", ".pdf", ".zip", ".gz", ".tar"}:
            try:
                text = open(p, errors="ignore").read()
            except Exception:
                continue
            for rx, label in SECRET_PATTERNS:
                if rx.search(text):
                    secrets.append((f, label))

    for f, s in sorted(big, key=lambda x: -x[1])[:10]:
        errors.append(f"tracked file over {a.max_mb} MB: {f} ({s/1e6:.1f} MB) -> move to a release or data repo")
    for f, label in secrets[:10]:
        errors.append(f"possible secret in {f}: {label} -> remove, rotate the credential, then rewrite history")

    if data_files and not os.path.exists(os.path.join(repo, "DATA.md")):
        warnings.append(f"{len(data_files)} data file(s) tracked with no DATA.md manifest")
    lfs = os.path.exists(os.path.join(repo, ".gitattributes")) and "filter=lfs" in open(os.path.join(repo, ".gitattributes"), errors="ignore").read()
    if data_files and not lfs:
        warnings.append("no git-lfs: data files are stored whole in history")

    gi = ""
    if os.path.exists(os.path.join(repo, ".gitignore")):
        gi = open(os.path.join(repo, ".gitignore"), errors="ignore").read()
    missing = [p for p in IGNORE_WANTED if p.strip("*") and p not in gi]
    if missing:
        warnings.append("gitignore does not cover: " + ", ".join(missing[:6]))

    dirty = git(repo, "status", "--porcelain").splitlines()
    if dirty:
        warnings.append(f"{len(dirty)} uncommitted or untracked path(s): work that does not exist yet")

    remotes = git(repo, "remote", "-v").splitlines()
    if not remotes:
        warnings.append("no git remote: this work exists on one machine")
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    if branch == "master":
        warnings.append("default branch is master: rename to main before anyone clones it")
    tags = git(repo, "tag").splitlines()
    if not tags:
        warnings.append("no tags: tag the commit each submitted paper used")

    msgs = [m for m in git(repo, "log", "--format=%s").splitlines() if m]
    short = [m for m in msgs if len(m) < 15]
    oneword = [m for m in msgs if len(m.split()) == 1]
    if msgs:
        if len(short) / len(msgs) > 0.4:
            warnings.append(f"{len(short)}/{len(msgs)} commit messages are under 15 characters")
        if len(oneword) / len(msgs) > 0.5:
            warnings.append(f"{len(oneword)}/{len(msgs)} commits are a single word")
    authors = collections.Counter(x for x in git(repo, "log", "--format=%an").splitlines() if x)

    readme = os.path.join(repo, "README.md")
    if not os.path.exists(readme):
        warnings.append("no README.md")
    else:
        body = open(readme, errors="ignore").read().lower()
        if not any(k in body for k in ("pip install", "conda", "make ", "python ", "docker", "uv ")):
            warnings.append("README has no run instructions: a clean clone cannot be reproduced")

    lines = ["# Repository audit", "",
             f"Repo: `{repo}`  Branch: `{branch or 'unknown'}`  Tracked files: {len(tracked)}  "
             f"Commits: {len(msgs)}  Authors: {', '.join(authors) or 'none'}", ""]
    lines += ["## Problems", ""] + ([f"- {e}" for e in errors] or ["- None."])
    lines += ["", "## Warnings", ""] + ([f"- {w}" for w in warnings] or ["- None."])
    if data_files:
        lines += ["", "## Data manifest (paste into DATA.md)", "", "| File | Size (bytes) | SHA-256 |", "|---|---|---|"]
        for f, s in data_files[:40]:
            p = os.path.join(repo, f)
            h = hashlib.sha256(open(p, "rb").read()).hexdigest() if s < 200_000_000 else "too large to hash here"
            lines.append(f"| `{f}` | {s} | `{h[:32]}...` |")
    if authors:
        lines += ["", "## Commits per author", ""] + [f"- {k}: {v}" for k, v in authors.most_common()]

    text = "\n".join(lines) + "\n"
    if a.report:
        open(a.report, "w").write(text)
        print(f"wrote {a.report}")
    if a.json:
        print(json.dumps({"errors": errors, "warnings": warnings,
                          "tracked_files": len(tracked), "commits": len(msgs),
                          "authors": dict(authors), "branch": branch}, indent=2))
    elif not a.report:
        print(text)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
