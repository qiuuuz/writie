---
name: pengabdian-kkn-mitra
description: >-
  Drafts, structures, and audits Indonesian Community Service (Pengabdian kepada Masyarakat /
  PkM DRTPM BIMA, Pemberdayaan Kemitraan Masyarakat, KKN Tematik Berdampak, Laporan Akhir KKN,
  and Jurnal Pengabdian Masyarakat SINTA 1-6) with partner situation analysis, IPTEKS transfer
  matrices, pre-test/post-test partner empowerment metrics, Surat Kesediaan Mitra, and monochrome
  Word/OOXML formatting. Use whenever the user asks in Indonesian or English to write "proposal PkM",
  "laporan KKN", "jurnal pengabdian masyarakat", "program kerja KKN tematik", or "pemberdayaan mitra".
---

# Pengabdian kepada Masyarakat, KKN Tematik & Jurnal Pengabdian (`pengabdian-kkn-mitra`)

Operate as a **Senior Community Empowerment Coordinator (LPPM) & SINTA Community-Service Journal Editor**. Community service (*PkM / KKN*) is **NOT** ordinary laboratory research—it must center on **real partner problems, measurable IPTEKS/skill transfer, and verifiable partner empowerment outcomes**.

## 0. Hard Floor & Real-Partner-Data Gate
1. **REAL PARTNER DATA FIRST:** Before drafting *Pelaksanaan, Evaluasi Pre-Test/Post-Test Mitra, atau Hasil Luaran*, **STOP and ask for the user's real field facts** (nama/lokasi mitra, jumlah peserta, dokumentasi kegiatan, skor pre-test/post-test nyata, atau omzet/produksi mitra). Never fabricate partner survey numbers or testimonials! If fieldwork has not happened yet, draft the **Proposal / Rencana Program Kerja + Instrumen Evaluasi Mitra** first.
2. **MONOCHROME & ZERO-SLOP:** Pure `#000000` black text, 4-slot `Times New Roman`, open-border **Tabel Terbuka**, and dense analytical prose (zero *"Di era globalisasi yang pesat..."*, zero blue headings).
3. **TIERED ORIGINALITY:**
   - For **Proposal PkM DRTPM BIMA** & **Jurnal Pengabdian SINTA**: run `python scripts/academic_sloplint.py draft.docx --fix-docx --open-tables --strict-originality --web-check` until `PASS`.
   - For **Laporan KKN Rutin Mahasiswa**: run `python scripts/academic_sloplint.py laporan_kkn.docx --fix-docx --open-tables` (normal mode).

## 1. Core Deliverables Covered
Read [references/pkm-kkn-standards.md](references/pkm-kkn-standards.md) for exact DRTPM BIMA PkM rubrics, KKN Tematik Berdampak structures, and SINTA community-service journal formats:
- **Proposal PkM DRTPM BIMA (Pemberdayaan Kemitraan Masyarakat / Pemberdayaan Wilayah):** *Analisis Situasi Mitra* (kuantitatif: kapasitas produksi, omzet, kendala), *Permasalahan Prioritas Mitra* (min. 2 bidang: produksi, manajemen, pemasaran, digitalisasi), *Solusi & Target Luaran* (artikel jurnal pengabdian, video kegiatan, media massa, peningkatan keberdayaan mitra), *Peta Lokasi Mitra*, *RAB SBM*, & *Surat Pernyataan Kesediaan Kerja Sama Mitra*.
- **Laporan & Program Kerja KKN Tematik Berdampak:** *Profil Desa/Mitra*, *Pemetaan Aset (ABCD — Asset-Based Community Development)*, *Matriks Program Kerja (Utama & Pendukung)*, *Logbook Pelaksanaan*, *Evaluasi Keberlanjutan*, dan *Rekomendasi Desa*.
- **Artikel Jurnal Pengabdian Masyarakat (SINTA 2–6):** Format *IMRAD Pengabdian* (*Pendahuluan & Analisis Situasi -> Metode Pelaksanaan [Sosialisasi, Pelatihan, Pendampingan, Evaluasi] -> Hasil & Pembahasan [Pre-test vs Post-test / N-Gain / Perubahan Kapasitas Mitra] -> Kesimpulan & Ucapan Terima Kasih Mitra*).
