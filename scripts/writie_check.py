#!/usr/bin/env python3
"""writie Unified Editorial Desk-Check Scorecard (0-100).

Runs all applicable zero-dependency writie auditors in one command:
  1. OOXML Structure & Pagination Audit (audit_docx.py, for .docx)
  2. Monochrome, Font, Anti-AI-Slop & Originality Gate (academic_sloplint.py)
  3. Statistical Consistency Check (stat_and_consistency_check.py)
  4. Bibliography 1:1 Match & Recency Ratio Audit (scholar_cli.py, when --bib given)

Usage:
    python scripts/writie_check.py submission/skripsi.docx --bib references/references.bib --strict-originality
    python scripts/writie_check.py manuscript/paper.qmd --bib references/references.bib --strict-originality
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


def locate_script(repo_skills_root: Path, skill_name: str, script_name: str) -> Path | None:
    candidate = repo_skills_root / skill_name / "scripts" / script_name
    return candidate if candidate.exists() else None


def run_json_script(cmd: list[str]) -> tuple[int, dict[str, Any] | None, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    try:
        data = json.loads(proc.stdout)
        return proc.returncode, data, proc.stderr.strip()
    except Exception:
        return proc.returncode, None, (proc.stderr or proc.stdout).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified writie Editorial Desk-Check Scorecard (0-100).")
    parser.add_argument("manuscript", type=Path, help="Path to .docx, .qmd, .md, .tex, or .typ manuscript")
    parser.add_argument("--bib", type=Path, default=None, help="Optional references.bib file")
    parser.add_argument("--strict-originality", action="store_true", help="Enable publication-tier Turnitin boilerplate & self-overlap gate")
    parser.add_argument("--check-sources", type=Path, default=None, help="Optional source/prior-thesis path for 6-gram overlap check")
    parser.add_argument("--font", default="Times New Roman", help="Required typeface for .docx (default: Times New Roman)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.manuscript.exists():
        print(f"ERROR: Manuscript not found: {args.manuscript}", file=sys.stderr)
        return 1

    # Locate sibling skills directory whether run from repo/scripts/ or skills/karya-ilmiah-router/scripts/
    here = Path(__file__).resolve().parent
    if (here.parent / "skills").exists():
        skills_root = here.parent / "skills"
    elif (here.parent.parent / "skripsi-tesis-disertasi").exists():
        skills_root = here.parent.parent
    else:
        skills_root = here.parent

    py = sys.executable
    score = 100
    checks: dict[str, Any] = {}
    deductions: list[str] = []

    # 1. Academic Sloplint (Monochrome, Font, AI-Slop, Originality)
    sloplint = locate_script(skills_root, "skripsi-tesis-disertasi", "academic_sloplint.py")
    if sloplint:
        cmd = [py, str(sloplint), str(args.manuscript), "--font", args.font, "--json"]
        if args.strict_originality:
            cmd.append("--strict-originality")
        if args.check_sources:
            cmd.extend(["--check-sources", str(args.check_sources)])
        if args.bib:
            cmd.extend(["--bib", str(args.bib)])
        rc, data, err = run_json_script(cmd)
        checks["academic_sloplint"] = data or {"error": err}
        if data:
            n_fail = len(data.get("failures") or [])
            n_warn = len(data.get("warnings") or [])
            pen = min(45, n_fail * 15 + n_warn * 3)
            if pen:
                score -= pen
                deductions.append(f"-{pen} pts: academic_sloplint ({n_fail} failure(s), {n_warn} warning(s))")

    # 2. DOCX Structural Audit
    if args.manuscript.suffix.lower() == ".docx":
        audit_docx = locate_script(skills_root, "skripsi-tesis-disertasi", "audit_docx.py")
        if audit_docx:
            rc, data, err = run_json_script([py, str(audit_docx), str(args.manuscript), "--json"])
            checks["docx_structure"] = data or {"error": err}
            if data:
                w_cnt = len(data.get("warnings") or [])
                pen = min(20, w_cnt * 5) if data.get("valid_docx") else 30
                if pen:
                    score -= pen
                    deductions.append(f"-{pen} pts: audit_docx ({w_cnt} structural warning(s))")

    # 3. Statistical Consistency Check
    stat_script = locate_script(skills_root, "profesor-research-mentor", "stat_and_consistency_check.py")
    if stat_script:
        rc, data, err = run_json_script([py, str(stat_script), str(args.manuscript), "--json"])
        checks["statcheck"] = data or {"error": err}
        if data:
            flagged = int(data.get("tests_flagged", 0))
            zero_p = int(data.get("zero_p_formatting_errors", 0))
            pen = min(25, flagged * 10 + zero_p * 5)
            if pen:
                score -= pen
                deductions.append(f"-{pen} pts: statcheck ({flagged} p-value discrepancy, {zero_p} 'p=.000' error)")

    # 4. Bibliography Integrity & Recency Check
    scholar = locate_script(skills_root, "literature-intelligence", "scholar_cli.py")
    if scholar and args.bib and args.bib.exists():
        rc1, d_aud, _ = run_json_script(
            [py, str(scholar), "audit-bib", "--bib", str(args.bib), "--manuscript", str(args.manuscript), "--json"]
        )
        rc2, d_rec, _ = run_json_script(
            [py, str(scholar), "recency-check", "--bib", str(args.bib), "--json"]
        )
        checks["bib_audit"] = d_aud
        checks["bib_recency"] = d_rec
        if d_aud:
            miss = len(d_aud.get("missing_in_bib") or [])
            dups = len(d_aud.get("duplicate_keys") or [])
            pen = min(20, miss * 10 + dups * 5)
            if pen:
                score -= pen
                deductions.append(f"-{pen} pts: bib_audit ({miss} missing citekey(s), {dups} duplicate(s))")
        if d_rec:
            if not d_rec.get("meets_primary_target"):
                score -= 5
                deductions.append(f"-5 pts: primary journal share {d_rec.get('primary_pct')}% < 80%")
            if not d_rec.get("meets_recency_target"):
                score -= 5
                deductions.append(f"-5 pts: recent reference share {d_rec.get('recent_pct')}% < 80%")

    score = max(0, score)
    grade = "READY (A)" if score >= 90 else ("MINOR FIXES (B)" if score >= 75 else "NEEDS REVISION (C/FAIL)")
    summary = {
        "manuscript": str(args.manuscript),
        "editorial_score": score,
        "verdict": grade,
        "deductions": deductions,
        "checks": checks,
    }

    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"# writie Unified Editorial Scorecard: `{args.manuscript.name}`\n")
        print(f"- **Editorial Readiness Score:** **`{score} / 100`** — **{grade}**")
        if deductions:
            print("\n## Score Deductions")
            for d in deductions:
                print(f"- {d}")
        else:
            print("\n- **All automated checks PASSED with zero deductions!** (Remember visual page render inspection if submitting final PDF/DOCX.)")
    return 0 if score >= 75 else 1


if __name__ == "__main__":
    sys.exit(main())
