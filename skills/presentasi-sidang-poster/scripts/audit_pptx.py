#!/usr/bin/env python3
"""Zero-dependency PowerPoint (.pptx) Academic Defense & Conference Slide Auditor.

Inspects OOXML .pptx decks using ONLY Python 3 standard library (zipfile + ElementTree)
to detect wall-of-text slides, unresolved placeholders, emojis, tiny fonts (<14pt),
and missing speaker notes.

Usage:
    python scripts/audit_pptx.py path/to/defense.pptx [--max-words 85] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS = {"a": A_NS}
PLACEHOLDER_RE = re.compile(r"\[\[[^\]]+\]\]|\[(?:TODO|TBD|DATA NEEDED|INSERT)[^\]]*\]", re.I)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")


def slide_num(member_name: str) -> int:
    m = re.search(r"slide(\d+)\.xml$", member_name)
    return int(m.group(1)) if m else 0


def audit_pptx(path: Path, max_words: int = 85) -> dict[str, Any]:
    report: dict[str, Any] = {
        "file": str(path),
        "valid_pptx": False,
        "slide_count": 0,
        "slides": [],
        "warnings": [],
        "failures": [],
    }
    if not path.exists():
        report["failures"].append("File does not exist.")
        return report

    try:
        zf = zipfile.ZipFile(path, "r")
    except zipfile.BadZipFile:
        report["failures"].append("Corrupt ZIP archive; not a valid .pptx file.")
        return report

    with zf:
        names = set(zf.namelist())
        slide_files = sorted(
            [n for n in names if re.match(r"^ppt/slides/slide\d+\.xml$", n)],
            key=slide_num,
        )
        if not slide_files:
            report["failures"].append("No slides found inside ppt/slides/.")
            return report

        report["valid_pptx"] = True
        report["slide_count"] = len(slide_files)
        notes_count = len([n for n in names if re.match(r"^ppt/notesSlides/notesSlide\d+\.xml$", n)])

        wall_slides: list[int] = []
        tiny_font_slides: list[int] = []
        placeholder_hits: list[str] = []
        emoji_slides: list[int] = []

        for sf in slide_files:
            num = slide_num(sf)
            root = ET.fromstring(zf.read(sf))
            texts = [t.text for t in root.findall(".//a:t", NS) if t.text and t.text.strip()]
            joined = " ".join(texts)
            words = len(joined.split())

            min_pt: float | None = None
            for rpr in root.findall(".//a:rPr", NS):
                sz = rpr.attrib.get("sz")
                if sz and sz.isdigit():
                    pt = int(sz) / 100.0
                    min_pt = pt if min_pt is None else min(min_pt, pt)

            if words > max_words:
                wall_slides.append(num)
            if min_pt is not None and min_pt < 14.0:
                tiny_font_slides.append(num)
            for ph in PLACEHOLDER_RE.findall(joined):
                placeholder_hits.append(f"Slide {num}: {ph}")
            if EMOJI_RE.search(joined):
                emoji_slides.append(num)

            report["slides"].append(
                {
                    "slide": num,
                    "words": words,
                    "min_font_pt": min_pt,
                    "title_preview": (texts[0][:65] if texts else "(no text)"),
                }
            )

        if wall_slides:
            report["warnings"].append(
                f"Wall-of-text risk (>{max_words} words) on slide(s): {', '.join(map(str, wall_slides))}. "
                "Condense bullets and move prose into Speaker Notes."
            )
        if tiny_font_slides:
            report["warnings"].append(
                f"Small text (<14 pt) detected on slide(s): {', '.join(map(str, tiny_font_slides))}. "
                "Ensure text is readable from the back of the defense room."
            )
        if placeholder_hits:
            report["failures"].append(
                f"Unresolved placeholder(s) found: {'; '.join(placeholder_hits[:6])}"
            )
        if emoji_slides:
            report["failures"].append(
                f"Decorative emoji detected on slide(s): {', '.join(map(str, emoji_slides))}."
            )
        if notes_count == 0:
            report["warnings"].append("No Speaker Notes detected; consider adding presenter notes for defense Q&A.")

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit academic .pptx defense/conference decks.")
    parser.add_argument("pptx_path", type=Path, help="Path to .pptx file")
    parser.add_argument("--max-words", type=int, default=85, help="Word threshold per slide (default: 85)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    rep = audit_pptx(args.pptx_path, max_words=args.max_words)
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if rep["valid_pptx"] and not rep["failures"] else "FAIL"
        print(f"# PPTX Academic Slide Audit: `{args.pptx_path.name}` -> **{status}**\n")
        print(f"- **Total Slides:** `{rep['slide_count']}`")
        for s in rep["slides"]:
            pt_str = f"{s['min_font_pt']}pt" if s["min_font_pt"] else "inherited"
            print(f"  - Slide {s['slide']:02d}: `{s['words']:3d}` words | min font `{pt_str}` | {s['title_preview']}")
        if rep["failures"]:
            print("\n## Failures")
            for f in rep["failures"]:
                print(f"- [FAIL] {f}")
        if rep["warnings"]:
            print("\n## Warnings")
            for w in rep["warnings"]:
                print(f"- [WARN] {w}")
    return 0 if (rep["valid_pptx"] and not rep["failures"]) else 1


if __name__ == "__main__":
    sys.exit(main())
