#!/usr/bin/env python3
"""Zero-dependency Statistical Consistency (statcheck-style) & Manuscript Numerics Auditor.

Uses pure Python 3 standard library math (incomplete beta & incomplete gamma continued fractions)
to recompute two-tailed p-values from reported t, F, r, chi-square, and Z test statistics in
.md, .qmd, .tex, .typ, or .docx manuscripts—catching p-value mismatches, impossible statistics,
and formatting defects like 'p = .000'.

Usage:
    python scripts/stat_and_consistency_check.py path/to/manuscript.docx [--alpha 0.05] [--json]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any


# --- Pure-stdlib special functions (Lentz continued fraction) ---

def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-12
    fpmin = 1.0e-30
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def reg_inc_beta(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def reg_gamma_q(a: float, x: float) -> float:
    """Upper regularized incomplete gamma Q(a, x) = 1 - P(a, x) for chi-square p-values."""
    if x <= 0.0:
        return 1.0
    eps = 3.0e-12
    fpmin = 1.0e-30
    gln = math.lgamma(a)
    if x < a + 1.0:
        ap = a
        total = 1.0 / a
        delta = total
        for _ in range(200):
            ap += 1.0
            delta *= x / ap
            total += delta
            if abs(delta) < abs(total) * eps:
                break
        p = total * math.exp(-x + a * math.log(x) - gln)
        return max(0.0, 1.0 - p)
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / b
    h = d
    for i in range(1, 201):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < fpmin:
            d = fpmin
        c = b + an / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return max(0.0, min(1.0, math.exp(-x + a * math.log(x) - gln) * h))


def p_from_t(t_val: float, df: float) -> float:
    if df <= 0:
        return float("nan")
    x = df / (df + t_val * t_val)
    return reg_inc_beta(0.5 * df, 0.5, x)


def p_from_f(f_val: float, df1: float, df2: float) -> float:
    if f_val < 0 or df1 <= 0 or df2 <= 0:
        return float("nan")
    if f_val == 0:
        return 1.0
    x = df2 / (df2 + df1 * f_val)
    return reg_inc_beta(0.5 * df2, 0.5 * df1, x)


def p_from_r(r_val: float, df: float) -> float:
    if abs(r_val) >= 1.0 or df <= 0:
        return 0.0 if abs(r_val) == 1.0 else float("nan")
    t_val = abs(r_val) * math.sqrt(df / (1.0 - r_val * r_val))
    return p_from_t(t_val, df)


def p_from_chi2(chi2_val: float, df: float) -> float:
    if chi2_val < 0 or df <= 0:
        return float("nan")
    return reg_gamma_q(0.5 * df, 0.5 * chi2_val)


def p_from_z(z_val: float) -> float:
    return math.erfc(abs(z_val) / math.sqrt(2.0))


def parse_num(s: str) -> float:
    # Support both English '0.05' and Indonesian '0,05'
    return float(s.strip().replace(",", "."))


def read_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        with zipfile.ZipFile(path, "r") as zf:
            root = ET.fromstring(zf.read("word/document.xml"))
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        return "\n".join(
            "".join(t.text or "" for t in p.findall(".//w:t", ns))
            for p in root.findall(".//w:p", ns)
        )
    return path.read_text(encoding="utf-8", errors="replace")


# Regex patterns for standard statistical test reporting
PATTERNS = [
    (
        "t",
        re.compile(
            r"\bt\s*\(\s*(\d+(?:[.,]\d+)?)\s*\)\s*=\s*([+-]?\d+(?:[.,]\d+)?)\s*[,;]\s*p\s*([=<>≤≥])\s*([+-]?\d*[.,]\d+)",
            re.IGNORECASE,
        ),
    ),
    (
        "F",
        re.compile(
            r"\bF\s*\(\s*(\d+(?:[.,]\d+)?)\s*[,;]\s*(\d+(?:[.,]\d+)?)\s*\)\s*=\s*([+-]?\d+(?:[.,]\d+)?)\s*[,;]\s*p\s*([=<>≤≥])\s*([+-]?\d*[.,]\d+)",
            re.IGNORECASE,
        ),
    ),
    (
        "r",
        re.compile(
            r"\br\s*\(\s*(\d+)\s*\)\s*=\s*([+-]?\d*[.,]\d+)\s*[,;]\s*p\s*([=<>≤≥])\s*([+-]?\d*[.,]\d+)",
            re.IGNORECASE,
        ),
    ),
    (
        "chi2",
        re.compile(
            r"(?:χ2|χ\^2|chi-square|\\chi\^2)\s*\(\s*(?:df\s*=\s*)?(\d+)(?:\s*,\s*[Nn]\s*=\s*\d+)?\s*\)\s*=\s*([+-]?\d+(?:[.,]\d+)?)\s*[,;]\s*p\s*([=<>≤≥])\s*([+-]?\d*[.,]\d+)",
            re.IGNORECASE,
        ),
    ),
    (
        "Z",
        re.compile(
            r"\b[Zz]\s*=\s*([+-]?\d+(?:[.,]\d+)?)\s*[,;]\s*p\s*([=<>≤≥])\s*([+-]?\d*[.,]\d+)",
        ),
    ),
]

ZERO_P_RE = re.compile(r"\bp\s*=\s*0?[.,]000+\b", re.IGNORECASE)


def evaluate_match(kind: str, groups: tuple[str, ...], raw: str, alpha: float) -> dict[str, Any]:
    issue: list[str] = []
    if kind == "t":
        df, stat, op, p_rep = parse_num(groups[0]), parse_num(groups[1]), groups[2], parse_num(groups[3])
        p_calc = p_from_t(stat, df)
    elif kind == "F":
        df1, df2, stat, op, p_rep = (
            parse_num(groups[0]),
            parse_num(groups[1]),
            parse_num(groups[2]),
            groups[3],
            parse_num(groups[4]),
        )
        if stat < 0:
            issue.append("Negative F statistic is impossible.")
        p_calc = p_from_f(stat, df1, df2)
    elif kind == "r":
        df, stat, op, p_rep = parse_num(groups[0]), parse_num(groups[1]), groups[2], parse_num(groups[3])
        if abs(stat) > 1.0:
            issue.append(f"Correlation |r| = {abs(stat)} exceeds 1.0 (impossible).")
        p_calc = p_from_r(stat, df)
    elif kind == "chi2":
        df, stat, op, p_rep = parse_num(groups[0]), parse_num(groups[1]), groups[2], parse_num(groups[3])
        if stat < 0:
            issue.append("Negative chi-square statistic is impossible.")
        p_calc = p_from_chi2(stat, df)
    else:  # Z
        stat, op, p_rep = parse_num(groups[0]), groups[1], parse_num(groups[2])
        p_calc = p_from_z(stat)

    if p_rep < 0 or p_rep > 1.0:
        issue.append(f"Reported p-value ({p_rep}) is outside [0, 1].")

    if not math.isnan(p_calc):
        rep_sig = (p_rep < alpha) if op in {"<", "≤"} else (p_rep <= alpha if op == "=" else False)
        calc_sig = p_calc <= alpha
        if rep_sig != calc_sig:
            issue.append(
                f"DECISION MISMATCH at alpha={alpha}: reported '{op} {p_rep}' implies "
                f"{'significant' if rep_sig else 'non-significant'}, but recomputed two-tailed p = {p_calc:.4g} "
                f"(check if test was one-tailed or statistic/df has a typo)."
            )
        elif op == "=" and abs(p_calc - p_rep) > 0.02:
            issue.append(
                f"Numeric p-value drift: reported p = {p_rep}, recomputed two-tailed p = {p_calc:.4f}."
            )

    return {
        "expression": raw.strip(),
        "test": kind,
        "reported_p": p_rep,
        "operator": op,
        "recomputed_two_tailed_p": None if math.isnan(p_calc) else round(p_calc, 6),
        "issues": issue,
    }


def audit_manuscript_stats(path: Path, alpha: float = 0.05) -> dict[str, Any]:
    text = read_text(path)
    checked: list[dict[str, Any]] = []
    for kind, regex in PATTERNS:
        for m in regex.finditer(text):
            checked.append(evaluate_match(kind, m.groups(), m.group(0), alpha))

    zero_p_hits = [m.group(0) for m in ZERO_P_RE.finditer(text)]
    sample_mentions = re.findall(r"\b[Nn]\s*=\s*(\d[\d.,]*)", text)

    warnings: list[str] = []
    if zero_p_hits:
        warnings.append(
            f"Found {len(zero_p_hits)} instance(s) of '{zero_p_hits[0]}' — never write p = .000; report 'p < .001' (or 'p < 0,001')."
        )
    flagged = [c for c in checked if c["issues"]]
    if flagged:
        warnings.append(f"{len(flagged)} of {len(checked)} parsed statistical test(s) showed discrepancies.")

    return {
        "file": str(path),
        "tests_parsed": len(checked),
        "tests_flagged": len(flagged),
        "zero_p_formatting_errors": len(zero_p_hits),
        "sample_size_mentions": sample_mentions[:20],
        "warnings": warnings,
        "results": checked,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Statcheck-style statistical consistency auditor.")
    parser.add_argument("manuscript", type=Path, help="Path to .md, .qmd, .tex, .typ, or .docx")
    parser.add_argument("--alpha", type=float, default=0.05, help="Significance threshold (default 0.05)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.manuscript.exists():
        print(f"ERROR: File not found: {args.manuscript}", file=sys.stderr)
        return 1

    rep = audit_manuscript_stats(args.manuscript, args.alpha)
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0

    print(f"# Statistical Consistency Audit: `{args.manuscript.name}`\n")
    print(f"- **Statistical Tests Parsed (`t, F, r, chi2, Z`):** `{rep['tests_parsed']}`")
    print(f"- **Flagged Discrepancies:** `{rep['tests_flagged']}`")
    print(f"- **`p = .000` Formatting Errors:** `{rep['zero_p_formatting_errors']}`")
    if rep["sample_size_mentions"]:
        print(f"- **Detected `N =` / `n =` Mentions (verify consistency across Abstract & Tables):** `{', '.join(rep['sample_size_mentions'])}`")

    if rep["warnings"]:
        print("\n## Warnings")
        for w in rep["warnings"]:
            print(f"- [!] {w}")

    if rep["results"]:
        print("\n## Parsed Test Results")
        for r in rep["results"]:
            status = "FLAG" if r["issues"] else "OK"
            print(f"- **[{status}]** `{r['expression']}` -> recomputed two-tailed `p = {r['recomputed_two_tailed_p']}`")
            for iss in r["issues"]:
                print(f"  - {iss}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
