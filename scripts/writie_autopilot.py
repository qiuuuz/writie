#!/usr/bin/env python3
"""writie v4.1 — One-Command Academic Autopilot Pipeline (Zero Pip Dependencies).

Runs the full writie verification & sanitization pipeline in a single deterministic command:
  1. Academic Sloplint + Non-Destructive OOXML Sanitizer (`_clean.docx`, #000000, 4-slot TNR, Tabel Terbuka)
     + Optional Free Pre-Turnitin Shield (`--strict-originality --web-check` in publication mode)
  2. OOXML Structural & Page-Numbering Audit (`audit_docx.py`, when target is .docx)
  3. Statistical Consistency Audit (`stat_and_consistency_check.py`)
  4. Bibliography 1:1 & Recency Audit (`scholar_cli.py audit-bib` + `recency-check`, when `--bib` supplied)
  5. Unified 0-100 Editorial Scorecard output (Markdown or `--json`).

Usage:
    python scripts/writie_autopilot.py draft.docx --mode publication --bib references/references.bib
    python scripts/writie_autopilot.py makalah.docx --mode coursework
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SLOPLINT = ROOT / "skills" / "skripsi-tesis-disertasi" / "scripts" / "academic_sloplint.py"
AUDIT_DOCX = ROOT / "skills" / "skripsi-tesis-disertasi" / "scripts" / "audit_docx.py"
STATCHECK = ROOT / "skills" / "profesor-research-mentor" / "scripts" / "stat_and_consistency_check.py"
SCHOLAR = ROOT / "skills" / "literature-intelligence" / "scripts" / "scholar_cli.py"


def run_step(cmd: list[str]) -> tuple[int, str, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def main() -> int:
    ap = argparse.ArgumentParser(description="writie v4.1 One-Command Academic Autopilot")
    ap.add_argument("manuscript", type=Path, help="Path to .docx, .md, .qmd, .tex, or .typ manuscript")
    ap.add_argument("--mode", choices=["publication", "coursework"], default="publication",
                    help="'publication' enables 42-pattern Turnitin boilerplate & --web-check; 'coursework' uses normal mode for makalah/praktikum")
    ap.add_argument("--bib", type=Path, default=None, help="Optional verified references.bib path")
    ap.add_argument("--sources", type=Path, default=None, help="Optional prior thesis / source folder for 6-gram overlap check")
    ap.add_argument("--no-web-check", action="store_true", help="Skip online OpenAlex/Wikipedia --web-check in publication mode")
    ap.add_argument("--font", default="Times New Roman", help="Target typeface (default: 'Times New Roman')")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not args.manuscript.exists():
        print(f"ERROR: Manuscript not found: {args.manuscript}", file=sys.stderr)
        return 1

    is_docx = args.manuscript.suffix.lower() == ".docx"
    score = 100
    steps_summary: list[dict[str, Any]] = []
    clean_target = args.manuscript

    # Step 1: Sloplint + Safe Non-Destructive Sanitizer + Pre-Turnitin
    slop_cmd = [sys.executable, str(SLOPLINT), str(args.manuscript), "--font", args.font, "--json"]
    if is_docx:
        clean_target = args.manuscript.with_name(f"{args.manuscript.stem}_clean.docx")
        slop_cmd.extend(["--fix-docx", "--open-tables", "--output", str(clean_target)])
    if args.mode == "publication":
        slop_cmd.append("--strict-originality")
        if not args.no_web_check:
            slop_cmd.append("--web-check")
        if args.sources is not None:
            slop_cmd.extend(["--check-sources", str(args.sources)])
    if args.bib is not None:
        slop_cmd.extend(["--bib", str(args.bib)])

    rc1, out1, err1 = run_step(slop_cmd)
    slop_data: dict[str, Any] = {}
    try:
        slop_data = json.loads(out1) if out1 else {}
    except json.JSONDecodeError:
        slop_data = {"raw": out1 or err1}
    fails1 = slop_data.get("failures", [])
    warns1 = slop_data.get("warnings", [])
    if rc1 != 0:
        score -= min(45, max(15, len(fails1) * 15))
    score -= min(10, len(warns1) * 3)
    steps_summary.append({
        "step": "sloplint_and_originality",
        "status": "PASS" if rc1 == 0 else "FAIL",
        "audited_file": str(clean_target),
        "pre_turnitin_risk": slop_data.get("stats", {}).get("pre_turnitin_risk_band", "N/A (coursework mode)"),
        "failures": fails1,
        "warnings": warns1,
    })

    # Step 2: OOXML Structural Audit (.docx only)
    if is_docx and AUDIT_DOCX.exists() and clean_target.exists():
        rc2, out2, _ = run_step([sys.executable, str(AUDIT_DOCX), str(clean_target)])
        steps_summary.append({
            "step": "audit_docx",
            "status": "PASS" if rc2 == 0 else "WARN",
            "excerpt": out2.splitlines()[:6],
        })
        if rc2 != 0:
            score -= 10

    # Step 3: Statistical Consistency Audit (statcheck)
    if STATCHECK.exists() and clean_target.exists():
        rc3, out3, _ = run_step([sys.executable, str(STATCHECK), str(clean_target)])
        steps_summary.append({
            "step": "statcheck",
            "status": "PASS" if rc3 == 0 else "FAIL",
            "excerpt": out3.splitlines()[:6],
        })
        if rc3 != 0:
            score -= 20

    # Step 4: Bibliography 1:1 & Recency Audit
    if args.bib is not None and args.bib.exists() and SCHOLAR.exists():
        rc4a, out4a, _ = run_step([sys.executable, str(SCHOLAR), "audit-bib", "--bib", str(args.bib), "--manuscript", str(clean_target)])
        rc4b, out4b, _ = run_step([sys.executable, str(SCHOLAR), "recency-check", "--bib", str(args.bib), "--years", "10"])
        steps_summary.append({
            "step": "bibliography_and_recency",
            "status": "PASS" if (rc4a == 0 and rc4b == 0) else "WARN",
            "audit_bib_rc": rc4a,
            "recency_rc": rc4b,
            "excerpt": (out4a.splitlines()[:4] + out4b.splitlines()[:4]),
        })
        if rc4a != 0:
            score -= 15

    score = max(0, min(100, score))
    verdict = "READY FOR SUBMISSION" if score >= 85 and rc1 == 0 else ("NEEDS AUTO-REWRITE / POLISH" if score >= 60 else "BLOCKED — FIX FAILURES")
    result = {
        "writie_version": "4.1.0",
        "mode": args.mode,
        "source_file": str(args.manuscript),
        "deliverable_file": str(clean_target),
        "editorial_score": score,
        "verdict": verdict,
        "steps": steps_summary,
    }

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"# writie v4.1 Autopilot Scorecard: `{clean_target.name}`\n")
        print(f"- **Editorial Score:** `{score} / 100` -> **{verdict}**")
        print(f"- **Mode:** `{args.mode}` | **Deliverable:** `{clean_target}`")
        for st in steps_summary:
            print(f"- **{st['step']}:** `{st['status']}`" + (f" ({st['pre_turnitin_risk']})" if "pre_turnitin_risk" in st else ""))
            for f in st.get("failures", []):
                print(f"  - [FAIL] {f}")
    return 0 if (rc1 == 0 and score >= 75) else 1


if __name__ == "__main__":
    sys.exit(main())
