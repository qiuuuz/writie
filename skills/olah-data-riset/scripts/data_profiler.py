#!/usr/bin/env python3
"""Zero-dependency Research CSV Data Profiler & Psychometric Cronbach's Alpha Calculator.

Uses ONLY Python 3 standard library (csv, math, statistics, json) to audit raw user datasets
before hypothesis testing: row counts, missingness, descriptive stats (mean, SD, median, IQR,
skewness), Pearson correlation matrix, and Cronbach's alpha on specified Likert items.

Usage:
    python scripts/data_profiler.py data/survey.csv
    python scripts/data_profiler.py data/survey.csv --alpha-cols X1_1,X1_2,X1_3,X1_4
    python scripts/data_profiler.py data/survey.csv --corr --json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any


def try_float(val: str) -> float | None:
    s = val.strip()
    if not s or s.lower() in {"na", "n/a", "null", "none", "nan", "-"}:
        return None
    # Handle Indonesian comma decimals safely when single comma and no dot
    if "," in s and "." not in s:
        s = s.replace(",", ".")
    try:
        v = float(s)
        return None if (math.isnan(v) or math.isinf(v)) else v
    except ValueError:
        return None


def quantile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    if n == 1:
        return sorted_vals[0]
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def sample_skewness(vals: list[float], mean: float, sd: float) -> float | None:
    n = len(vals)
    if n < 3 or sd == 0:
        return None
    m3 = sum(((x - mean) / sd) ** 3 for x in vals)
    return round((n / ((n - 1) * (n - 2))) * m3, 3)


def pearson_r(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return None
    return round(num / (dx * dy), 4)


def cronbach_alpha(rows: list[dict[str, str]], cols: list[str]) -> dict[str, Any]:
    complete: list[list[float]] = []
    for row in rows:
        vals = [try_float(row.get(c, "")) for c in cols]
        if all(v is not None for v in vals):
            complete.append([v for v in vals if v is not None])
    k = len(cols)
    n = len(complete)
    if k < 2 or n < 3:
        return {"items": cols, "n_complete": n, "alpha": None, "note": "Need >=2 items and >=3 complete rows."}

    item_vars = [statistics.variance([r[j] for r in complete]) for j in range(k)]
    totals = [sum(r) for r in complete]
    total_var = statistics.variance(totals)
    if total_var == 0:
        return {"items": cols, "n_complete": n, "alpha": None, "note": "Zero total variance."}

    alpha = (k / (k - 1)) * (1.0 - (sum(item_vars) / total_var))
    verdict = "Reliable (>= 0.70)" if alpha >= 0.70 else "Marginal/Low (< 0.70)"
    return {
        "items": cols,
        "k_items": k,
        "n_complete": n,
        "cronbach_alpha": round(alpha, 4),
        "interpretation": verdict,
    }


def profile_csv(path: Path, alpha_cols: list[str] | None, include_corr: bool) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        sample = fh.read(4096)
        fh.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(fh, dialect=dialect)
        headers = reader.fieldnames or []
        rows = list(reader)

    n_rows = len(rows)
    col_reports: list[dict[str, Any]] = []
    numeric_cols: dict[str, list[float | None]] = {}

    for col in headers:
        raw_vals = [r.get(col, "") for r in rows]
        non_empty = [v.strip() for v in raw_vals if v is not None and v.strip() != ""]
        missing = n_rows - len(non_empty)
        parsed = [try_float(v) for v in raw_vals]
        nums = [v for v in parsed if v is not None]

        if non_empty and (len(nums) / len(non_empty)) >= 0.85:
            numeric_cols[col] = parsed
            s_nums = sorted(nums)
            mean = statistics.mean(s_nums)
            sd = statistics.stdev(s_nums) if len(s_nums) > 1 else 0.0
            med = statistics.median(s_nums)
            q1 = quantile(s_nums, 0.25)
            q3 = quantile(s_nums, 0.75)
            col_reports.append(
                {
                    "column": col,
                    "type": "numeric",
                    "n_valid": len(nums),
                    "missing": missing,
                    "mean": round(mean, 4),
                    "sd": round(sd, 4),
                    "min": round(s_nums[0], 4),
                    "q1": round(q1, 4),
                    "median": round(med, 4),
                    "q3": round(q3, 4),
                    "iqr": round(q3 - q1, 4),
                    "max": round(s_nums[-1], 4),
                    "skewness": sample_skewness(s_nums, mean, sd),
                }
            )
        else:
            freq: dict[str, int] = {}
            for v in non_empty:
                freq[v] = freq.get(v, 0) + 1
            top = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)[:5]
            col_reports.append(
                {
                    "column": col,
                    "type": "categorical",
                    "n_valid": len(non_empty),
                    "missing": missing,
                    "unique": len(freq),
                    "top_values": [{"value": k, "count": c} for k, c in top],
                }
            )

    report: dict[str, Any] = {
        "file": str(path),
        "rows": n_rows,
        "columns": len(headers),
        "profile": col_reports,
    }

    if alpha_cols:
        missing_cols = [c for c in alpha_cols if c not in headers]
        if missing_cols:
            report["cronbach_alpha"] = {"error": f"Unknown column(s): {', '.join(missing_cols)}"}
        else:
            report["cronbach_alpha"] = cronbach_alpha(rows, alpha_cols)

    if include_corr and len(numeric_cols) >= 2:
        num_names = list(numeric_cols.keys())[:15]
        matrix: dict[str, dict[str, float | None]] = {}
        for c1 in num_names:
            matrix[c1] = {}
            for c2 in num_names:
                pairs = [
                    (a, b)
                    for a, b in zip(numeric_cols[c1], numeric_cols[c2])
                    if a is not None and b is not None
                ]
                matrix[c1][c2] = 1.0 if c1 == c2 else pearson_r([p[0] for p in pairs], [p[1] for p in pairs])
        report["pearson_correlations"] = matrix

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Profile real research CSV datasets (zero-dependency Python stdlib).")
    parser.add_argument("csv_path", type=Path, help="Path to CSV dataset")
    parser.add_argument("--alpha-cols", default=None, help="Comma-separated Likert item columns for Cronbach's alpha")
    parser.add_argument("--corr", action="store_true", help="Compute pairwise Pearson r matrix across numeric columns")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.csv_path.exists():
        print(f"ERROR: Dataset not found: {args.csv_path}", file=sys.stderr)
        return 1

    alpha_list = [c.strip() for c in args.alpha_cols.split(",") if c.strip()] if args.alpha_cols else None
    rep = profile_csv(args.csv_path, alpha_list, args.corr)

    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0

    print(f"# Research Dataset Profile: `{args.csv_path.name}`\n")
    print(f"- **Observations (N):** `{rep['rows']}` | **Variables:** `{rep['columns']}`\n")
    print("| Variable | Type | Valid | Missing | Summary |")
    print("|---|---|---:|---:|---|")
    for c in rep["profile"]:
        if c["type"] == "numeric":
            summary = f"M={c['mean']}, SD={c['sd']}, Med={c['median']} (IQR={c['iqr']}), skew={c['skewness']}"
        else:
            top_str = ", ".join(f"{t['value']}({t['count']})" for t in c["top_values"][:3])
            summary = f"{c['unique']} unique; top: {top_str}"
        print(f"| `{c['column']}` | {c['type']} | {c['n_valid']} | {c['missing']} | {summary} |")

    if "cronbach_alpha" in rep:
        ca = rep["cronbach_alpha"]
        print("\n## Psychometric Reliability (Cronbach's Alpha)")
        if "error" in ca:
            print(f"- [ERROR] {ca['error']}")
        else:
            print(
                f"- **Items ({ca.get('k_items')}):** `{', '.join(ca['items'])}` | "
                f"**Complete N:** `{ca['n_complete']}` | **Alpha:** `{ca.get('cronbach_alpha')}` ({ca.get('interpretation')})"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
