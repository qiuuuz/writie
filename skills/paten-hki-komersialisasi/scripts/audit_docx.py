#!/usr/bin/env python3
"""Zero-dependency OOXML (.docx) structural & academic-compliance inspector.

Uses only the Python 3 standard library (zipfile, xml.etree.ElementTree, re, json)
so agents can audit Word manuscripts on any OS without installing third-party packages.

Usage:
    python scripts/audit_docx.py path/to/manuscript.docx
    python scripts/audit_docx.py path/to/manuscript.docx --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}
TWIPS_PER_MM = 56.6929133858
TWIPS_PER_CM = 566.929133858

PLACEHOLDER_RE = re.compile(
    r"\[\[[^\]]+\]\]|\[(?:TODO|TBD|DATA NEEDED|SOURCE TO VERIFY|CITATION NEEDED)[^\]]*\]",
    re.IGNORECASE,
)
MANUAL_DOT_LEADER_RE = re.compile(r"\.{5,}\s*\d+\s*$")


def w_attr(elem: ET.Element | None, name: str) -> str | None:
    if elem is None:
        return None
    return elem.attrib.get(f"{{{W_NS}}}{name}")


def twips_to_cm(val: str | None) -> float | None:
    if val is None:
        return None
    try:
        return round(int(val) / TWIPS_PER_CM, 2)
    except ValueError:
        return None


def twips_to_mm(val: str | None) -> float | None:
    if val is None:
        return None
    try:
        return round(int(val) / TWIPS_PER_MM, 1)
    except ValueError:
        return None


def parse_sect_pr(sect_pr: ET.Element, index: int) -> dict[str, Any]:
    pg_sz = sect_pr.find("w:pgSz", NS)
    pg_mar = sect_pr.find("w:pgMar", NS)
    cols = sect_pr.find("w:cols", NS)
    pg_num = sect_pr.find("w:pgNumType", NS)
    sect_type = sect_pr.find("w:type", NS)
    title_pg = sect_pr.find("w:titlePg", NS)

    width_mm = twips_to_mm(w_attr(pg_sz, "w"))
    height_mm = twips_to_mm(w_attr(pg_sz, "h"))
    orient = w_attr(pg_sz, "orient") or (
        "landscape" if (width_mm and height_mm and width_mm > height_mm) else "portrait"
    )

    col_count = int(w_attr(cols, "num") or "1")
    col_space_mm = twips_to_mm(w_attr(cols, "space")) if col_count > 1 else None

    return {
        "section": index,
        "break_type": w_attr(sect_type, "val") or ("initial" if index == 1 else "nextPage"),
        "paper_mm": {"width": width_mm, "height": height_mm, "orientation": orient},
        "margins_cm": {
            "top": twips_to_cm(w_attr(pg_mar, "top")),
            "bottom": twips_to_cm(w_attr(pg_mar, "bottom")),
            "left": twips_to_cm(w_attr(pg_mar, "left")),
            "right": twips_to_cm(w_attr(pg_mar, "right")),
        },
        "columns": {"count": col_count, "gutter_mm": col_space_mm},
        "page_numbering": {
            "format": w_attr(pg_num, "fmt") or "decimal (inherited/default)",
            "start": w_attr(pg_num, "start"),
            "different_first_page": title_pg is not None and (w_attr(title_pg, "val") != "0"),
        },
        "header_refs": len(sect_pr.findall("w:headerReference", NS)),
        "footer_refs": len(sect_pr.findall("w:footerReference", NS)),
    }


def extract_text(elem: ET.Element) -> str:
    return "".join(t.text or "" for t in elem.findall(".//w:t", NS))


def audit_docx(path: Path) -> dict[str, Any]:
    report: dict[str, Any] = {
        "file": str(path),
        "valid_docx": False,
        "warnings": [],
        "sections": [],
        "styles_checked": {},
        "stats": {},
        "placeholders": [],
    }

    if not path.exists():
        report["warnings"].append("File does not exist.")
        return report

    try:
        zf = zipfile.ZipFile(path, "r")
    except zipfile.BadZipFile:
        report["warnings"].append("Corrupt ZIP archive; not a valid .docx file.")
        return report

    with zf:
        names = set(zf.namelist())
        required = {"[Content_Types].xml", "word/document.xml"}
        missing = sorted(required - names)
        if missing:
            report["warnings"].append(f"Missing core OOXML parts: {', '.join(missing)}")
            return report

        report["valid_docx"] = True
        doc_root = ET.fromstring(zf.read("word/document.xml"))
        body = doc_root.find("w:body", NS)
        if body is None:
            report["warnings"].append("word/document.xml has no w:body element.")
            return report

        # 1. Sections
        sect_prs: list[ET.Element] = []
        for p in body.findall("w:p", NS):
            p_pr = p.find("w:pPr", NS)
            if p_pr is not None:
                sp = p_pr.find("w:sectPr", NS)
                if sp is not None:
                    sect_prs.append(sp)
        body_sp = body.find("w:sectPr", NS)
        if body_sp is not None:
            sect_prs.append(body_sp)

        for idx, sp in enumerate(sect_prs, start=1):
            report["sections"].append(parse_sect_pr(sp, idx))

        # 2. Styles check
        if "word/styles.xml" in names:
            styles_root = ET.fromstring(zf.read("word/styles.xml"))
            for style in styles_root.findall("w:style", NS):
                style_id = w_attr(style, "styleId") or ""
                name_el = style.find("w:name", NS)
                style_name = w_attr(name_el, "val") or style_id
                if style_name.lower() in {
                    "normal",
                    "heading 1",
                    "heading 2",
                    "heading 3",
                    "caption",
                }:
                    r_pr = style.find("w:rPr", NS)
                    r_fonts = r_pr.find("w:rFonts", NS) if r_pr is not None else None
                    slots = {
                        slot: w_attr(r_fonts, slot)
                        for slot in ("ascii", "hAnsi", "eastAsia", "cs")
                    }
                    sz_el = r_pr.find("w:sz", NS) if r_pr is not None else None
                    sz_val = w_attr(sz_el, "val")
                    size_pt = float(sz_val) / 2.0 if sz_val and sz_val.isdigit() else None
                    report["styles_checked"][style_name] = {
                        "font_slots": slots,
                        "all_4_slots_explicit": all(Boolean for Boolean in slots.values()),
                        "size_pt": size_pt,
                    }
                    if style_name.lower() == "normal" and not all(slots.values()):
                        report["warnings"].append(
                            "Style 'Normal' does not set all 4 font slots (ascii, hAnsi, eastAsia, cs); "
                            "Word may fall back to Calibri/theme fonts."
                        )

        # 3. Settings (updateFields)
        update_fields = False
        if "word/settings.xml" in names:
            settings_root = ET.fromstring(zf.read("word/settings.xml"))
            uf = settings_root.find("w:updateFields", NS)
            update_fields = uf is not None and (w_attr(uf, "val") not in {"0", "false"})

        # 4. Paragraphs, blank-line runs, fields, placeholders, tracked changes
        paragraphs = body.findall(".//w:p", NS)
        total_words = 0
        blank_streak = 0
        max_blank_streak = 0
        blank_clusters = 0
        manual_toc_lines = 0
        fields_found: set[str] = set()

        for p_idx, p in enumerate(paragraphs, start=1):
            txt = extract_text(p)
            stripped = txt.strip()
            if stripped:
                total_words += len(stripped.split())
                blank_streak = 0
            else:
                # Check if paragraph contains drawing/pageBreak before counting as empty spacing hack
                has_media_or_break = (
                    p.find(".//w:drawing", NS) is not None
                    or p.find(".//w:pict", NS) is not None
                    or p.find(".//w:br", NS) is not None
                    or (p.find("w:pPr/w:sectPr", NS) is not None)
                )
                if not has_media_or_break:
                    blank_streak += 1
                    max_blank_streak = max(max_blank_streak, blank_streak)
                    if blank_streak == 2:
                        blank_clusters += 1

            for match in PLACEHOLDER_RE.findall(txt):
                report["placeholders"].append({"paragraph": p_idx, "token": match})

            # Detect fields
            for fs in p.findall(".//w:fldSimple", NS):
                instr = (w_attr(fs, "instr") or "").strip().split()
                if instr:
                    fields_found.add(instr[0].upper())
            for it in p.findall(".//w:instrText", NS):
                instr = (it.text or "").strip().split()
                if instr:
                    fields_found.add(instr[0].upper())

            if MANUAL_DOT_LEADER_RE.search(stripped) and not p.findall(".//w:instrText", NS):
                manual_toc_lines += 1

        # Scan headers/footers for placeholders & PAGE fields too
        for member in names:
            if re.match(r"word/(header|footer)\d+\.xml$", member):
                hf_root = ET.fromstring(zf.read(member))
                hf_txt = extract_text(hf_root)
                for match in PLACEHOLDER_RE.findall(hf_txt):
                    report["placeholders"].append({"location": member, "token": match})
                for fs in hf_root.findall(".//w:fldSimple", NS):
                    instr = (w_attr(fs, "instr") or "").strip().split()
                    if instr:
                        fields_found.add(instr[0].upper())
                for it in hf_root.findall(".//w:instrText", NS):
                    instr = (it.text or "").strip().split()
                    if instr:
                        fields_found.add(instr[0].upper())

        # 5. Tables check
        tables = body.findall("w:tbl", NS)
        tables_missing_header_repeat = 0
        for tbl in tables:
            rows = tbl.findall("w:tr", NS)
            if len(rows) > 5:
                first_tr_pr = rows[0].find("w:trPr", NS)
                has_tbl_header = (
                    first_tr_pr is not None
                    and first_tr_pr.find("w:tblHeader", NS) is not None
                )
                if not has_tbl_header:
                    tables_missing_header_repeat += 1

        # 6. Comments & Tracked Changes
        tracked_ins = len(body.findall(".//w:ins", NS))
        tracked_del = len(body.findall(".//w:del", NS))
        comment_count = 0
        if "word/comments.xml" in names:
            c_root = ET.fromstring(zf.read("word/comments.xml"))
            comment_count = len(c_root.findall("w:comment", NS))

        report["stats"] = {
            "paragraphs": len(paragraphs),
            "approx_words": total_words,
            "tables": len(tables),
            "tables_gt5_rows_missing_tblHeader": tables_missing_header_repeat,
            "blank_paragraph_clusters": blank_clusters,
            "max_consecutive_blank_paragraphs": max_blank_streak,
            "manual_dot_leader_lines": manual_toc_lines,
            "fields_detected": sorted(fields_found),
            "update_fields_on_open": update_fields,
            "comments": comment_count,
            "tracked_changes": {"insertions": tracked_ins, "deletions": tracked_del},
        }

        if blank_clusters > 0:
            report["warnings"].append(
                f"Found {blank_clusters} cluster(s) of consecutive blank paragraphs "
                f"(max streak: {max_blank_streak}). Use paragraph spacing or page/section breaks instead."
            )
        if manual_toc_lines > 0:
            report["warnings"].append(
                f"Found {manual_toc_lines} line(s) with manual dot leaders ('..... 12'). "
                "Use an updatable Word TOC field instead."
            )
        if fields_found and not update_fields:
            report["warnings"].append(
                "Word fields are present, but w:updateFields is not enabled in word/settings.xml."
            )
        if tables_missing_header_repeat > 0:
            report["warnings"].append(
                f"{tables_missing_header_repeat} table(s) with >5 rows lack repeating <w:tblHeader/> on row 1."
            )
        if report["placeholders"]:
            report["warnings"].append(
                f"Found {len(report['placeholders'])} unresolved placeholder(s)—do not mark manuscript ready to submit."
            )
        if comment_count > 0 or tracked_ins > 0 or tracked_del > 0:
            report["warnings"].append(
                f"Manuscript contains {comment_count} comment(s) and "
                f"{tracked_ins + tracked_del} tracked change(s). Confirm before final submission."
            )

    return report


def format_markdown(report: dict[str, Any]) -> str:
    lines = [f"# DOCX Structural Audit: `{Path(report['file']).name}`", ""]
    lines.append(f"- **Valid OOXML Package:** `{report['valid_docx']}`")
    if not report["valid_docx"]:
        for w in report["warnings"]:
            lines.append(f"- **ERROR:** {w}")
        return "\n".join(lines)

    st = report["stats"]
    lines.append(
        f"- **Approx. Words:** `{st['approx_words']}` | **Paragraphs:** `{st['paragraphs']}` | **Tables:** `{st['tables']}`"
    )
    lines.append(
        f"- **Detected Word Fields:** `{', '.join(st['fields_detected']) or 'None'}` "
        f"(`updateFieldsOnOpen={st['update_fields_on_open']}`)"
    )
    lines.append("")
    lines.append("## Sections")
    for s in report["sections"]:
        m = s["margins_cm"]
        p = s["paper_mm"]
        c = s["columns"]
        pn = s["page_numbering"]
        col_str = f"{c['count']} col" + (f" (gutter {c['gutter_mm']} mm)" if c["gutter_mm"] else "")
        lines.append(
            f"- **Section {s['section']}** (`{s['break_type']}`): "
            f"`{p['width']}x{p['height']} mm` {p['orientation']} | "
            f"Margins T/B/L/R: `{m['top']}/{m['bottom']}/{m['left']}/{m['right']} cm` | "
            f"{col_str} | PageNum: `{pn['format']}` (start=`{pn['start']}`, diffFirstPage=`{pn['different_first_page']}`)"
        )

    if report["warnings"]:
        lines.append("")
        lines.append("## Warnings & Action Items")
        for w in report["warnings"]:
            lines.append(f"- [!] {w}")
    else:
        lines.append("")
        lines.append("## Warnings & Action Items")
        lines.append("- None detected in OOXML structure (visual page render check still required).")

    if report["placeholders"]:
        lines.append("")
        lines.append("## Unresolved Placeholders")
        for ph in report["placeholders"][:25]:
            loc = f"Paragraph {ph['paragraph']}" if "paragraph" in ph else ph["location"]
            lines.append(f"- `{ph['token']}` ({loc})")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect OOXML .docx academic formatting & integrity.")
    parser.add_argument("docx_path", type=Path, help="Path to the .docx file to inspect")
    parser.add_argument("--json", action="store_true", help="Emit JSON output instead of Markdown")
    args = parser.parse_args()

    result = audit_docx(args.docx_path)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(result))
    return 0 if result["valid_docx"] else 1


if __name__ == "__main__":
    sys.exit(main())
