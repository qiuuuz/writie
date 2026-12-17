# Statistical Test Selection, Psychometrics & APA Table Export Reference

## 1. Quantitative Test Decision Matrix

| Research Goal | Parametric Test (Assumptions Met) | Non-Parametric Alternative | Required Effect Size |
|---|---|---|---|
| Compare 2 independent groups | Independent-samples $t$-test (Welch's $t$ default!) | Mann–Whitney $U$ test | Cohen's $d$ / rank-biserial $r$ |
| Compare 2 paired / pre-post measurements | Paired-samples $t$-test | Wilcoxon signed-rank test | Cohen's $d_z$ |
| Compare $\ge 3$ independent groups | One-way ANOVA (+ Tukey/Games-Howell post-hoc) | Kruskal–Wallis $H$ (+ Dunn-Bonferroni) | $\eta^2$ / $\omega^2$ / $\epsilon^2$ |
| Compare $\ge 3$ repeated measures | Repeated-measures ANOVA (Greenhouse-Geisser) | Friedman test | Partial $\eta_p^2$ / Kendall's $W$ |
| Association between 2 continuous variables | Pearson $r$ | Spearman $\rho$ / Kendall $\tau_b$ | $r$ / $r^2$ |
| Association between 2 categorical variables | Chi-square ($\chi^2$) | Fisher's exact test (expected cell $< 5$) | Cramér's $V$ / Odds Ratio |
| Predict continuous outcome from $\ge 1$ predictors | Multiple OLS Regression (check VIF, residuals, HC3 robust SE) | Quantile / robust regression | $R^2$, Adjusted $R^2$, standardized $\beta$, $f^2$ |
| Predict binary outcome | Binary Logistic Regression | — | Odds Ratio ($\text{OR}$), 95% CI, Nagelkerke $R^2$, AUC |

## 2. Psychometric & Survey Checklist (Skripsi/Tesis/Jurnal Sosial-Ekonomi)

- **Construct Reliability:** Report Cronbach's $\alpha$ (and Composite Reliability / McDonald's $\omega$ for SEM-PLS/CB-SEM) for every multi-item scale (`--alpha-cols Q1,Q2,Q3,Q4` in `data_profiler.py`).
- **Multicollinearity:** Report **VIF** (flag if $\text{VIF} > 5$ or $> 10$) and Tolerance.
- **Locale Formatting:**
  - **Bahasa Indonesia:** Decimal comma (`M = 4,12; SD = 0,68; t(98) = 2,45; p = 0,016; d = 0,49`).
  - **English (APA 7):** Decimal point, omit leading zero on statistics bounded by $\pm 1$ (`M = 4.12, SD = 0.68, t(98) = 2.45, p = .016, d = 0.49`).

## 3. Monochrome APA / Tabel Terbuka Layout

Always format regression and descriptive tables cleanly without vertical borders:
- **Table Caption Above:** `Tabel 4.2 Hasil Analisis Regresi Linear Berganda (N = 142)`
- **Columns:** `Variabel | B | SE | β | t | p | VIF`
- **Table Note Below (`10 pt`):** `Catatan. R² = 0,42; Adjusted R² = 0,40; F(3, 138) = 33,14; p < 0,001.`
