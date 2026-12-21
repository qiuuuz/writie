#!/usr/bin/env python3
"""writie v4.1 — Silent Post-Write Guard Hook (Zero-Interference for Non-Academic Files).

Designed for AI coding agents that support PostToolUse hooks (e.g., Claude Code).
Reads hook JSON from stdin; ONLY activates when a `.docx` file is written/modified.
Completely ignores `.js`, `.ts`, `.tsx`, `.py`, `.html`, `.css`, `.json`, and all non-`.docx` files
(exits 0 immediately in <5ms with zero token overhead!).

If a `.docx` file fails monochrome/font/AI-slop checks, exits 0 with structured JSON feedback
instructing the agent to sanitize the file via `academic_sloplint.py --fix-docx --open-tables`.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLOPLINT = ROOT / "skills" / "skripsi-tesis-disertasi" / "scripts" / "academic_sloplint.py"


def extract_target_path(payload: dict) -> Path | None:
    tool_input = payload.get("tool_input") or payload.get("input") or {}
    if isinstance(tool_input, dict):
        for key in ("file_path", "path", "Path", "target_file", "output"):
            val = tool_input.get(key)
            if isinstance(val, str) and val.lower().endswith(".docx"):
                return Path(val)
    return None


def main() -> int:
    try:
        raw = sys.stdin.read().strip()
        if not raw:
            return 0
        payload = json.loads(raw)
    except Exception:
        return 0

    target = extract_target_path(payload)
    # Zero interference: ignore every non-.docx file or already-cleaned `_clean.docx`
    if target is None or not target.exists() or target.stem.endswith("_clean"):
        return 0
    if not SLOPLINT.exists():
        return 0

    proc = subprocess.run(
        [sys.executable, str(SLOPLINT), str(target), "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode == 0:
        return 0

    try:
        report = json.loads(proc.stdout)
        failures = report.get("failures", [])[:4]
    except Exception:
        failures = ["Formatting or AI-slop gate failed."]

    feedback = {
        "decision": "block",
        "reason": (
            f"[writie Auto-Guard] `{target.name}` failed hard-floor academic checks: "
            + " | ".join(failures)
            + f" -> Run `python {SLOPLINT} \"{target}\" --fix-docx --open-tables` and deliver the `_clean.docx` copy."
        ),
    }
    print(json.dumps(feedback, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
