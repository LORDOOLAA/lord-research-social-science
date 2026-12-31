#!/usr/bin/env python3
"""recompute.py - do the arithmetic a paper asks a reader to trust.

The statistics checklist already says that arithmetic you can do from the paper
is worth doing. This runs it. Give it the numbers the paper reports and it
computes what they imply, prints the arithmetic, and exits 1 when a reported
value does not follow from the values it was derived from.

Usage
  recompute.py CHECKS.json [--json]
  recompute.py --self-test

CHECKS.json
  {"checks": [
    {"kind": "p_from_statistic", "id": "T2a", "where": "Table 2, row 1",
     "test": "t", "statistic": 2.31, "df": 14, "sided": 2, "p": "0.037"},
    {"kind": "percent", "id": "R1", "count": 2256, "total": 5760, "percent": "39"},
    {"kind": "sign_test", "id": "R2", "positive": 13, "n": 15, "sided": 1, "p": "0.004"},
    {"kind": "sem", "id": "F2", "sd": 0.10, "n": 10, "sem": "0.032"},
    {"kind": "ci", "id": "F2b", "sd": 0.10, "n": 10, "level": 95, "half_width": "0.072"},
    {"kind": "df", "id": "T3", "design": "anova_oneway", "n": [10, 10, 10, 10], "df": [3, 36]},
    {"kind": "sum", "id": "T4", "parts": [34.4, 11.0, 2.8], "total": 100}
  ]}

A reported value may be a number or a string with an operator ("<0.001", ">0.5"),
and an inequality passes only when the computed value satisfies it.

Exit 1 when at least one check fails, 0 when all pass. The output is the
arithmetic, so a reader can check it without trusting it.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys


# ---------------------------------------------------------------- distributions
# No scipy in a reviewer's environment, so the four distributions a paper's
# test statistics need are computed here from the regularised incomplete beta
# and gamma functions, to about 1e-10.

def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for the incomplete beta function (Lentz's method)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 400):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    """Regularised incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def gammainc_upper(s: float, x: float) -> float:
    """Regularised upper incomplete gamma Q(s, x)."""
    if x <= 0.0:
        return 1.0
    if x < s + 1.0:                       # series for P, then 1 - P
        term = total = 1.0 / s
        ap = s
        for _ in range(1000):
            ap += 1.0
            term *= x / ap
            total += term
            if abs(term) < abs(total) * 1e-15:
                break
        return 1.0 - total * math.exp(-x + s * math.log(x) - math.lgamma(s))
    tiny = 1e-300                          # continued fraction for Q
    b = x + 1.0 - s
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - s)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return math.exp(-x + s * math.log(x) - math.lgamma(s)) * h


def p_two_sided_t(t: float, df: float) -> float:
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def p_two_sided_z(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def p_upper_chi2(x: float, df: float) -> float:
    return gammainc_upper(df / 2.0, x / 2.0)


def p_upper_f(f: float, df1: float, df2: float) -> float:
    if f <= 0:
        return 1.0
    return betainc(df2 / 2.0, df1 / 2.0, df2 / (df2 + df1 * f))


def t_critical(level: float, df: float) -> float:
    """Two-sided critical value by bisection on the t survival function."""
    target = 1.0 - level
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if p_two_sided_t(mid, df) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


# ---------------------------------------------------------------------- parsing

NUM = re.compile(r"-?\d+(?:\.\d+)?")


def as_number(value, field: str) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    m = NUM.search(str(value).replace(",", "").replace("{,}", ""))
    if not m:
        raise ValueError(f"{field}: no number in {value!r}")
    return float(m.group(0))


def as_comparison(value):
    """Return (operator, number). '<0.001' means the computed value must be below it."""
    if isinstance(value, (int, float)):
        return "=", float(value)
    text = str(value).strip()
    for op in ("<=", ">=", "<", ">"):
        if text.startswith(op):
            return op, as_number(text[len(op):], "reported")
    return "=", as_number(text, "reported")


def agree(computed: float, reported, tolerance: float) -> tuple[bool, str]:
    op, value = as_comparison(reported)
    if op == "=":
        ok = abs(computed - value) <= tolerance
        return ok, f"reported {value:g}, computed {computed:.6g}, difference {abs(computed - value):.2g}"
    if op == "<":
        ok = computed < value
    elif op == "<=":
        ok = computed <= value
    elif op == ">":
        ok = computed > value
    else:
        ok = computed >= value
    return ok, f"reported {op}{value:g}, computed {computed:.6g}"


def decimals(value) -> int:
    """How many decimals the paper printed, so the tolerance can match it."""
    if isinstance(value, (int, float)):
        text = repr(float(value))
    else:
        text = str(value)
    if "." not in text:
        return 0
    return len(text.split(".")[1])


def rounding_tolerance(value, scale: float = 1.0) -> float:
    """Half a unit in the last printed place, plus a little for the next digit."""
    d = decimals(value)
    return 0.5 * 10 ** (-d) * scale + 1e-12


# ----------------------------------------------------------------------- checks

def check_p_from_statistic(c: dict) -> dict:
    test = str(c["test"]).lower()
    stat = as_number(c["statistic"], "statistic")
    sided = int(c.get("sided", 2))
    if test in ("t", "z"):
        if test == "t":
            df = as_number(c["df"], "df")
            two = p_two_sided_t(stat, df)
        else:
            df = None
            two = p_two_sided_z(stat)
        computed = two if sided == 2 else two / 2.0
        detail = f"{test} = {stat:g}" + (f", df = {df:g}" if df is not None else "") + f", {sided}-sided"
    elif test == "chi2":
        df = as_number(c["df"], "df")
        tail = str(c.get("tail", "upper")).lower()
        computed = p_upper_chi2(stat, df)
        if tail == "lower":               # a sample variance below the null, as in an SD check
            computed = 1.0 - computed
        detail = f"chi2 = {stat:g}, df = {df:g}, {tail} tail"
    elif test == "f":
        df = c["df"]
        df1, df2 = (as_number(x, "df") for x in (df if isinstance(df, list) else [df]))
        tail = str(c.get("tail", "upper")).lower()
        computed = p_upper_f(stat, df1, df2)
        if tail == "lower":
            computed = 1.0 - computed
        detail = f"F = {stat:g}, df = ({df1:g}, {df2:g}), {tail} tail"
    else:
        raise ValueError(f"unknown test {test!r}; use t, z, chi2 or F")
    tol = float(c.get("tolerance", max(rounding_tolerance(c["p"]), 0.0005)))
    ok, why = agree(computed, c["p"], tol)
    return {"computed": computed, "ok": ok, "detail": f"{detail} -> p = {computed:.4g}; {why}"}


def check_percent(c: dict) -> dict:
    count = as_number(c["count"], "count")
    total = as_number(c["total"], "total")
    computed = 100.0 * count / total
    tol = float(c.get("tolerance", max(rounding_tolerance(c["percent"]), 0.05)))
    ok, why = agree(computed, c["percent"], tol)
    return {"computed": computed,
            "ok": ok,
            "detail": f"{count:g} of {total:g} = {computed:.4g}%; {why} percentage points"}


def check_sem(c: dict) -> dict:
    sd = as_number(c["sd"], "sd")
    n = as_number(c["n"], "n")
    computed = sd / math.sqrt(n)
    tol = float(c.get("tolerance", max(rounding_tolerance(c["sem"]), 1e-12)))
    ok, why = agree(computed, c["sem"], tol)
    return {"computed": computed,
            "ok": ok,
            "detail": f"SD {sd:g} / sqrt(n = {n:g}) = {computed:.6g}; {why}"}


def check_ci(c: dict) -> dict:
    sd = as_number(c["sd"], "sd")
    n = as_number(c["n"], "n")
    level = float(c.get("level", 95)) / 100.0
    df = n - 1
    crit = t_critical(level, df)
    computed = crit * sd / math.sqrt(n)
    normal = 1.959963985 * sd / math.sqrt(n)
    tol = float(c.get("tolerance", max(rounding_tolerance(c["half_width"]), 1e-12)))
    ok, why = agree(computed, c["half_width"], tol)
    return {"computed": computed,
            "ok": ok,
            "detail": (f"{level:.0%} t({df:g}) = {crit:.4g}, half-width {crit:.4g} * {sd:g} / sqrt({n:g}) "
                       f"= {computed:.6g} (normal approximation {normal:.6g}); {why}")}


def binomial_tail(k: int, n: int, p: float = 0.5) -> float:
    """P(X >= k) for X ~ Binomial(n, p), the one-sided sign test."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def check_sign_test(c: dict) -> dict:
    positive = int(as_number(c["positive"], "positive"))
    n = int(as_number(c["n"], "n"))
    sided = int(c.get("sided", 1))
    k = positive if positive >= n - positive else n - positive
    one = binomial_tail(k, n)
    computed = one if sided == 1 else min(1.0, 2 * one)
    tol = float(c.get("tolerance", max(rounding_tolerance(c["p"]), 0.0005)))
    ok, why = agree(computed, c["p"], tol)
    return {"computed": computed, "ok": ok,
            "detail": (f"{positive} of {n} in the predicted direction, one-sided sign test "
                       f"P(X >= {k}) = {one:.4g} (two-sided {min(1.0, 2 * one):.4g}); {why}")}


def check_df(c: dict) -> dict:
    design = str(c["design"]).lower()
    ns = [as_number(x, "n") for x in c["n"]]
    if design == "t_paired":
        computed = [ns[0] - 1]
        detail = f"paired t on n = {ns[0]:g}"
    elif design == "t_independent":
        computed = [ns[0] + ns[1] - 2]
        detail = f"independent t on n = {ns[0]:g} and {ns[1]:g}"
    elif design == "anova_oneway":
        computed = [len(ns) - 1, sum(ns) - len(ns)]
        detail = f"one-way ANOVA over {len(ns)} groups, N = {sum(ns):g}"
    elif design == "f_ratio":
        computed = [ns[0] - 1, ns[1] - 1]
        detail = f"variance ratio of two samples, n = {ns[0]:g} over n = {ns[1]:g}"
    elif design == "chi2_contingency":
        rows, cols = ns[0], ns[1]
        computed = [(rows - 1) * (cols - 1)]
        detail = f"{rows:g} x {cols:g} contingency table"
    else:
        raise ValueError(f"unknown design {design!r}")
    reported = c["df"] if isinstance(c["df"], list) else [c["df"]]
    reported = [as_number(x, "df") for x in reported]
    ok = len(reported) == len(computed) and all(abs(r - x) < 1e-9 for r, x in zip(reported, computed))
    shown = ", ".join(f"{x:g}" for x in computed)
    return {"computed": computed, "ok": ok,
            "detail": f"{detail} -> df = ({shown}); reported ({', '.join(f'{r:g}' for r in reported)})"}


def check_sum(c: dict) -> dict:
    parts = [as_number(x, "part") for x in c["parts"]]
    total = as_number(c["total"], "total")
    computed = sum(parts)
    tol = float(c.get("tolerance", 0.05 * len(parts)))
    ok = abs(computed - total) <= tol
    return {"computed": computed, "ok": ok,
            "detail": (f"{' + '.join(f'{p:g}' for p in parts)} = {computed:.6g}; "
                       f"stated total {total:g}, difference {computed - total:+.4g} (tolerance {tol:g})")}


KINDS = {
    "p_from_statistic": check_p_from_statistic,
    "percent": check_percent,
    "sign_test": check_sign_test,
    "sem": check_sem,
    "ci": check_ci,
    "df": check_df,
    "sum": check_sum,
}


def run(doc: dict) -> list[dict]:
    out = []
    for c in doc.get("checks", []):
        kind = str(c.get("kind", "")).lower()
        if kind not in KINDS:
            raise ValueError(f"check {c.get('id', '?')}: unknown kind {kind!r}; use {', '.join(sorted(KINDS))}")
        try:
            result = KINDS[kind](c)
        except (KeyError, ValueError, ZeroDivisionError) as exc:
            result = {"computed": None, "ok": False, "detail": f"could not compute: {exc}"}
        out.append({"id": c.get("id", "?"), "where": c.get("where", ""), "kind": kind, **result})
    return out


# --------------------------------------------------------------------- self test

def self_test() -> int:
    """Known values from the tables, so a broken distribution function is caught."""
    cases = [
        # (computed, expected, tolerance, label)
        (p_two_sided_t(2.144787, 14), 0.05, 2e-4, "t(14) = 2.145 two-sided"),
        (p_two_sided_z(1.959964), 0.05, 2e-5, "z = 1.96 two-sided"),
        (p_upper_chi2(3.841459, 1), 0.05, 2e-4, "chi2(1) = 3.841"),
        (p_upper_chi2(18.307, 10), 0.05, 2e-4, "chi2(10) = 18.307"),
        (p_upper_f(3.287382, 3, 15), 0.05, 2e-4, "F(3,15) = 3.287"),
        (p_two_sided_t(2.31, 14), 0.03669, 2e-4, "t(14) = 2.31 two-sided"),
        (t_critical(0.95, 9), 2.262157, 1e-3, "t critical 95%, df 9"),
        (betainc(2, 3, 0.4), 0.5248, 5e-4, "I_0.4(2,3)"),
        (gammainc_upper(3, 6), 0.0619688, 5e-6, "Q(3, 6)"),
    ]
    failures = 0
    for got, want, tol, label in cases:
        ok = abs(got - want) <= tol
        failures += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'} {label}: computed {got:.6g}, expected {want:g}")

    doc = {"checks": [
        {"kind": "p_from_statistic", "id": "t-ok", "test": "t", "statistic": 2.31, "df": 14,
         "sided": 2, "p": "0.037"},
        {"kind": "p_from_statistic", "id": "t-bad", "test": "t", "statistic": 2.31, "df": 14,
         "sided": 2, "p": "0.004"},
        {"kind": "p_from_statistic", "id": "chi2-lt", "test": "chi2", "statistic": 3.841, "df": 1,
         "p": "<0.001"},
        {"kind": "percent", "id": "pct-ok", "count": 2256, "total": 5760, "percent": "39"},
        {"kind": "percent", "id": "pct-bad", "count": 2, "total": 5, "percent": "25"},
        {"kind": "sign_test", "id": "sign-ok", "positive": 15, "n": 16, "p": "0.0003"},
        {"kind": "sign_test", "id": "sign-bad", "positive": 10, "n": 16, "p": "0.0003"},
        {"kind": "p_from_statistic", "id": "chi2-lower", "test": "chi2", "statistic": 1.438,
         "df": 3, "tail": "lower", "p": "0.30"},
        {"kind": "sem", "id": "sem-ok", "sd": 0.10, "n": 10, "sem": "0.032"},
        {"kind": "sem", "id": "sem-bad", "sd": 0.10, "n": 10, "sem": "0.010"},
        {"kind": "ci", "id": "ci-ok", "sd": 0.10, "n": 10, "half_width": "0.072"},
        {"kind": "df", "id": "df-ok", "design": "anova_oneway", "n": [10, 10, 10, 10], "df": [3, 36]},
        {"kind": "df", "id": "df-bad", "design": "t_independent", "n": [16, 16], "df": [16]},
        {"kind": "df", "id": "df-fratio", "design": "f_ratio", "n": [16, 4], "df": [15, 3]},
        {"kind": "sum", "id": "sum-ok", "parts": [40, 30, 20, 10], "total": 100},
        {"kind": "sum", "id": "sum-bad", "parts": [34.4, 11.0, 2.8], "total": 100},
    ]}
    want_ok = {"t-ok": True, "t-bad": False, "chi2-lt": False, "pct-ok": True, "pct-bad": False,
               "sign-ok": True, "sign-bad": False, "chi2-lower": True,
               "sem-ok": True, "sem-bad": False, "ci-ok": True, "df-ok": True, "df-bad": False, "df-fratio": True,
               "sum-ok": True, "sum-bad": False}
    for r in run(doc):
        ok = r["ok"] is want_ok[r["id"]]
        failures += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'} check {r['id']}: {r['detail']}")
    print(f"self-test: {'pass' if not failures else f'{failures} failure(s)'}")
    return 0 if not failures else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("checks", nargs="?", help="JSON file of checks")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.checks:
        ap.error("give a CHECKS.json file, or --self-test")

    doc = json.load(open(args.checks, encoding="utf-8"))
    results = run(doc)
    failed = [r for r in results if not r["ok"]]
    if args.json:
        print(json.dumps({"results": results, "failed": len(failed)}, indent=1))
    else:
        for r in results:
            print(f"{'pass' if r['ok'] else 'FAIL'}  {r['id']:<8} {r['kind']:<16} {r['detail']}")
        print(f"{len(failed)} of {len(results)} check(s) failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
