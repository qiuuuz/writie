# Clean Word DOCX / OOXML Implementation Recipes

Use these recipes whenever generating or editing `.docx` manuscripts programmatically (`python-docx`, `docx` npm, or raw OOXML) so output files open cleanly in Microsoft Word without hidden layout bugs.

## 1. Set All Four OOXML Font Slots (Prevent Calibri Fallback)

In `python-docx`, `style.font.name = "Times New Roman"` sets only `w:ascii` and `w:hAnsi`, leaving East Asian and Complex Script slots on Word's theme font (`Calibri` / `Times` mismatch). Always set all four attributes on `w:rFonts`:

```python
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_style_font(style, font_name: str, size_pt: float):
    style.font.name = font_name
    style.font.size = Pt(size_pt)
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), font_name)
    for theme_attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if qn(theme_attr) in rFonts.attrib:
            del rFonts.attrib[qn(theme_attr)]
```

## 2. Reset Hidden Paragraph Spacing on `Normal` Style

Default Word templates attach `space_after = 8 pt` and `1.08–1.15` line spacing to `Normal`. Explicitly zero `space_before` and `space_after` unless the journal guide specifies inter-paragraph gaps:

```python
pf = doc.styles["Normal"].paragraph_format
pf.line_spacing = 1.15       # or 1.5 / 2.0 per target journal guide
pf.space_before = Pt(0)
pf.space_after = Pt(0)
pf.widow_control = True
```

## 3. Single-Column Title Block -> Two-Column Journal Body (`Continuous` Break)

For two-column journals (e.g., IEEE, *Jurnal Amplifier*):
1. Build Section 0 as 1-column (`<w:cols w:num="1"/>`) containing title, authors, affiliations (and abstract/keywords if 1-column per guide; note *Amplifier* switches to 2 columns starting at Abstract, whereas IEEE keeps Abstract inside the 2-column left flow—check the exact template!).
2. Insert a **Continuous** section break (`WD_SECTION.CONTINUOUS`), copy identical page size and margins to the new section, and set column count and gutter on `section._sectPr`:

```python
def set_columns(section, count: int, space_mm: float = 8.0):
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), str(count))
    # 1 mm ≈ 56.6929 twips
    cols.set(qn("w:space"), str(int(round(space_mm * 56.6929))))
```

3. For full-width oversize tables, bracket the table with `CONTINUOUS` section breaks (`2 cols` -> `1 col` -> `2 cols`).

## 4. Small Caps Headings & Running Headers/Footers

- **Small caps** (e.g., `11 pt` Bold Small Caps in *Jurnal Amplifier* or IEEE): set `style.font.small_caps = True` rather than typing ALL CAPS manually so capital vs. lowercase proportions render authentically.
- **Suppressing page numbers/headers** (when journal forbids them): ensure every section's header and footer paragraphs contain no `PAGE` fields or stray template text, and unlink (`is_linked_to_previous = False`) whenever sections differ.

## 5. Academic Tables, Captions & Pagination

- **Open horizontal borders (*Tabel Terbuka* / APA / IEEE booktabs):** Apply horizontal borders only (`top` and `bottom` on `<w:tblBorders>`, plus `bottom` on the header row); set `left`, `right`, `insideV`, and `insideH` to `val="none"`.
- **Prevent broken tables and orphan captions:**
  - Mark header row(s) with `<w:tblHeader/>` and all rows with `<w:cantSplit/>`.
  - Enable `keep_with_next = True` on all section/subsection headings, on table titles placed **above** tables, and on figure image paragraphs when captions sit **below** figures.

## 6. Updatable Fields & Auto-Refresh on Open

Insert genuine Word fields (`PAGE`, `SEQ`, `REF`) rather than hardcoded numbers when dynamic numbering is used, and add `<w:updateFields w:val="true"/>` to `word/settings.xml` so Word refreshes fields upon opening.
