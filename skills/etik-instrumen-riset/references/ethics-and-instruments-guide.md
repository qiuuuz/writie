# KEPK/IRB Ethics, Instrument Blueprints & Content Validity Reference

## 1. KEPPKN Indonesia / CIOMS 7 Ethical Standards Checklist

Every human-subject ethics protocol (health, psychology, education, social survey) should address:
1. **Nilai Sosial / Klinis:** Real benefit to society or target community.
2. **Nilai Ilmiah:** Sound methodology, justified sample size, and qualified investigators.
3. **Pemerataan Beban & Manfaat:** Fair inclusion/exclusion criteria; special safeguards for vulnerable groups (minors, pregnant women, patients, students/subordinates).
4. **Potensi Manfaat & Risiko:** Honest disclosure of physical, psychological, or privacy risks and concrete mitigation steps.
5. **Bujukan / Eksploitasi:** Reasonable transport/time compensation without coercive undue inducement.
6. **Kerahasiaan & Privasi (UU PDP No. 27/2022):** Pseudonymization (`P01, P02`), encrypted storage, restricted access, and retention/destruction timeline.
7. **PSP & *Informed Consent*:** Plain-language disclosure + voluntary written/electronic consent with unconditional right to withdraw.

## 2. Likert Questionnaire Hygiene Rules

- **Scale Choice:** State explicitly whether using 4-point (forced choice, no neutral), 5-point (`1 = Sangat Tidak Setuju` s.d. `5 = Sangat Setuju`), or 7-point Likert scale, and cite the methodological rationale.
- **No Double-Barreled Items:** Split *"Sistem ini mudah digunakan dan akurat"* into two separate items (`Ease of Use` vs. `Accuracy`).
- **Reverse-Scored (*Unfavorable*) Items:** Mark clearly in the *Kisi-Kisi* (`[R]`) so analysts remember to reverse-code before running `data_profiler.py --alpha-cols`!

## 3. Content Validity Benchmarks (Aiken's $V$ & CVI)

- **Aiken's $V$ Formula:** $V = \frac{\sum (r_i - l_0)}{n (c - 1)}$, where $r_i$ is rater score, $l_0$ is lowest scale value (`1`), $c$ is highest scale value (`4` or `5`), and $n$ is number of expert raters.
  - Typical pragmatic threshold: **$V \ge 0.75$–$0.80$** (for $n = 3$–$5$ experts, check exact Aiken 1985 critical table value for $\alpha = 0.05$).
- **I-CVI (Item Content Validity Index, 4-point scale):** Proportion of experts rating item `3` or `4` (relevant/very relevant). Target: **$\text{I-CVI} \ge 0.78$** (with $\ge 3$ experts, ideally `1.00` for 3–5 experts) and **$\text{S-CVI/Ave} \ge 0.90$**.
