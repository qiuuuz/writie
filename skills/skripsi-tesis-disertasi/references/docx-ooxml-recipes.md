# Clean Word DOCX / OOXML Implementation Recipes

Use these recipes whenever generating or editing `.docx` manuscripts programmatically (`python-docx`, `docx` npm, or raw OOXML) so output files open cleanly in Microsoft Word without hidden layout bugs.

## 1. Lock 100% `#000000` Black Ink & All Four `Times New Roman` Font Slots (Kill Word Blue & Calibri!)

In `python-docx`, built-in `Heading 1–9`, `Title`, and `Subtitle` carry **blue `#2F5496` (`w:themeColor="accent1"`)** and **Calibri Light (`w:asciiTheme`)**! Setting `style.font.name` alone leaves East Asian/Complex Script theme fonts and blue heading colors intact. Always lock every style AND run `academic_sloplint.py output.docx --fix-docx --open-tables` right after saving:

```python
from docx.shared import Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_style_monochrome_tnr(style, size_pt: float, font_name: str = "Times New Roman"):
    if not hasattr(style, "font"):
        return
    style.font.name = font_name
    style.font.size = Pt(size_pt)
    style.font.color.rgb = RGBColor(0, 0, 0)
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
    color_el = rPr.find(qn("w:color"))
    if color_el is not None:
        color_el.set(qn("w:val"), "000000")
        for c_attr in ("w:themeColor", "w:themeTint", "w:themeShade"):
            if qn(c_attr) in color_el.attrib:
                del color_el.attrib[qn(c_attr)]
```

## 2. Reset Hidden Paragraph Spacing on `Normal` Style

Default Word templates attach `space_after = 8 pt` and `1.08–1.15` line spacing to `Normal`. Explicitly zero `space_before` and `space_after` unless the guide specifies inter-paragraph gaps:

```python
pf = doc.styles["Normal"].paragraph_format
pf.line_spacing = 2.0        # or 1.5 / 1.15 per target guide
pf.space_before = Pt(0)
pf.space_after = Pt(0)
pf.widow_control = True
```

## 3. Section Breaks, Roman -> Arabic Pagination & Chapter-Start Page Numbers

Many Indonesian theses require:
- **Front matter:** lowercase Roman (`i, ii, iii...`) at bottom-center.
- **Chapters (*Bab I–V*):** Arabic (`1, 2, 3...`), restarting at `1` on *Bab I*, with **bottom-center** on each chapter's opening page and **top-right** on subsequent pages.

How to implement cleanly in OOXML:
1. Create a `Next Page` section break (`WD_SECTION.NEW_PAGE`) at the start of *Bab I* (and at each subsequent *Bab* if each *Bab* needs a first-page bottom-center number).
2. Unlink all four header/footer streams before editing (`section.header.is_linked_to_previous = False`, `section.footer.is_linked_to_previous = False`, `section.first_page_header.is_linked_to_previous = False`, `section.first_page_footer.is_linked_to_previous = False`).
3. Enable `section.different_first_page_header_footer = True`:
   - Put a centered `PAGE` field in `section.first_page_footer` (leave `first_page_header` empty).
   - Put a right-aligned `PAGE` field in `section.header` (leave regular `section.footer` empty).
4. Set `w:pgNumType` on `section._sectPr`:
   - Front matter section: `<w:pgNumType w:fmt="lowerRoman" w:start="1"/>`
   - *Bab I* section: `<w:pgNumType w:fmt="decimal" w:start="1"/>`
   - *Bab II..V* sections: omit `w:start` (`<w:pgNumType w:fmt="decimal"/>`) so numbering continues smoothly from the previous chapter!

```python
def set_page_numbering(section, fmt: str = "decimal", start: int | None = None):
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))
    elif qn("w:start") in pgNumType.attrib:
        del pgNumType.attrib[qn("w:start")]
```

## 4. Two-Column Journal Layout After Single-Column Title/Abstract

For journals like IEEE or *Jurnal Amplifier* (1-column title/authors/abstract followed by 2-column body on the **same page**):
1. Keep Section 0 single-column (`w:cols w:num="1"`), containing title, authors, affiliations, abstract, and keywords.
2. Add a **Continuous** section break (`WD_SECTION.CONTINUOUS`), set identical margins on the new section, and configure `<w:cols w:num="2" w:space="454"/>` (`1 mm ≈ 56.7 twips`, so `8 mm ≈ 454 twips`).
3. For full-width oversize tables inside the body, wrap the table between two `CONTINUOUS` section breaks (`2 cols` -> `1 col` -> `2 cols`).

## 5. Open-Border Academic Tables (*Tabel Terbuka*) & Pagination

- Set horizontal rules only (`top` and `bottom` on `<w:tblBorders>`, plus `bottom` on header row cells); set `left`, `right`, `insideV`, and `insideH` to `val="none"`.
- Prevent awkward splits:
  - Add `<w:tblHeader/>` to `<w:trPr>` of header row(s) so headers repeat automatically across page breaks.
  - Add `<w:cantSplit/>` to `<w:trPr>` of every row so individual table rows never slice mid-line across pages.
  - Set `paragraph_format.keep_with_next = True` on table captions placed **above** tables, and on figure paragraphs when captions are placed **below** figures.

## 6. Updatable Word Fields (`TOC`, `PAGE`, `SEQ`) & Auto-Update on Open

Never hardcode dot leaders (`........ 14`) or static page numbers. Insert real `w:fldSimple` or complex `w:fldChar` (`begin` / `instrText` / `separate` / `end`) fields, e.g. `TOC \o "1-3" \h \z \u`, and mark `<w:updateFields w:val="true"/>` in `word/settings.xml` so Microsoft Word refreshes page numbers and TOC entries immediately when the author opens the file:

```python
def enable_update_fields_on_open(doc):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)
```
