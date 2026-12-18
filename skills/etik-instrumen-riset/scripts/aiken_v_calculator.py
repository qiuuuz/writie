#!/usr/bin/env python3
"""Zero-dependency Content Validity Calculator (Aiken's V, I-CVI, S-CVI/Ave).

Computes Aiken's V and Content Validity Index from real expert-judgment CSV ratings
using ONLY Python 3 standard library.

Expected CSV format (header row required):
    item,expert1,expert2,expert3
    Q1,5,4,5
    Q2,4,4,4

Usage:
    python scripts/aiken_v_calculator.py data/expert_ratings.csv --scale-max 5
    python scripts/aiken_v_calculator.py data/expert_ratings.csv --scale-max 4 --json
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any


def compute_validity(path: Path, scale_min: int = 1, scale_max: int = 5, threshold: float = 0.75) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        headers = reader.fieldnames or []
        if len(headers) < 3:
            raise ValueError("CSV must contain at least 1 item column and 2 expert rater columns.")
        item_col = headers[0]
        rater_cols = headers[1:]
        rows = list(reader)

    c_minus_1 = scale_max - scale_min
    if c_minus_1 <= 0:
        raise ValueError("scale_max must be greater than scale_min.")

    relevant_cutoff = 3 if scale_max == 4 else (4 if scale_max == 5 else (scale_min + scale_max) / 2.0)

    items_out: list[dict[str, Any]] = []
    icvi_vals: list[float] = []
    aiken_vals: list[float] = []

    for row in rows:
        item_id = (row.get(item_col) or "").strip()
        if not item_id:
            continue
        scores: list[float] = []
        for rc in rater_cols:
            raw = (row.get(rc) or "").strip().replace(",", ".")
            if raw:
                scores.append(float(raw))
        n = len(scores)
        if n == 0:
            continue
        v_val = sum(s - scale_min for s in scores) / (n * c_minus_1)
        icvi = sum(1 for s in scores if s >= relevant_cutoff) / n
        aiken_vals.append(v_val)
        icvi_vals.append(icvi)
        items_out.append(
            {
                "item": item_id,
                "n_experts": n,
                "mean_rating": round(sum(scores) / n, 3),
                "aiken_v": round(v_val, 4),
                "i_cvi": round(icvi, 4),
                "status": "VALID" if v_val >= threshold else "REVISE/DROP",
            }
        )

    scvi_ave = round(sum(icvi_vals) / len(icvi_vals), 4) if icvi_vals else None
    mean_v = round(sum(aiken_vals) / len(aiken_vals), 4) if aiken_vals else None

    return {
        "file": str(path),
        "scale": f"{scale_min}..{scale_max}",
        "experts": len(rater_cols),
        "total_items": len(items_out),
        "valid_items": sum(1 for i in items_out if i["status"] == "VALID"),
        "mean_aiken_v": mean_v,
        "s_cvi_ave": scvi_ave,
        "threshold_v": threshold,
        "items": items_out,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Calculate Aiken's V & I-CVI/S-CVI from expert ratings CSV.")
    parser.add_argument("csv_path", type=Path, help="Path to expert ratings CSV")
    parser.add_argument("--scale-min", type=int, default=1)
    parser.add_argument("--scale-max", type=int, default=5)
    parser.add_argument("--threshold", type=float, default=0.75, help="Aiken's V validity cutoff (default: 0.75)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.csv_path.exists():
        print(f"ERROR: File not found: {args.csv_path}", file=sys.stderr)
        return 1

    rep = compute_validity(args.csv_path, args.scale_min, args.scale_max, args.threshold)
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0

    print(f"# Content Validity Report (Aiken's V & CVI): `{args.csv_path.name}`\n")
    print(
        f"- **Experts:** `{rep['experts']}` | **Scale:** `{rep['scale']}` | "
        f"**Valid Items:** `{rep['valid_items']}/{rep['total_items']}` (cutoff `V >= {rep['threshold_v']}`)"
    )
    print(f"- **Mean Aiken's V:** `{rep['mean_aiken_v']}` | **S-CVI/Ave:** `{rep['s_cvi_ave']}`\n")
    print("| Item | Mean | Aiken's V | I-CVI | Status |")
    print("|---|---:|---:|---:|---|")
    for it in rep["items"]:
        print(f"| `{it['item']}` | {it['mean_rating']} | {it['aiken_v']} | {it['i_cvi']} | **{it['status']}** |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
