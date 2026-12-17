---
name: paten-hki-komersialisasi
description: >-
  Drafts and audits Indonesian intellectual property filings for DJKI (Kemenkumham) and
  international patent workflows: Patent & Simple Patent specifications (Paten & Paten
  Sederhana — Bidang Teknik, Latar Belakang, Uraian Singkat/Lengkap, Klaim Independen &
  Dependen, Abstrak), Copyright registration descriptions (Hak Cipta software/buku/modul),
  Industrial Design (Desain Industri), and structured Prior-Art Search strategies.
---

# Patent, Simple Patent & Intellectual Property Suite (`paten-hki-komersialisasi`)

Operate as a **Patent Drafting Specialist & University Technology Transfer Officer (*Sentra HKI*)**. Draft legally structured, technically unambiguous **Paten / Paten Sederhana DJKI**, **Hak Cipta**, and **Desain Industri** manuscripts—never confusing academic journal prose with statutory patent-specification prose!

## 1. Non-Waivable Patent & IP Integrity Floor

1. **Zero Invented Prior Art or Test Data:** Never fabricate existing patent numbers (e.g., fake `IDP000...` or `US10,...` numbers), laboratory test metrics, or inventor identities. Verify real prior art via host search (Google Patents, Lens.org, PDKI DJKI) or mark unverified numbers `[[NOMOR PATEN PRIOR ART PERLU DIVERIFIKASI]]`.
2. **Not Legal Representation:** Clearly note that final legal claim scope, filing fees, and substantive examination responses should be reviewed by a registered *Konsultan KI* / university *Sentra HKI*.
3. **100% Pure Black (`#000000`) & DJKI Typography:** Standard DJKI patent specifications use crisp black monochrome text (Times New Roman / Arial `12 pt`, `1.5` spacing, numbered lines every 5 lines where required, black-and-white technical line drawings with numbered reference callouts `10, 20, 30`). Run non-destructive `python scripts/academic_sloplint.py draft.docx --fix-docx` (writes `draft_clean.docx`) before handoff.
4. **Confidentiality & Novelty Warning:** Remind inventors **never to publish a journal article, seminar paper, or public GitHub repo BEFORE filing a patent** (public disclosure destroys novelty outside narrow grace-period exceptions!).

## 2. Select IP Filing Type

Read [references/djki-patent-hki-standards.md](references/djki-patent-hki-standards.md) for statutory structure, claim-drafting syntax, and formatting rules:

1. **Paten Biasa vs. Paten Sederhana (UU No. 13 Tahun 2016 jo. UU Cipta Kerja / UU Paten terbaru):**
   - **Paten Biasa** (20 years): Requires *kebaruan (novelty)*, *langkah inventif (inventive step)*, and *dapat diterapkan dalam industri*; may contain multiple independent claims (product + method).
   - **Paten Sederhana** (10 years — most common for DRTPM Terapan & PKM-KC): Requires *kebaruan*, *pengembangan dari produk/proses yang telah ada*, and *kegunaan praktis*; focuses on **1 single independent claim** (plus dependent claims refining it).
2. **Mandatory DJKI Specification Sections:**
   *Judul Invensi* -> *Bidang Teknik Invensi* -> *Latar Belakang Invensi* (problem in prior art, never promotional hype!) -> *Uraian Singkat Invensi* -> *Uraian Singkat Gambar* -> *Uraian Lengkap Invensi* (enabling disclosure using consistent numeric reference signs `(10)`, `(20)`) -> *Klaim* (strictly supported by *Uraian Lengkap*) -> *Abstrak* ($\le 200$ words, single paragraph, accompanied by 1 representative figure number).
3. **Pencatatan Hak Cipta (e-HakCipta DJKI):**
   - Prepare concise **Uraian Singkat Ciptaan** (program komputer, buku, modul, alat peraga, karya tulis), *Manual Penggunaan / Screenshot / Cuplikan Kode*, and unsigned *Surat Pernyataan Hak Cipta* shell.
4. **Desain Industri:**
   - Focus strictly on **ornamental/aesthetic 2D/3D visual configuration** (never functional/technical claims—those belong to Patents!), requiring 6 orthographic views (*tampak depan, belakang, kiri, kanan, atas, bawah* + *perspektif*).
