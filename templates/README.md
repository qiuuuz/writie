# writie Starter Templates Vault (`templates/`)

Pre-calibrated, 100% pure-black (`#000000`), 4-slot `Times New Roman` starter templates ready for direct use in Microsoft Word, Pandoc/Quarto (`--reference-doc`), and LaTeX/Overleaf.

| Template File | Specification | Recommended Use |
|---|---|---|
| `skripsi-indonesia-4433.docx` | A4, Margins `4-4-3-3 cm`, TNR `12 pt`, Double (`2.0`), `#000000` | Indonesian S1/S2/S3 Thesis & Quarto `--reference-doc` |
| `pkm-belmawa-4333.docx` | A4, Margins `4-3-3-3 cm`, TNR `12 pt`, `1.15` spacing, `#000000` | PKM Mahasiswa Belmawa / PIMNAS proposals |
| `buku-unesco-b5.docx` | UNESCO B5 (`15.5 × 23 cm`), TNR `11 pt`, `1.15` spacing, `#000000` | ISBN Monograph, Reference Book, & Textbook |
| `jurnal-2kolom-ojs.docx` | A4, 2-column body (`8 mm` gutter), TNR `10 pt`, `1.15`, `#000000` | Two-column national SINTA/OJS journals |
| `ieee-conference-starter.tex` | `IEEEtran` conference class, `booktabs`, `IEEEtran.bst` | IEEE International Conferences / Overleaf |
| `elsevier-elsarticle-starter.tex` | `elsarticle` preprint + Highlights + CRediT + `lineno` | Scopus Q1–Q4 Elsevier Journals |
| `springer-lncs-starter.tex` | `llncs` + `splncs04.bst` | Springer LNCS / CCIS / LNBIP Proceedings |
| `quarto-thesis-starter/` | `_quarto.yml` + `index.qmd` linked to `skripsi-indonesia-4433.docx` | Single-Source Quarto Thesis Book (DOCX + PDF) |

Rebuild all `.docx` starter templates anytime via:
```powershell
powershell -ExecutionPolicy Bypass -File scripts/build-templates.ps1
```
