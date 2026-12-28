#!/usr/bin/env python3
"""repro-check: audit an artefact for reproducibility, and optionally rerun it.

Static checks run offline. --run executes the given command in the artefact
directory and compares printed metrics to a claims file.

Usage:
  python3 reprocheck.py artefact/ [--claims claims.json] [--run "python3 train.py"] [--json]

Exit codes: 0 reproducible, 1 partial, 2 not reproducible or bad input.
"""
import argparse
import json
import os
import re
import subprocess
import sys

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", ".mypy_cache",
             ".pytest_cache", ".ipynb_checkpoints", "dist", "build", ".tox"}
CODE_EXT = {".py", ".r", ".jl", ".sh", ".ipynb", ".yaml", ".yml", ".toml", ".cfg", ".json", ".m", ".cpp", ".c"}
ENV_FILES = ["requirements.txt", "environment.yml", "environment.yaml", "pyproject.toml", "Pipfile",
             "setup.py", "Dockerfile", "conda.yml", "requirements-dev.txt"]
LOCK_FILES = ["uv.lock", "poetry.lock", "Pipfile.lock", "requirements.lock", "pip-freeze.txt", "environment.lock.yml"]

SEED_PATTERNS = [
    re.compile(r"random\.seed\s*\(|np\.random\.seed\s*\(|numpy\.random\.seed\s*\("),
    re.compile(r"torch\.manual_seed\s*\(|tf\.random\.set_seed\s*\(|pl\.seed_everything\s*\("),
    re.compile(r"\bset_seed\s*\(|set\.seed\s*\("),
    re.compile(r"--seed\b|seed\s*[:=]\s*\d+"),
]
DETERMINISM = re.compile(r"use_deterministic_algorithms|cudnn\.deterministic|PYTHONHASHSEED|torch\.backends\.cudnn")
ABS_PATH = re.compile(r"""['"](?:/home/|/Users/|/mnt/|/data/|[A-Za-z]:\\\\)""")
DATA_STATEMENT = re.compile(r"data (?:is |are )?available|data availability|available (?:at|from|on request)|zenodo|dataverse|figshare|dryad", re.I)
RUN_HINT = re.compile(r"^[ \t]*(?:\$ )?(?:python3?|bash|sh|make|Rscript|julia|conda run|uv run|docker run)\b[^\n]*", re.M)
PATH_REF = re.compile(r"[\w./-]+\.(?:csv|tsv|json|txt|npy|npz|h5|hdf5|parquet|pkl|zip|gz|tif|tiff|png|jpg)")


def walk_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            yield os.path.join(dirpath, fn)


def read(path, limit=400_000):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read(limit)
    except OSError:
        return ""


def rel(root, path):
    return os.path.relpath(path, root)


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def static_checks(root, claims, rel_tol):
    checks = []

    def add(cid, sev, msg, fix, evidence=""):
        checks.append({"id": cid, "severity": sev, "message": msg, "fix": fix, "evidence": evidence})

    files = list(walk_files(root))
    if not files:
        add("R10", "FAIL", "the directory is empty", "point reprocheck at the artefact root")
        return checks, files

    readme = None
    for cand in ("README.md", "README.rst", "README.txt", "README"):
        p = os.path.join(root, cand)
        if os.path.exists(p):
            readme = read(p)
            break
    if not readme:
        add("R10", "WARN", "no README", "say what the artefact is, what it needs, and how to run it")

    # R01 seeds
    seed_hits = []
    for f in files:
        if os.path.splitext(f)[1].lower() not in CODE_EXT:
            continue
        text = read(f)
        for pat in SEED_PATTERNS:
            for m in pat.finditer(text):
                seed_hits.append((rel(root, f), line_of(text, m.start()), m.group(0).strip()[:60]))
    if not seed_hits:
        add("R01", "FAIL", "no seed is set in any code file; results cannot be tied to a run",
            "seed random, numpy and the framework at the start of training, and record the value in the README or a config")
    else:
        recorded = bool(readme and re.search(r"seed\s*[:=]?\s*\d+", readme, re.I))
        if not recorded:
            add("R01", "WARN", f"{len(seed_hits)} seed call(s) found but no seed value recorded outside the code",
                "write the seed into the README or a config the reader can change",
                evidence=f"{seed_hits[0][0]}:{seed_hits[0][1]}")

    # R02 determinism
    gpu = False
    det = False
    for f in files:
        if os.path.splitext(f)[1].lower() not in CODE_EXT:
            continue
        text = read(f)
        if re.search(r"\btorch\b|\btensorflow\b|\bjax\b", text):
            gpu = True
        if DETERMINISM.search(text):
            det = True
    if gpu and not det:
        add("R02", "INFO", "a GPU or threaded framework is imported but determinism flags are not set",
            "set torch.use_deterministic_algorithms(True) or cudnn.deterministic, and PYTHONHASHSEED=0")

    # R03 environment
    env_path = next((os.path.join(root, e) for e in ENV_FILES if os.path.exists(os.path.join(root, e))), None)
    if not env_path:
        add("R03", "FAIL", "no environment file (requirements.txt, environment.yml, pyproject.toml or Dockerfile)",
            "ship the environment you ran, with versions")
    else:
        text = read(env_path)
        deps, unpinned = [], []
        if env_path.endswith(".txt"):
            for ln in text.splitlines():
                ln = ln.strip()
                if not ln or ln.startswith("#") or ln.startswith("-"):
                    continue
                deps.append(ln)
                if not re.search(r"==|~=|@\s*https?://|===|;\s*python_version", ln):
                    unpinned.append(ln.split()[0])
        elif env_path.endswith((".yml", ".yaml")):
            for ln in text.splitlines():
                m = re.match(r"\s*-\s*([A-Za-z0-9_.\-]+)(?:\s*([=<>!]=?|~=)\s*([\w.*]+))?", ln)
                if m:
                    deps.append(m.group(1))
                    if not m.group(2):
                        unpinned.append(m.group(1))
        if deps and unpinned:
            add("R03", "WARN", f"{os.path.basename(env_path)} has {len(unpinned)} unpinned dependency(ies): "
                               f"{', '.join(sorted(unpinned)[:6])}",
                "pin every dependency to the version you ran", evidence=os.path.basename(env_path))
        elif deps:
            add("R03", "PASS", f"{os.path.basename(env_path)} pins all {len(deps)} dependencies", "")

    # R04 lockfile
    if not any(os.path.exists(os.path.join(root, l)) for l in LOCK_FILES):
        add("R04", "INFO", "no lockfile or recorded pip freeze",
            "commit a lockfile, or a pip freeze output next to the environment file")

    # R05 data availability
    data_files = [f for f in files if re.search(r"\.(csv|tsv|json|npy|npz|h5|hdf5|parquet|tif|tiff)$", f)]
    if readme and not DATA_STATEMENT.search(readme):
        add("R05", "WARN", "README has no data availability statement",
            "say where the data is, under what licence, and how to get it")
    referenced = set()
    for f in files:
        if os.path.splitext(f)[1].lower() not in CODE_EXT and os.path.basename(f).lower() not in ("readme.md",):
            continue
        for m in PATH_REF.finditer(read(f)):
            p = m.group(0)
            if "/" in p or p.endswith((".csv", ".json", ".npy", ".h5")):
                referenced.add(p)
    missing = sorted({p for p in referenced if not os.path.exists(os.path.join(root, p)) and not p.startswith(("http", "/"))})
    if missing:
        add("R05", "FAIL", f"{len(missing)} referenced data path(s) do not exist: {', '.join(missing[:4])}",
            "ship the files, or correct the paths and the availability statement", evidence=missing[0])
    elif data_files:
        add("R05", "PASS", f"{len(data_files)} data file(s) present and referenced paths resolve", "")

    # R06 run instructions
    run_cmd = None
    if readme:
        m = RUN_HINT.search(readme)
        if m:
            run_cmd = m.group(0).strip().lstrip("$ ").strip()
    makefile = os.path.join(root, "Makefile")
    if not run_cmd and os.path.exists(makefile):
        run_cmd = "make"
    if not run_cmd:
        add("R06", "FAIL", "no run instruction found in the README or a Makefile",
            "add the exact command that produced the reported results, with its arguments")
    else:
        entry = None
        if run_cmd:
            for tok in run_cmd.split():
                if tok.endswith((".py", ".sh", ".R", ".jl")) and os.path.exists(os.path.join(root, tok)):
                    entry = tok
                    break
        if entry is None and run_cmd.startswith(("make", "$ make")):
            entry = "Makefile"
        if entry is None:
            add("R06", "WARN", f"run instruction found ('{run_cmd}') but the entry point it names is not in the artefact",
                "check the command against the files you ship")
        else:
            add("R06", "PASS", f"run instruction found and its entry point exists ({entry})", "")

    # R07 absolute paths
    abs_hits = []
    for f in files:
        if os.path.splitext(f)[1].lower() not in CODE_EXT:
            continue
        text = read(f)
        m = ABS_PATH.search(text)
        if m:
            abs_hits.append(f"{rel(root, f)}:{line_of(text, m.start())}")
    if abs_hits:
        add("R07", "WARN", f"{len(abs_hits)} file(s) contain absolute paths from a local machine",
            "make paths relative to the artefact root, or take them from a config", evidence=", ".join(abs_hits[:4]))

    # R08 results
    res_dirs = [d for d in os.listdir(root) if d.lower() in ("results", "outputs", "predictions", "metrics", "logs")
                and os.path.isdir(os.path.join(root, d))]
    if res_dirs:
        add("R08", "PASS", f"results directory present ({', '.join(res_dirs)})", "")
    else:
        add("R08", "INFO", "no results directory; a reader cannot see the output the paper reports",
            "ship the numbers the run produced, not only the code that produces them")

    # R09 python version
    pinned = any(os.path.exists(os.path.join(root, p)) for p in (".python-version", "runtime.txt"))
    if env_path and re.search(r"python_requires|requires-python|python\s*=", read(env_path)):
        pinned = True
    if not pinned:
        add("R09", "INFO", "Python version is not pinned",
            "state the version you ran, in .python-version, runtime.txt or the environment file")

    # R12 git commit
    head = os.path.join(root, ".git", "HEAD")
    if os.path.exists(head):
        add("R12", "PASS", "git repository present", "")
    else:
        add("R12", "INFO", "no git history; the commit behind the reported numbers is not recorded",
            "record the commit hash in the README, or archive the artefact with a DOI")

    return checks, files


def dynamic_checks(root, claims, rel_tol, command, timeout):
    checks, metrics = [], []
    if not command:
        return checks, metrics
    try:
        proc = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        checks.append({"id": "D01", "severity": "FAIL", "message": f"the run did not finish within {timeout}s",
                       "fix": "raise --timeout, or add a fast smoke mode to the artefact", "evidence": command})
        return checks, metrics
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-3:]
        checks.append({"id": "D01", "severity": "FAIL", "message": f"the run exited {proc.returncode}",
                       "fix": "fix the error, then rerun", "evidence": " | ".join(tail)[:300]})
        return checks, metrics
    checks.append({"id": "D01", "severity": "PASS", "message": "the run exited zero", "fix": "", "evidence": command})
    out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    for name, want in (claims or {}).items():
        m = re.search(rf"\b{re.escape(name)}\b\s*[:=]\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)", out, re.I)
        if not m:
            checks.append({"id": "D02", "severity": "FAIL", "message": f"'{name}' is not printed by the run",
                           "fix": "print the metric, or point --run at the script that does", "evidence": name})
            continue
        got = float(m.group(1))
        diff = abs(got - float(want)) / max(abs(float(want)), 1e-12)
        ok = diff <= rel_tol
        metrics.append({"name": name, "claimed": float(want), "printed": got, "rel_diff": round(diff, 6), "pass": ok})
        checks.append({"id": "D03", "severity": "PASS" if ok else "FAIL",
                       "message": (f"{name}: printed {got:g}, paper says {float(want):g}" if ok else
                                   f"{name}: printed {got:g}, paper says {float(want):g} ({diff * 100:.2f}% off, "
                                   f"tolerance {rel_tol * 100:.2f}%)"),
                       "fix": "" if ok else "rerun and update the paper, or find what changed since the reported run",
                       "evidence": name})
    return checks, metrics


def main(argv=None):
    ap = argparse.ArgumentParser(description="Audit an artefact for reproducibility.")
    ap.add_argument("artefact")
    ap.add_argument("--claims")
    ap.add_argument("--run", dest="command")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--rel-tol", type=float, default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    root = args.artefact
    if not os.path.isdir(root):
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    claims, rel_tol, command = {}, args.rel_tol if args.rel_tol is not None else 0.001, args.command
    if args.claims:
        try:
            with open(args.claims, encoding="utf-8") as fh:
                data = json.load(fh)
            claims = data.get("metrics") or {}
            if args.rel_tol is None and "rel_tol" in data:
                rel_tol = float(data["rel_tol"])
            if not command and data.get("command"):
                command = data["command"]
        except (OSError, ValueError) as exc:
            print(f"cannot read claims: {exc}", file=sys.stderr)
            return 2

    checks, files = static_checks(root, claims, rel_tol)
    dyn, metrics = dynamic_checks(root, claims, rel_tol, command, args.timeout)
    checks.extend(dyn)

    blocking = [c for c in checks if c["severity"] == "FAIL"]
    warns = [c for c in checks if c["severity"] == "WARN"]
    verdict = "NOT REPRODUCIBLE" if blocking else ("PARTIAL" if warns else "REPRODUCIBLE")

    if args.json:
        print(json.dumps({"artefact": root, "verdict": verdict, "checks": checks, "metrics": metrics,
                          "rel_tol": rel_tol, "command": command}, indent=2))
    else:
        print(f"{root}/")
        for c in checks:
            if c["severity"] in ("PASS",):
                continue
            print(f"  {c['severity']:<4} {c['id']}  {c['message']}")
            if c.get("fix"):
                print(f"            Fix: {c['fix']}")
            if c.get("evidence"):
                print(f"            at: {c['evidence']}")
        if not command:
            print("  note: static checks only; add --run to execute the artefact and compare printed metrics")
        passed = sum(1 for c in checks if c["severity"] == "PASS")
        print(f"reproducibility: {verdict} ({len(blocking)} blocking, {len(warns)} fix, {passed} passing)")
    return 0 if verdict == "REPRODUCIBLE" else (1 if verdict == "PARTIAL" else 2)


if __name__ == "__main__":
    sys.exit(main())
