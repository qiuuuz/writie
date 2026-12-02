# Catatan desain skill / Skill design notes

## Bahasa Indonesia

Repo addyosmani/agent-skills dipelajari sebagai contoh organisasi skill. Pola yang relevan lalu dirancang ulang untuk alur karya ilmiah:

1. **Pemetaan jenis permintaan.** Contoh repo memakai meta-skill untuk memilih workflow. Di sini, karya-ilmiah-router mengajukan satu pertanyaan jika jenis karya belum disebut: “Mau buat karya tulis ilmiah apa?”
2. **Cakupan tiap skill jelas.** Skripsi dan artikel jurnal dipisah agar aturan satu jenis dokumen tidak bocor ke jenis lain.
3. **Alur kerja dan gerbang mutu.** Tiap skill berisi langkah kerja, batas integritas akademik, dan status pemeriksaan yang dapat ditelusuri.
4. **Referensi bertahap.** Aturan template dipisahkan dari SKILL.md inti dan disimpan di dalam folder skill masing-masing. Ini menjaga konteks tetap ringkas serta membuat referensi ikut saat satu skill dipasang sendiri.
5. **Instalasi dijelaskan terpisah.** Format skill dibuat lintas vendor; cara install dan pemanggilan bergantung host. Tidak ada hook, plugin, command, atau API vendor yang diwajibkan untuk menulis dokumen.
6. **Adaptasi, bukan salinan.** Susunan kalimat dan prosedur ditulis sendiri untuk kebutuhan skripsi, artikel jurnal, dan template pengguna.

Contoh repo: https://github.com/addyosmani/agent-skills

## English

The addyosmani/agent-skills repository was studied as an example of skill organization. Relevant patterns were redesigned for academic writing:

1. **Request routing.** The example repository uses a meta-skill to select a workflow. Here, karya-ilmiah-router asks one question when the work type is missing: “What type of academic work would you like to create?”
2. **Clear scope.** Thesis and journal-article skills are separate so one document type's formatting does not leak into another.
3. **Workflow and quality gates.** Each skill defines steps, academic-integrity boundaries, and traceable check statuses.
4. **Progressive references.** Template rules are separated from the core SKILL.md and stored inside each skill folder. This keeps context focused and ensures references travel with single-skill installs.
5. **Separate installation guidance.** The skill format is vendor-neutral; installation and invocation depend on the host. No vendor hook, plugin, command, or API is required for document writing.
6. **Adaptation, not copying.** Wording and procedures were written for thesis writing, journal articles, and the user's supplied templates.

Example repository: https://github.com/addyosmani/agent-skills
