# Research Methodology, Publication Figures & Peer-Review Reference

## 1. Methodology Selection & Validity Safeguards

| Paradigm | Common Designs | Mandatory Rigor Checks | Common Fatal Flaws to Catch |
|---|---|---|---|
| **Quantitative Observational / Survey** | Cross-sectional, cohort, panel econometrics, SEM-PLS / CB-SEM | Sampling frame, *a priori* power / minimum sample justification, construct validity (CFA/AVE/HTMT) & reliability ($\alpha / \omega$), common-method-bias check | Claiming causality (*"meningkatkan"*) from cross-sectional correlation; reporting $p$-values without effect sizes ($\beta, R^2, f^2, \text{OR}$). |
| **Experimental & AI/CS Empirical** | RCT, quasi-experiment (DiD, RDD), benchmark/ablation ML experiments | Randomization/control group parity, strict train/val/test split (no temporal or subject leakage), strong recent SOTA baselines, multi-seed mean $\pm$ SD, ablation study | Comparing only against outdated baselines; evaluating on training data; cherry-picking single random seeds. |
| **Qualitative** | Case study (Yin/Stake), phenomenology, grounded theory, ethnography | Purposive selection rationale, interview protocol/audit trail, coding stages (open/axial/selective or Braun & Clarke thematic), triangulation | Quantifying tiny qualitative samples as population percentages; quoting transcripts without analytical interpretation. |
| **Design Science (DSR) / R&D** | Hevner/Peffers DSR, ADDIE, Thiagarajan 4D | Explicit design requirements mapped to kernel theory; separate **expert validation**, **usability/practicality**, and **effectiveness testing** | Stopping at *"aplikasi berhasil dibuat dan valid menurut 2 ahli"* without empirical effectiveness/performance evaluation. |
| **Legal (*Ilmu Hukum*)** | Normative juridical, socio-legal / empirical | Primary/secondary/tertiary legal materials (*bahan hukum primer/sekunder*), explicit approaches (*statute, conceptual, case, comparative*), ratio decidendi analysis | Describing statutes chronologically without prescriptive legal argumentation (*preskripsi hukum*). |

## 2. Publication-Grade Figure & Table Standards

- **Resolution & Format:** Export **vector** (`.pdf` or `.svg` for LaTeX/Quarto) AND **high-resolution raster** (`300 DPI` minimum for color/halftone; `600 DPI` for line art/schematics in `.png`/`.tiff` for Word/OJS).
- **Accessibility & Print:** Use **Okabe-Ito** colorblind-safe colors (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`, `#F0E442`, `#56B4E9`, `#E69F00`, `#000000`) combined with distinct line styles (`-`, `--`, `-.`, `:`) and markers (`o`, `s`, `^`, `D`) so charts survive black-and-white printing.
- **Typography:** Axis labels `9–11 pt` matching manuscript scale; never leave raw variable names (`var_x1_log`) on axes; always include physical/measurement units (`Latency (ms)`, `Concentration (mg/L)`). State what error bars represent (`Error bars indicate 95% CI, n = 45`).

### Ready-to-Use Python `matplotlib` Publication Preset

```python
import matplotlib.pyplot as plt

OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#56B4E9", "#E69F00", "#000000"]

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 10,
    "legend.fontsize": 9,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.prop_cycle": plt.cycler(color=OKABE_ITO),
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
})
```

## 3. Q1 Desk-Reject Triggers & Thesis Examiner (*Sidang*) Rubric

### Top 8 Q1 Journal Desk-Reject Triggers
1. **No clear novelty beyond incremental local replication** (*"First study of X in City Y"* without generalizable theoretical mechanism).
2. **Mismatch with journal aims/scope** or ignoring pivotal papers in that exact field.
3. **Fatal methodological flaw** (data leakage, unvalidated ad-hoc questionnaire, confounded experiment, tiny underpowered sample).
4. **Abstract–Table–Text numerical contradictions** or statistical reporting errors caught by `statcheck`.
5. **Literature review is a descriptive summary** rather than critical synthesis establishing a gap.
6. **Discussion merely repeats Results** in words without explaining *why*, comparing against prior literature, or acknowledging limitations.
7. **Overclaimed conclusions** exceeding what the data/study design can support.
8. **Suspected fabricated/retracted citations** or undisclosed ethical/IRB requirements.

### Core Examiner Questions (*Simulasi Sidang S1 / S2 / S3*)
1. **Urgency & Gap:** *"Mengapa masalah ini penting diteliti sekarang, dan apa bedanya dengan penelitian [Penulis Tahun] yang paling mirip?"*
2. **Theoretical/Model Choice:** *"Mengapa memilih metode/teori X dibanding alternatif Y yang lebih baru atau lebih sederhana?"*
3. **Validity & Bias:** *"Apa ancaman bias terbesar pada sampel/data Anda, dan bagaimana Anda mengendalikannya?"*
4. **Anomalous Findings:** *"Mengapa hipotesis/variabel Z tidak signifikan (atau menyimpang dari teori), dan apa penjelasan ilmiah di balik temuan tersebut?"*
5. **Contribution Tier:** (S1) *"Apakah prosedur sudah tepat?"* | (S2) *"Apa pengembangan metodologis/analitis Anda?"* | (S3) *"Apa kebaharuan orisinal (novelty) teoretis/filosofis yang Anda sumbangkan bagi ilmu pengetahuan?"*
