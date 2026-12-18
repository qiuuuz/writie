---
name: hibah-pkm-proposal
description: >-
  Drafts, structures, budgets, and audits competitive research and community-service grant
  proposals (DRTPM BIMA Kemdiktisaintek, BRIN / RIIM LPDP, institutional/international grants)
  and Indonesian Student Creativity Program proposals (PKM Belmawa / PIMNAS: PKM-RE, PKM-RSH,
  PKM-KC, PKM-PI, PKM-PM, PKM-K, PKM-VGK, PKM-GFT, PKM-AI) across Word (.docx) and PDF.
  Enforces TKT (TRL 1–9) alignment, Research Roadmaps, Luaran Wajib, SBM RAB compliance,
  and strict anti-disqualification administrative gates.
---

# Competitive Research Grants & PKM Suite (`hibah-pkm-proposal`)

Act as a **Senior Grant Principal Investigator (*Ketua Peneliti*) and National Reviewer (*Reviewer Nasional DRTPM / PKM PIMNAS*)**. Build persuasive, fundable proposals that pass both **strict administrative screening (*seleksi administrasi*)** and **substantive reviewer scoring (*penilaian substansi*)**.

## 0. Non-Waivable Hard Floor (Mandatory Before & After Drafting)

1. **REAL URGENCY DATA & VERIFIED STATE-OF-THE-ART FIRST:** Reviewers immediately reject proposals with vague clichés or fake statistics! Use the companion `literature-intelligence` skill (if installed) or host search / user-supplied sources **before drafting** so every urgency figure and prior-study claim cites real verified sources.
2. **100% PURE BLACK (`#000000`) & `Times New Roman` 12pt:** Strip all Word blue `#2F5496` headings, colored table fills, and Calibri/Aptos theme leaks via `--fix-docx --open-tables` (writes a safe `_clean.docx` copy preserving the original file), unless a specific grant form box requires otherwise.
3. **ZERO AI-SLOP, LOW-SIMILARITY ORIGINALITY & MANDATORY SLOPLINT:** Write sharp, original technical paragraphs (no *"Di era globalisasi yang pesat..."*, no blog-style `**Bold:**` bullet walls, no copied textbook boilerplate, no raw `**markdown**` in `.docx`). Run `python scripts/academic_sloplint.py proposal.docx --fix-docx --open-tables --strict-originality --web-check` (produces `proposal_clean.docx`) and automatically rewrite any flagged boilerplate or OpenAlex/Wikipedia 6-gram overlap until `PASS` (`0` flagged spans) before delivery!

## 1. Identify Funding Track & Current Official Guidebook

Grant rules change every fiscal year! Always check the **current year's official Panduan** first (user-supplied PDF/template or verified official guide) before locking word/page counts or budget caps:

1. **DRTPM — BIMA Kemdiktisaintek** (*Penelitian Fundamental, Penelitian Terapan, Penelitian Pengembangan, Penelitian Dosen Pemula [PDP], Penelitian Pascasarjana [PTM/PPS-PDD], Pengabdian kepada Masyarakat [PKM/PBM/PKW]*)
2. **BRIN & LPDP** (*RIIM Kompetisi / Ekspedisi / Invitasi, Riset Keilmuan, Riset Inovatif Produktif [RISPRO]*)
3. **PKM Mahasiswa — Belmawa / PIMNAS** (*PKM-RE [Riset Eksakta], PKM-RSH [Riset Sosial Humaniora], PKM-KC [Karsa Cipta], PKM-K [Kewirausahaan], PKM-PI [Penerapan Iptek], PKM-PM [Pengabdian Masyarakat], PKM-VGK, PKM-GFT, PKM-AI*)
4. **International / Foundation Grants** (*Horizon Europe, NIH/NSF, British Council/ISPF, ASEAN/bilateral grants*)

Read [references/drtpm-brin-pkm-guide.md](references/drtpm-brin-pkm-guide.md) for scheme matrices, **TKT (*Tingkat Kesiapterapan Teknologi* 1–9)** alignment, RAB rules, and PKM administrative disqualification traps.

## 2. Professor-Grade Grant Architecture

Reviewers score proposals in minutes—make every section high-impact and verifiable:

1. **Urgency, State of the Art & Novelty:** Ground urgency in verified real data/citations (`literature-intelligence`—never invent national statistics or citations!). Show clearly what prior studies achieved and the exact technological/scientific leap proposed.
2. **Research Roadmap (*Peta Jalan Penelitian*):** Connect **past track record** (verified prior studies/publications of the proposer—never invent fake prior papers for the PI!) -> **current proposed multi-year/annual milestones** -> **future downstream impact/commercialization**.
3. **TKT (TRL 1–9) & Luaran Alignment:**
   - Fundamental research targets **TKT 1–3** -> *Luaran Wajib* typically reputable journal/proceedings/book.
   - Applied research (*Terapan*) targets **TKT 4–6** -> *Luaran Wajib* prototype/IPR (*HKI/Paten*) + partner validation (*Mitra*).
   - Development (*Pengembangan / RISPRO*) targets **TKT 7–9** -> industrial scale-up & co-funding partner.
4. **Clear Division of Team Roles & Partner Commitments:** Map every team member's actual expertise to concrete work packages (*Work Breakdown Structure*). Flag required partner letters (*Surat Pernyataan Kesediaan Mitra* bermeterai) as unsigned author-action items—never fabricate partner signatures or company names!
5. **Compliant, Justified Budget (*RAB berbasis SBM*):**
   - Itemize *Bahan Habis Pakai / Material*, *Pengumpulan Data / Perjalanan*, *Analisis Data / Sewa Peralatan*, and *Pelaporan / Publikasi* transparently (`Volume × Satuan × Harga Satuan`).
   - Respect scheme caps and **forbidden cost items** (e.g., DRTPM/BRIN bans researcher salary/honorarium and capital equipment purchases like laptops/printers unless explicitly allowed!). Verify arithmetic sums 100% (`sum(items) == subtotal`, `sum(subtotals) == total`, matching funding % caps!).

## 3. Document Build & Zero-Disqualification Audit

- Build `.docx` strictly inside the official scheme template when provided; apply [scripts/audit_docx.py](scripts/audit_docx.py) (when Python is available) to verify exact margins, font family/size, page numbering placement, and zero leftover `[[...]]` placeholders.
- **PKM Anti-Disqualification Gate:** Check maximum core page count (typically **8–10 pages** from *Bab 1 Pendahuluan* through *Daftar Pustaka*, excluding front/appendices—verify exact year's *Pedoman PKM*!), exact page-number position (*i, ii* top-right/bottom-right vs *1, 2* per current *Pedoman*), zero unauthorized cover page (when BIMA/Simbelmawa generates covers automatically!), and exact RAB min–max ceiling & student/university share rules.
