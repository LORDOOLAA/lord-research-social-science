#!/usr/bin/env python3
"""number-audit: check every number in a manuscript against the tables and data.

Matching is rounding-aware. Reports unmatched numbers, abstract-only numbers and
broken arithmetic, each with file and line.

Usage:
  python3 numberaudit.py paper.md --data results.csv [--data more.json]
  python3 numberaudit.py paper.md --data results.csv --json

Exit codes: 0 pass, 1 findings, 2 bad input.
"""
import argparse
import bisect
import csv
import json
import os
import re
import sys

NUM_RE = re.compile(r"(?<![\w.\-/])([-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|[-+]?\.\d+)(\s?[%\u2030])?")
FROM_TO = re.compile(r"from\s+(\d+(?:\.\d+)?)\s*%?\s+to\s+(\d+(?:\.\d+)?)\s*%?")
PCT_AFTER = re.compile(r"(?:a|an|by|of|is|was)?\s*(\d+(?:\.\d+)?)\s*(?:%|percent)\s*(gain|increase|improvement|reduction|decrease|drop|rise|higher|lower|fewer)?", re.I)
HIGHER_THAN = re.compile(r"(\d+(?:\.\d+)?)\s*%\s+(higher|lower|more|fewer|faster|slower)\s+than\s+(\d+(?:\.\d+)?)", re.I)
CITATION_BRACKET = re.compile(r"\[[^\]]{0,60}\]")
PAREN_YEAR = re.compile(r"\([^()]{0,80}?(?:19|20)\d{2}[a-z]?\)")
MASK_PATTERNS = [
    re.compile(r"```.*?```", re.S),
    re.compile(r"`[^`\n]+`"),
    re.compile(r"\$\$.*?\$\$", re.S),
    re.compile(r"(?<!\$)\$(?!\$)[^$\n]{1,200}\$(?!\$)"),
    re.compile(r"\\\[.*?\\\]", re.S),
]
PREFIX_SKIP = re.compile(r"(?:Fig(?:ure)?s?\.?|Tab(?:le)?s?\.?|Sec(?:tion)?s?\.?|Eq(?:uation)?s?\.?|Algorithm|Appendix|Chapter|step|Step|line|Line|version|v\.?|No\.)\s*$")
PVAL_SKIP = re.compile(r"(?:[pP]|α|alpha)\s*[<>=≈]\s*$")


def blank(m):
    return "".join("\n" if ch == "\n" else " " for ch in m.group(0))


def mask(text):
    out = text
    for pat in MASK_PATTERNS:
        out = pat.sub(blank, out)
    out = CITATION_BRACKET.sub(blank, out)
    out = PAREN_YEAR.sub(blank, out)
    return out


def line_starts(text):
    starts = [0]
    for m in re.finditer(r"\n", text):
        starts.append(m.end())
    return starts


def line_col(starts, offset):
    ln = bisect.bisect_right(starts, offset)
    return ln, offset - starts[ln - 1] + 1


# ------------------------------------------------------------- data values ----

def add_value(store, v, source, loc, column=""):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return
    if f != f or f in (float("inf"), float("-inf")):
        return
    store.append({"v": f, "source": source, "loc": loc, "column": column})


def load_csv(path, store):
    delim = "\t" if path.lower().endswith((".tsv", ".tab")) else ","
    try:
        with open(path, newline="", encoding="utf-8", errors="replace") as fh:
            rows = list(csv.reader(fh, delimiter=delim))
    except OSError as exc:
        return str(exc)
    if not rows:
        return None
    header = rows[0]
    for i, row in enumerate(rows[1:], start=2):
        for j, cell in enumerate(row):
            col = header[j].strip() if j < len(header) else f"col{j + 1}"
            for tok in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", str(cell).replace(",", "")):
                add_value(store, tok, path, f"{path}:{i}", col)
    return None


def load_json(path, store):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        return str(exc)

    def walk(node, p):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{p}.{k}" if p else str(k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{p}[{i}]")
        elif isinstance(node, (int, float)) and not isinstance(node, bool):
            add_value(store, node, path, p, p.split(".")[-1].split("[")[0])
        elif isinstance(node, str):
            for tok in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", node):
                add_value(store, tok, path, p, p.split(".")[-1].split("[")[0])
    walk(data, "")
    return None


def load_doc_tables(lines, store, path):
    """Markdown pipe tables inside the manuscript, as data."""
    header, block = None, False
    for i, line in enumerate(lines, start=1):
        s = line.strip()
        if s.startswith("|") and s.count("|") >= 2:
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            if not block:
                header, block = cells, True
                continue
            for j, cell in enumerate(cells):
                col = header[j] if header and j < len(header) else f"col{j + 1}"
                for tok in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", cell.replace(",", "")):
                    add_value(store, tok, path, f"{path}:{i}", col)
        else:
            block, header = False, None


# ----------------------------------------------------------- prose numbers ----

def abstract_range(lines):
    """Return (first_line, last_line) of the abstract, or None."""
    start = None
    for i, ln in enumerate(lines, start=1):
        low = ln.strip().lower()
        if re.fullmatch(r"(#{1,6}\s*)?(abstract|summary)\s*:?", low) or re.match(r"\\begin\{abstract\}", ln):
            start = i
            break
    if start is None:
        return None
    for j in range(start + 1, len(lines) + 1):
        ln = lines[j - 1]
        if re.match(r"\s*#{1,6}\s+\S", ln) or re.match(r"\s*\\(?:section|chapter|subsection)\*?\{", ln) \
                or re.match(r"\s*\d+\.?\s+[A-Z][a-z]", ln) or re.match(r"\s*\\end\{abstract\}", ln):
            return (start, j - 1)
    return (start, min(start + 25, len(lines)))


DELTA_CLAIM = re.compile(r"(?:a|an|by|of)\s+(\d+(?:\.\d+)?)\s*(?:%|percent)\s*(?:points?\s*)?(gain|increase|improvement|reduction|decrease|drop|rise|higher|lower|fewer)", re.I)


POINTS_CLAIM = re.compile(r"(\d+(?:\.\d+)?)\s*(?:percentage\s+)?(?:points?|pp)\b", re.I)


def derived_spans(masked):
    """Offsets of numbers that are stated differences, not values from a table."""
    spans = []
    for m in DELTA_CLAIM.finditer(masked):
        spans.append(m.span(1))
    for m in POINTS_CLAIM.finditer(masked):
        spans.append(m.span(1))
    for ft in FROM_TO.finditer(masked):
        seg = masked[ft.end():ft.end() + 90]
        pm = PCT_AFTER.search(seg)
        if pm:
            spans.append((ft.end() + pm.start(1), ft.end() + pm.end(1)))
    return spans


def prose_numbers(text, lines, table_lines, allow):
    masked = mask(text)
    starts = line_starts(text)
    derived = derived_spans(masked)
    out = []
    for m in NUM_RE.finditer(masked):
        raw, pct = m.group(1), m.group(2)
        off = m.start(1)
        ln, col = line_col(starts, off)
        if ln in table_lines:
            continue
        line_text = lines[ln - 1] if ln - 1 < len(lines) else ""
        if line_text.strip().startswith("#") or re.match(r"\s*\\(?:section|subsection|subsubsection)\{", line_text):
            continue
        before = masked[max(0, off - 18):off]
        if PREFIX_SKIP.search(before) or PVAL_SKIP.search(before):
            continue
        after = masked[m.end():m.end() + 1]
        if after and after.isalpha():
            continue
        if line_text.strip()[:1].isdigit() and re.match(r"\s*(?:\d+[.)])\s", line_text[:6]):
            if re.match(r"\s*\d+[.)]\s", line_text):
                continue
        token = raw.replace(",", "")
        try:
            val = float(token)
        except ValueError:
            continue
        if not pct and 1900 <= val <= 2099 and float(val).is_integer():
            continue
        if pct and re.search(r"(?:CI|confidence)", masked[m.end():m.end() + 14], re.I):
            continue
        if allow and any(re.search(a, line_text) for a in allow):
            continue
        decimals = len(token.split(".")[1]) if "." in token else 0
        is_derived = any(a <= off < b for a, b in derived)
        out.append({"value": val, "raw": raw.strip(), "percent": bool(pct), "decimals": decimals,
                    "derived": is_derived,
                    "line": ln, "col": col, "line_text": line_text.strip()[:240],
                    "offset": off, "token": token})
    return out


def matches(num, store, tol=None):
    t, pct = num["value"], num["percent"]
    eps = tol if tol else 0.5 * 10 ** (-num["decimals"]) + 1e-9
    forms = [(t, eps)]
    if pct:
        forms.append((t / 100.0, eps / 100.0))
    hits = []
    for item in store:
        for f, e in forms:
            if abs(item["v"] - f) <= e:
                hits.append(item)
                break
    return hits


def nearest(num, store, k=3):
    t = num["value"]
    scored = sorted(store, key=lambda it: abs(it["v"] - t) / max(abs(t), 1e-9))[:k]
    return [{"value": it["v"], "source": it["source"], "loc": it["loc"], "column": it["column"],
             "delta": round(abs(it["v"] - t), 6)} for it in scored]


def arithmetic(sentence, line, findings):
    """Recompute stated changes from the two values in the sentence."""
    ft = FROM_TO.search(sentence)
    if ft:
        a, b = float(ft.group(1)), float(ft.group(2))
        tail = sentence[ft.end():ft.end() + 90]
        text = sentence.strip()[:240]
        handled = False
        pm = PCT_AFTER.search(tail)
        if pm and a != 0:
            handled = True
            stated, word = float(pm.group(1)), (pm.group(2) or "").lower()
            rel = (b - a) / a * 100.0
            magnitude = abs(rel)
            down = word in ("reduction", "decrease", "drop", "lower", "fewer")
            up = word in ("gain", "increase", "improvement", "rise", "higher", "more")
            tol = max(0.05 * magnitude, 0.15)
            if abs(stated - (b - a)) <= 0.06 and abs(stated - magnitude) > tol:
                findings.append({"kind": "arithmetic", "severity": "HOLD", "line": line, "value": f"{stated:g}%",
                                 "text": text,
                                 "detail": f"{stated:g} is the change in points ({a:g} to {b:g}) written as a percentage; "
                                           f"the relative change is {magnitude:.2f}%"})
            elif abs(stated - magnitude) > tol:
                findings.append({"kind": "arithmetic", "severity": "HOLD", "line": line, "value": f"{stated:g}%",
                                 "text": text,
                                 "detail": f"({b:g} - {a:g}) / {a:g} = {rel:.2f}%, not {stated:g}%"})
            elif (down and b > a) or (up and b < a):
                findings.append({"kind": "arithmetic", "severity": "HOLD", "line": line, "value": f"{stated:g}%",
                                 "text": text,
                                 "detail": f"the text says {word or 'a change'}, but the values go from {a:g} to {b:g}"})
        if not handled:
            pm2 = POINTS_CLAIM.search(tail)
            if pm2:
                stated = float(pm2.group(1))
                if abs(stated - abs(b - a)) > 0.06:
                    findings.append({"kind": "arithmetic", "severity": "HOLD", "line": line,
                                     "value": f"{stated:g} points", "text": text,
                                     "detail": f"the change from {a:g} to {b:g} is {abs(b - a):g} points, not {stated:g}"})
    ht = HIGHER_THAN.search(sentence)
    if ht:
        a, word, b = float(ht.group(1)), ht.group(2).lower(), float(ht.group(3))
        if b != 0 and a != b:
            rel = abs(a - b) / abs(b) * 100.0
            stated = abs(a - b)
            if abs(stated - rel) > max(0.05 * rel, 0.5):
                findings.append({"kind": "arithmetic", "severity": "FIX", "line": line, "value": f"{a:g}%",
                                 "text": sentence.strip()[:240],
                                 "detail": f"'{a:g}% {word} than {b:g}' is a {rel:.1f}% relative change, but the two "
                                           f"numbers differ by {stated:g}; say which one you mean"})


def split_sentences(line):
    return [s for s in re.split(r"(?<=[.!?])\s+", line) if s.strip()]


def audit(doc, data_paths, use_doc_tables=True, allow=None, tol=None):
    try:
        with open(doc, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as exc:
        return None, [{"kind": "error", "detail": str(exc), "file": doc}]
    lines = text.split("\n")
    store, errors = [], []
    table_lines = set()
    if use_doc_tables:
        load_doc_tables(lines, store, doc)
        block = False
        for i, ln in enumerate(lines, start=1):
            if ln.strip().startswith("|"):
                table_lines.add(i)
                block = True
            elif block:
                block = False
    for p in data_paths:
        if not os.path.exists(p):
            errors.append({"kind": "error", "detail": f"data file not found: {p}", "file": p})
            continue
        ext = os.path.splitext(p)[1].lower()
        err = load_json(p, store) if ext == ".json" else load_csv(p, store)
        if err:
            errors.append({"kind": "error", "detail": f"{p}: {err}", "file": p})

    numbers = prose_numbers(text, lines, table_lines, allow)
    findings = []
    matched = 0
    ab = abstract_range(lines)
    body_text = "\n".join(lines[ab[1]:]) if ab else text
    body_masked = mask(body_text)

    for n in numbers:
        hits = matches(n, store, tol)
        if hits:
            matched += 1
            continue
        if n["derived"]:
            continue
        severity = "FIX" if (n["percent"] or n["decimals"] >= 1) else "INFO"
        findings.append({"kind": "unmatched", "severity": severity, "line": n["line"], "col": n["col"],
                         "file": doc, "text": n["line_text"], "value": n["raw"],
                         "detail": ("no table or data value rounds to this; nearest: " + "; ".join(
                             f"{c['value']:g} ({c['loc']}, {c['column']})" for c in nearest(n, store)))
                             if store else "no data files given; pass --data so numbers can be checked"})

    if ab:
        for n in numbers:
            if not (ab[0] <= n["line"] <= ab[1]):
                continue
            if not (n["percent"] or n["decimals"] >= 1):
                continue
            if re.search(rf"(?<![\d.]){re.escape(n['token'])}(?![\d])", body_masked):
                continue
            findings.append({"kind": "stale-abstract", "severity": "HOLD", "line": n["line"], "col": n["col"],
                             "file": doc, "text": n["line_text"], "value": n["raw"],
                             "detail": "appears in the abstract only; the body never repeats it, so check it "
                                       "against the current table"})

    for i, ln in enumerate(lines, start=1):
        if i in table_lines or ln.strip().startswith("#"):
            continue
        for sent in split_sentences(ln):
            arithmetic(sent, i, findings)

    findings.sort(key=lambda f: (f.get("line", 0), f.get("col", 0)))
    gate = "HOLD" if any(f.get("severity") == "HOLD" for f in findings) else (
        "FIX" if any(f.get("severity") == "FIX" for f in findings) else "PASS")
    summary = {"gate": gate, "file": doc, "numbers_checked": len(numbers), "matched": matched,
               "findings": findings, "errors": errors,
               "counts": {"unmatched": sum(1 for f in findings if f["kind"] == "unmatched" and f["severity"] != "INFO"),
                          "informational": sum(1 for f in findings if f["severity"] == "INFO"),
                          "stale-abstract": sum(1 for f in findings if f["kind"] == "stale-abstract"),
                          "arithmetic": sum(1 for f in findings if f["kind"] == "arithmetic")}}
    return summary, errors


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check manuscript numbers against tables and data.")
    ap.add_argument("doc")
    ap.add_argument("--data", action="append", default=[])
    ap.add_argument("--no-doc-tables", action="store_true")
    ap.add_argument("--allow", default=None, help="file of regexes; a line matching one is skipped")
    ap.add_argument("--tol", type=float, default=None)
    ap.add_argument("--show-info", action="store_true", help="also print unmatched integers (counts, epochs, sizes)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    allow = None
    if args.allow:
        try:
            with open(args.allow, encoding="utf-8") as fh:
                allow = [ln.strip() for ln in fh if ln.strip() and not ln.strip().startswith("#")]
        except OSError as exc:
            print(f"cannot read allow file: {exc}", file=sys.stderr)
            return 2

    summary, errors = audit(args.doc, args.data, not args.no_doc_tables, allow, args.tol)
    if summary is None:
        print(f"cannot read {args.doc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        for f in summary["findings"]:
            if f["severity"] == "INFO" and not args.show_info:
                continue
            print(f"{summary['file']}:{f.get('line', '?')}  {f['severity']:<4} {f['kind']:<15} {f.get('value', '')}")
            print(f"      {f['detail']}")
        for e in summary["errors"]:
            print(f"error: {e['detail']}")
        print(f"\nnumbers checked: {summary['numbers_checked']}, matched: {summary['matched']}, "
              f"unmatched: {summary['counts']['unmatched']}, "
              f"informational: {summary['counts']['informational']}, "
              f"stale abstract: {summary['counts']['stale-abstract']}, "
              f"arithmetic: {summary['counts']['arithmetic']}")
        print(f"gate: {summary['gate']}")
    if summary["errors"] and not summary["findings"]:
        return 2
    return 0 if summary["gate"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
