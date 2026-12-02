# Journal Profile: Jurnal Amplifier (Universitas Bengkulu)

## 1. Scope & Version Caveat

Apply **only** when the target venue is **Jurnal Amplifier** (Program Studi Teknik Elektro, Universitas Bengkulu) or the user requests the supplied Amplifier author guide. Because the supplied guide carries no effective date and references legacy Office formats, advise checking the current official OJS portal before submission. Never leak rules from `skripsi-docx` or `potensia-template.md` here.

## 2. Page Geometry & Column Architecture

| Parameter | Specification |
|---|---|
| **Language** | Standard Indonesian (*Bahasa Indonesia baku*) or English. |
| **Paper & Length** | **A4 portrait** (`210 × 297 mm`), **maximum 8 pages**. |
| **Margins** | Top `25 mm`, Bottom `20 mm`, Left `20 mm`, Right `20 mm`. |
| **Columns** | **Title/Author/Affiliation block:** `1 column`. **From Abstract onward through References:** `2 columns` with **`8 mm` (`~454 twips`) gutter** via a `Continuous` section break. |
| **Headers, Footers, Page Numbers** | **None** (suppress all page numbers, headers, and footers). |
| **Paragraph First-Line Indent** | `7.5 mm` (`0.75 cm`), set on paragraph style. |

## 3. Required Section Order & Typography (`Times New Roman`, `1.15` Line Spacing)

Ordered main sections: **Abstract** -> **Pendahuluan** -> **Kerangka Teoritis dan Pengembangan Hipotesis** -> **Metode Riset** -> **Hasil dan Pembahasan** -> (*optional* **Ucapan Terima Kasih**) -> **Penutup** -> **Referensi**.

| Element | Font Size & Style | Alignment & Spacing Notes |
|---|---|---|
| **Article Title** | `18 pt` Regular (Plain), Title Case | Centered |
| **Author Names** | `12 pt` Regular (Plain) | Centered |
| **Affiliation / Institution** | `10 pt` *Italic* | Centered |
| **Abstract & Keywords** | `10 pt` **Bold** | Justified; single paragraph, **max 200 words**, **English only** (do not add an Indonesian abstract unless current OJS rules demand it), followed by **$\ge$ 3 keywords**. |
| **Section Headings** | `11 pt` **Bold, Small Caps** | Centered; `Space Before = 6 pt`, followed by `1.5` line spacing to body text. |
| **Subheadings** | `10 pt` **Bold**, numbered | Left-aligned |
| **Body Text** | `10 pt` Regular (Plain) | Justified, `1.15` line spacing, `7.5 mm` first-line indent. |
| **Table/Figure Titles & References** | `9 pt` | Leave `6 pt` space after tables/figures before resuming body prose. |

## 4. Tables, Figures, Citations & Legacy Technical Rules

- **Tables & Figures:** Number sequentially in order of appearance; center within a single column (or span full page width at the top of a page via `Continuous` section breaks if an oversize table requires it; figures generally stay 1-column).
  - **Table title:** Placed **above** the table, with table number and table title on **separate lines**.
  - **Figure caption:** Number and title combined on **one line below** the image, **left-aligned**. Figures must use high-contrast **black-and-white / grayscale** legibility.
- **Citations & References:** Bracketed numeric citations in order of appearance (`[1]`, `[2]`) matched to a numbered reference list (`9 pt`). Never guess missing volume, page, proceedings, or DOI metadata.
- **Equations (Security Override):** The legacy guide requests *Equation Editor 3.0* or *MathType* and bans Word 2007 equations. Because Microsoft permanently removed *Equation Editor 3.0* in 2018 due to CVE-2017-11882 security vulnerabilities, **never attempt to create or embed OLE Equation 3.0 objects**. Use native modern Word OMML equations (or MathType if the author uses it) and note this technical substitution in the handoff report.
- **File Format (`.docx` vs `.doc`):** The legacy guide mentions Word 2003 `.doc`; produce clean `.docx` by default unless the editor explicitly requires `.doc` conversion and visual parity is verified.
- **Signed Declarations:** The guide includes a signed originality and copyright-transfer form. Never sign or execute declarations on the author's behalf; prepare an unsigned separate sheet only if requested and verified by the author.
