#!/usr/bin/env python3
"""slop-scan: find AI writing tells in academic prose, at the line, with a rewrite.

Reads .tex, .md, .txt and .rst. Skips comments, code blocks, verbatim blocks,
inline maths and citation commands, so every hit is prose.

Usage:
  python3 slopscan.py paper.md [more files...]
  python3 slopscan.py paper.md --min-confidence medium --json
  python3 slopscan.py --catalogue

Exit codes: 0 pass, 1 findings at or above the fail threshold, 2 bad input.
"""
import argparse
import bisect
import json
import re
import sys

# ---------------------------------------------------------------- masking ----

MASK_PATTERNS = [
    re.compile(r"\\begin\{(verbatim|lstlisting|comment|minted)\*?\}.*?\\end\{\1\*?\}", re.S),
    re.compile(r"```.*?```", re.S),
    re.compile(r"(?<!\\)%.*$", re.M),
    re.compile(r"\$\$.*?\$\$", re.S),
    re.compile(r"(?<!\$)\$(?!\$)[^$\n]{1,300}\$(?!\$)"),
    re.compile(r"\\\[.*?\\\]", re.S),
    re.compile(r"\\\(.*?\\\)", re.S),
    re.compile(r"\\cite[a-zA-Z]*\*?(\[[^\]]*\])*\{[^}]*\}"),
    re.compile(r"\\(?:ref|eqref|label|autoref|cref)\{[^}]*\}"),
    re.compile(r"\\url\{[^}]*\}"),
    re.compile(r"`[^`\n]+`"),
    re.compile(r"\]\([^)\s]+\)"),
]

ABBREV = ["e.g.", "i.e.", "et al.", "Fig.", "Figs.", "Eq.", "Eqs.", "vs.", "cf.",
          "approx.", "no.", "No.", "Sec.", "Tab.", "Ref.", "resp.", "Dr.", "al."]


def blank(m):
    return "".join("\n" if ch == "\n" else " " for ch in m.group(0))


def mask(text):
    out = text
    for pat in MASK_PATTERNS:
        out = pat.sub(blank, out)
    return out


def line_starts(text):
    starts = [0]
    for m in re.finditer(r"\n", text):
        starts.append(m.end())
    return starts


def line_col(starts, offset):
    ln = bisect.bisect_right(starts, offset)
    return ln, offset - starts[ln - 1] + 1


# ------------------------------------------------------------------ rules ----

def _phrase_rule(rid, category, confidence, mapping, note):
    keys = sorted(mapping, key=len, reverse=True)
    pat = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in keys) + r")\b", re.I)

    def rewrite(m):
        return mapping.get(m.group(0).lower().replace("  ", " "), mapping.get(m.group(0).lower(), ""))

    return {"id": rid, "category": category, "confidence": confidence,
            "pattern": pat, "rewrite": rewrite, "note": note}


RULES = [
    {"id": "R001", "category": "formulaic-contrast", "confidence": "high",
     "pattern": re.compile(r"\bnot (?:just|only|merely)\b[^.;!?]{1,90}?\bbut\b", re.I),
     "rewrite": lambda m: 'state the single claim with its evidence: "X is 3.1x faster at equal accuracy (Table 2)"',
     "note": "the not-just-but frame promises a contrast and usually delivers an adjective"},

    {"id": "R002", "category": "formulaic-contrast", "confidence": "medium",
     "pattern": re.compile(r"(?:^|[.!?]\s)(?:It|This|That)(?:'s| is| was)\s+not\s+[^.!?]{1,60}[.!?]\s+(?:It|This|That)(?:'s| is| was)\b", re.M),
     "rewrite": lambda m: "merge into one sentence that states the claim and what supports it",
     "note": "the negate-then-assert fragment pair"},

    {"id": "R003", "category": "empty-emphasis", "confidence": "medium",
     "pattern": re.compile(r"\b(?:very|extremely|incredibly|remarkably|really|truly|utterly|profoundly|highly)\b(?!\s+(?:unlikely|significant|correlated))|\bquite\b|\brather\b(?!\s+than)", re.I),
     "rewrite": lambda m: "cut the intensifier; if the degree matters, give the number",
     "note": "empty intensifier"},

    {"id": "R004", "category": "empty-emphasis", "confidence": "medium",
     "pattern": re.compile(r"\b(?:crucial|pivotal|paramount|groundbreaking|revolutionary|unprecedented|game-chang\w*|paradigm shift|cutting-edge|state-of-the-art|seamless|holistic|multifaceted|intricate|remarkable|vital)\b", re.I),
     "rewrite": lambda m: "replace with what the thing does, or the number that shows it",
     "note": "hype adjective; a claim with no measurement behind it"},

    {"id": "R005", "category": "empty-emphasis", "confidence": "low",
     "pattern": re.compile(r"\b(?:robust|comprehensive|novel|rich|powerful|flexible)\b", re.I),
     "rewrite": lambda m: "keep if it is a term of art and defined; otherwise name the property that holds",
     "note": "technical words that also work as filler; flagged only for a second look"},

    {"id": "R006", "category": "stock-phrasing", "confidence": "medium",
     "pattern": re.compile(r"\b(?:delve|leverage|utilize|utilise|elucidate|underscore|showcase|garner|tapestry|realm|myriad|plethora|testament|embark|foster|empower|streamline|landscape|ecosystem|synergy)\b", re.I),
     "rewrite": lambda m: {"delve": "study, examine", "leverage": "use", "utilize": "use", "utilise": "use",
                           "elucidate": "explain", "underscore": "show", "showcase": "show", "garner": "win, attract",
                           "tapestry": "cut it", "realm": "field, area", "myriad": "many", "plethora": "many",
                           "testament": "evidence", "embark": "start", "foster": "support, encourage",
                           "empower": "let, enable", "streamline": "simplify", "landscape": "field, area",
                           "ecosystem": "field", "synergy": "cut it"}.get(m.group(0).lower(), "use the plain word"),
     "note": "AI lexicon"},

    {"id": "R007", "category": "formulaic-contrast", "confidence": "high",
     "pattern": re.compile(r",\s+(?:highlighting|underscoring|emphasi[sz]ing|underlining|reflecting|showcasing|illustrating|signalling|signaling|cementing|solidifying)\b[^.!?]{0,90}", re.I),
     "rewrite": lambda m: "cut the clause; if it carries a claim, make it a sentence with evidence",
     "note": "participial significance tail"},

    {"id": "R008", "category": "padding", "confidence": "medium",
     "pattern": re.compile(r"\b(?:In summary|In conclusion|Overall|Taken together|Collectively|In essence)\b[^.!?]{0,140}?\b(?:demonstrat|show|highlight|underscor|suggest|indicat|reveal|confirm|establish)\w*", re.I),
     "rewrite": lambda m: "replace with the specific finding and its size (Table 2), or delete the sentence",
     "note": "summary sentence that adds nothing the reader does not already have"},

    {"id": "R009", "category": "padding", "confidence": "medium",
     "pattern": re.compile(r"\b(?:It is (?:worth|important|interesting) (?:noting|to note)|It should be noted|Notably|Importantly|Interestingly|Crucially)\b", re.I),
     "rewrite": lambda m: "delete the frame and start with the fact",
     "note": "meta-commentary"},

    {"id": "R010", "category": "rhythm", "confidence": "low",
     "pattern": re.compile(r"(?:^|[.!?]\s)(?:The (?:result|answer|reason|catch|problem)\?|Why\?|So what\?)", re.M),
     "rewrite": lambda m: "state it directly",
     "note": "self-posed question"},

    {"id": "R011", "category": "stock-phrasing", "confidence": "medium",
     "pattern": re.compile(r"\b(?:serves?|stands?|acts?|functions?) as\b", re.I),
     "rewrite": lambda m: 'use "is" unless the role is genuinely functional',
     "note": "the serves-as dodge"},

    {"id": "R012", "category": "stock-phrasing", "confidence": "low",
     "pattern": re.compile(r"\bfrom\s+(?:the\s+)?[a-z][a-z\-]{2,18}(?:\s+[a-z]{2,18})?\s+to\s+(?:the\s+)?[a-z][a-z\-]{2,18}(?:\s+[a-z]{2,18})?\b"),
     "rewrite": lambda m: "name both endpoints concretely, or drop the range",
     "note": "false range with no measurable endpoints"},

    _phrase_rule("R013", "padding", "medium", {
        "due to the fact that": "because",
        "in order to": "to",
        "a large number of": "many",
        "a small number of": "few",
        "prior to": "before",
        "in the event that": "if",
        "it should be noted that": "cut the phrase",
        "the fact that": "that",
        "with respect to": "for",
        "in terms of": "in, for",
        "a total of": "cut the phrase",
        "in close proximity to": "near",
        "has the ability to": "can",
        "is able to": "can",
        "make use of": "use",
        "on a daily basis": "daily",
        "in the absence of": "without",
        "for the purpose of": "to",
        "at this point in time": "now",
        "a majority of": "most",
    }, "wordiness pair with a one-word replacement"),

    {"id": "R014", "category": "rhythm", "confidence": "low",
     "pattern": re.compile(r"\b(?:efficien|scalab|robust|flexib|accura|reliab|interpretab|generalis|generaliz|transparen|reproducib|fair|usab|maintainab|extensib)\w*,\s+[a-z]\w*,\s+and\s+[a-z]\w*", re.I),
     "rewrite": lambda m: "cut to the one property you measured, or give a number for each",
     "note": "three abstract nouns in a row"},

    {"id": "R016", "category": "rhythm", "confidence": "low",
     "pattern": re.compile(r"(?:^|[.!?]\s)[A-Z][^.:!?]{6,70}:\s+[a-z]", re.M),
     "rewrite": lambda m: "write the sentence in full",
     "note": "colon reveal"},

    {"id": "R017", "category": "rhythm", "confidence": "medium",
     "pattern": re.compile(r"\b(?:Let us|Let's|Here's the thing|Consider the following|Imagine a world|Picture this)\b"),
     "rewrite": lambda m: "start with the substance",
     "note": "rhetorical scaffold"},

    {"id": "R018", "category": "stock-phrasing", "confidence": "high",
     "pattern": re.compile(r"\bplays? (?:a|an) (?:crucial|key|vital|important|significant|central|pivotal) role in\b", re.I),
     "rewrite": lambda m: 'name the action: "X sets the scale", "X removes the bias"',
     "note": "role-phrase that hides the verb"},

    {"id": "R019", "category": "stock-phrasing", "confidence": "medium",
     "pattern": re.compile(r"\b(?:paves? the way for|sheds? light on|opens? the door to|is a testament to|at the forefront of|in the realm of|a growing body of|stands? at the intersection of)\b", re.I),
     "rewrite": lambda m: {"paves the way for": "lets, enables", "pave the way for": "lets, enables",
                           "sheds light on": "shows, explains", "shed light on": "shows, explains",
                           "opens the door to": "allows", "open the door to": "allows",
                           "is a testament to": "shows", "at the forefront of": "among the first to",
                           "in the realm of": "in", "a growing body of": "several studies",
                           "stands at the intersection of": "combines", "stand at the intersection of": "combine"}.get(m.group(0).lower(), "say it plainly"),
     "note": "stock metaphor"},

    {"id": "R022", "category": "padding", "confidence": "low",
     "pattern": re.compile(r"\bthe \w{4,}(?:tion|ment|ance|ence) of the \w{4,}(?:tion|ment|ance|ence) of\b", re.I),
     "rewrite": lambda m: 'use a verb: "we optimised X for Y"',
     "note": "nominalisation chain"},
]

SENTENCE_RULES = [
    {"id": "R020", "category": "padding", "confidence": "medium",
     "note": "hedge stack: two or more hedges in one sentence",
     "rewrite": "keep the one hedge the evidence supports, drop the rest"},
    {"id": "R021", "category": "empty-emphasis", "confidence": "medium",
     "note": "significance claimed with no test named",
     "rewrite": "name the test and the statistic, or drop the word"},
]

HEDGES = re.compile(r"\b(?:may|might|could|possibly|potentially|perhaps|arguably|seemingly|apparently|likely|presumably|somewhat|tends? to|appears? to|suggests? that)\b", re.I)
TEST_WORDS = re.compile(r"(?:p\s*[<=>]\s*0?\.\d|P\s*=|confidence interval|\bCI\b|t-test|t test|ANOVA|Wilcoxon|Mann|chi-?squared|χ|bootstrap|permutation|effect size|Cohen|Hedges|Bonferroni|Holm|FDR|Tukey|Dunnett|Kruskal|Friedman|z-score|standard error|s\.e\.m\.|\bSE\b|Bayes factor)", re.I)


def sentences(masked):
    """Yield (start, end) spans of sentences, keeping offsets stable."""
    tmp = masked
    for ab in ABBREV:
        tmp = re.sub(re.escape(ab), ab.replace(".", "\u00b7"), tmp)
    spans = []
    for m in re.finditer(r"[^.!?\n]*(?:[.!?]+|\n{2,}|$)", tmp):
        s, e = m.span()
        while s < e and tmp[s] in " \t\n":
            s += 1
        if e - s >= 8 and re.search(r"[A-Za-z]{3}", tmp[s:e]):
            spans.append((s, e))
    return spans


def abstract_range(text):
    """Return (first_line, last_line) of the abstract, or None."""
    lines = text.split("\n")
    start = None
    for i, ln in enumerate(lines, 1):
        low = ln.strip().lower()
        if re.fullmatch(r"(#{1,6}\s*)?(abstract|summary)\s*:?", low) or re.match(r"\\begin\{abstract\}", ln):
            start = i
            break
        if re.match(r"\\abstract\{", ln):
            return (i, i + 6)
    if start is None:
        return None
    for j in range(start, len(lines) + 1):
        low = lines[j - 1].strip().lower()
        if j > start and (re.fullmatch(r"(#{1,6}\s*)?(introduction|1\.?\s+introduction|keywords)\s*:?", low)
                          or re.match(r"\\end\{abstract\}", lines[j - 1])
                          or re.match(r"\\section\{", lines[j - 1])):
            return (start, j - 1)
    return (start, min(start + 25, len(lines)))


# ------------------------------------------------------------------- scan ----

def scan_file(path, args):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as exc:
        return None, str(exc)
    masked = mask(text)
    starts = line_starts(text)
    findings = []
    per_rule = {}

    def add(rid, cat, conf, offset, span, rewrite, note, end=None):
        if CONF_ORDER[conf] < CONF_ORDER[args.min_confidence]:
            return
        if args.rules and rid not in args.rules:
            return
        if rid in args.ignore:
            return
        per_rule[rid] = per_rule.get(rid, 0) + 1
        if per_rule[rid] > args.max_per_rule:
            return
        ln, col = line_col(starts, offset)
        line_text = text.split("\n")[ln - 1].strip() if ln - 1 < len(text.split("\n")) else ""
        findings.append({"file": path, "line": ln, "col": col, "rule": rid, "category": cat,
                         "confidence": conf, "span": re.sub(r"\s+", " ", span).strip()[:200],
                         "line_text": line_text[:200], "rewrite": rewrite, "note": note})

    for rule in RULES:
        for m in rule["pattern"].finditer(masked):
            add(rule["id"], rule["category"], rule["confidence"], m.start(), m.group(0),
                rule["rewrite"](m), rule["note"])

    for (s, e) in sentences(masked):
        sent = masked[s:e]
        hedges = HEDGES.findall(sent)
        if len(hedges) >= 2:
            add("R020", "padding", "medium", s, sent.strip(), SENTENCE_RULES[0]["rewrite"], SENTENCE_RULES[0]["note"])
        if re.search(r"significan", sent, re.I) and not TEST_WORDS.search(sent):
            add("R021", "empty-emphasis", "medium", s, sent.strip(), SENTENCE_RULES[1]["rewrite"], SENTENCE_RULES[1]["note"])

    words = len(re.findall(r"\b[A-Za-z][A-Za-z'-]*\b", masked))
    dashes = [m.start() for m in re.finditer("\u2014", masked)]
    if dashes and words >= 200 and (len(dashes) * 1000.0 / words) > 2.0:
        ln, col = line_col(starts, dashes[0])
        findings.append({"file": path, "line": ln, "col": col, "rule": "R015", "category": "rhythm",
                         "confidence": "low", "span": f"{len(dashes)} em dashes in {words} words",
                         "line_text": "", "rewrite": "cut to at most two per thousand words; use a comma or a full stop",
                         "note": "em dash density"})

    ab = abstract_range(text)
    for f in findings:
        f["in_abstract"] = bool(ab and ab[0] <= f["line"] <= ab[1])
    findings.sort(key=lambda f: (f["line"], f["col"]))
    return findings, None


CONF_ORDER = {"low": 0, "medium": 1, "high": 2}


def catalogue():
    print("slop-scan rule catalogue\n")
    for r in RULES + SENTENCE_RULES:
        print(f"{r['id']}  {r['confidence']:<6} {r['category']:<20} {r['note']}")
    print("\nR015  low    rhythm               em dash density above two per thousand words")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find AI writing tells in academic prose.")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--min-confidence", default="medium", choices=["low", "medium", "high"])
    ap.add_argument("--fail-on", default="medium", choices=["low", "medium", "high", "never"])
    ap.add_argument("--rules", default="", help="comma-separated rule ids to keep")
    ap.add_argument("--ignore", default="", help="comma-separated rule ids to drop")
    ap.add_argument("--max-per-rule", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--catalogue", action="store_true")
    args = ap.parse_args(argv)

    if args.catalogue:
        catalogue()
        return 0
    if not args.files:
        ap.error("give at least one file, or --catalogue")

    args.rules = {r.strip().upper() for r in args.rules.split(",") if r.strip()}
    args.ignore = {r.strip().upper() for r in args.ignore.split(",") if r.strip()}

    all_findings, errors = [], []
    for path in args.files:
        found, err = scan_file(path, args)
        if err:
            errors.append((path, err))
            continue
        all_findings.extend(found)

    fail_level = {"never": 99, "low": 0, "medium": 1, "high": 2}[args.fail_on]
    failing = [f for f in all_findings if CONF_ORDER[f["confidence"]] >= fail_level]
    hold = [f for f in all_findings if f["confidence"] == "high" and f["in_abstract"]]
    gate = "HOLD" if hold else ("FIX" if failing else "PASS")

    if args.json:
        print(json.dumps({"gate": gate, "findings": all_findings, "errors": errors,
                          "counts": count_by_rule(all_findings)}, indent=2))
    else:
        for path in args.files:
            rows = [f for f in all_findings if f["file"] == path]
            print(f"\n{path}: {len(rows)} finding(s)")
            for f in rows:
                print(f"  {f['file']}:{f['line']}:{f['col']}  {f['rule']} {f['confidence']:<6} "
                      f"{f['category']:<18} \"{f['span']}\"")
                print(f"      -> {f['rewrite']}")
        if errors:
            print("\nerrors:")
            for p, e in errors:
                print(f"  {p}: {e}")
        counts = count_by_rule(all_findings)
        print("\nby rule: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())) if counts else "\nby rule: none")
        print(f"gate: {gate}" + (f" ({len(hold)} high-confidence finding(s) in the abstract)" if hold else ""))

    if errors and not all_findings:
        return 2
    return 0 if gate == "PASS" else 1


def count_by_rule(findings):
    out = {}
    for f in findings:
        out[f["rule"]] = out.get(f["rule"], 0) + 1
    return out


if __name__ == "__main__":
    sys.exit(main())
