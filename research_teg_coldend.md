# Traceable TEG material data, contact/bypass factors, and independent Stirling cold-end evidence

**Prepared:** 2026-12-04 · **Purpose:** replace illustrative α(T), ρ(T), k(T) arrays for Bi₂Te₃ (300–550 K) and PbTe (500–850 K) in the Stirling–TEG simulation with measured, traceable data; assess the assumed factors r_f = 1.15 and k_f = 1.05; find independent published evidence on Stirling power vs cooler temperature.

**Method / honesty rule used throughout:** every number below was *seen* in an accessible document (full text, publisher page, PMC/IOP open version, or manufacturer PDF) and is given with document + table/figure/section + URL/DOI. Values obtained only by unit conversion or by evaluating a printed polynomial are labelled **[derived — arithmetic only]**. Values that appear only in a figure (no printed numbers) are **not** digitised and are marked as such. Section A = verified from an accessible document; Section B = secondary-source reports (abstracts, search-indexed excerpts, other papers quoting the source); Section C = not obtainable.

**⚠ Correction to the brief:** "Witting et al. 2019, npj Comput. Mater." does not exist under that journal. The paper is Witting, Chasapis, Ricci, Peters, Heinz, Hautier & Snyder, *"The Thermoelectric Properties of Bismuth Telluride"*, **Advanced Electronic Materials 5 (2019) 1800904, DOI 10.1002/aelm.201800904**. Its full text is paywalled (see §C) — do not cite it as the source of any number below.

---

# A. VERIFIED FROM ACCESSIBLE DOCUMENTS

## A1. Bi₂Te₃-based alloys — the best traceable multi-temperature compilation found

**Source A1:** Ghosh, Biswas et al., *"Key properties of inorganic thermoelectric materials — tables (version 1)"*, J. Phys. Energy **4** (2022) 022002, **Table 1 (Tellurides)**. Open access.
URL: https://iopscience.iop.org/article/10.1088/2515-7655/ac49dc — DOI: 10.1088/2515-7655/ac49dc

**Critical caveat on the k column:** Table 1's thermal-conductivity column is **κ_L (lattice only)**, *except* rows explicitly marked "(kT)", which are total κ. A simulation needing total k must add κ_e (≈ LσT) itself, or use a "(kT)" row. ρ below is **[derived]** as ρ = 1/σ from the printed σ (Ω⁻¹cm⁻¹ → Ω·m: ρ[Ω·m] = 1/(100·σ)).

### p-type (Bi,Sb)₂Te₃

| Composition (as printed) | T (K) | S (µV/K) | σ (Ω⁻¹cm⁻¹) | ρ [derived] (µΩ·m) | κ_L (W/m·K) | zT | Table ref |
|---|---|---|---|---|---|---|---|
| Bi_xSb_2−xTe₃ | 300 | 186 | 1242 | 8.05 | 0.60 | 1.2 | [42] |
| Bi_xSb_2−xTe₃ | 373 | 212 | 845 | 11.83 | 0.44 | 1.4 | [42] |
| Bi₀.₅Sb₁.₅Te₃ | 320 | 241 | 647 | 15.46 | 0.33 | 1.86 | [45] |
| Bi₀.₅Sb₁.₅Te₃ | 350 | 237 | 600 | 16.67 | 0.65 | 1.24 | [71] |
| Bi₀.₅Sb₁.₄₉₅Cu₀.₀₀₅Te₃ | 300 | 154 | 1371 | 7.29 | 0.34 | 0.97 | [70] |
| Bi₀.₅Sb₁.₄₉₅Cu₀.₀₀₅Te₃ | 450 | 201 | 610 | 16.39 | 0.31 | 1.4 | [70] |
| Bi₀.₃Sb₁.₆₂₅In₀.₀₇₅Te₃ | 300 | 185 | 890 | 11.24 | 0.61 | 0.75 | [69] |
| Bi₀.₃Sb₁.₆₂₅In₀.₀₇₅Te₃ | 500 | 220 | 618 | 16.18 | **1.09 (total kT)** | 1.4 | [69] |
| Bi₀.₄Sb₁.₆Te₃ | 323 | 232 | 778 | 12.85 | **1.03 (total kT)** | 1.38 | [72] |

### n-type Bi₂(Te,Se)₃

| Composition (as printed) | T (K) | S (µV/K) | σ (Ω⁻¹cm⁻¹) | ρ [derived] (µΩ·m) | κ_L (W/m·K) | zT | Table ref |
|---|---|---|---|---|---|---|---|
| Bi₂Te₂.₇Se₀.₃ | 300 | −190 | 963 | 10.38 | 0.70 | 0.90 | [73] |
| Bi₂Te₂.₇Se₀.₃ | 398 | −209 | 670 | 14.93 | **1.14 (total kT)** | 1.04 | [73] |
| Bi₂Te₂.₇Se₀.₃ | 300 | −167 | 591 | 16.92 | 0.44 | 0.68 | [47] |
| Bi₂Te₂.₇Se₀.₃ | 480 | −198 | 480 | 20.83 | 0.36 | 1.23 | [47] |
| Bi₁.₈Sb₀.₂Te₂.₇Se₀.₃ + 15% Te | 300 | −171 | 1231 | 8.12 | 0.41 | 1.0 | [46] |
| Bi₁.₈Sb₀.₂Te₂.₇Se₀.₃ + 15% Te | 425 | −198 | 819 | 12.21 | 0.38 | 1.4 | [46] |

**What this gives the simulation:** genuine measured S and σ at 2 temperatures per specimen, spanning 300–500 K, for exactly the commercial compositions (p-Bi₀.₅Sb₁.₅Te₃, n-Bi₂Te₂.₇Se₀.₃). **What it does not give:** a dense α(T)/ρ(T)/k(T) curve, and total k for most rows. Note the specimen-to-specimen spread is large (e.g. n-type ρ at 300 K: 10.4 vs 16.9 µΩ·m for two different Bi₂Te₂.₇Se₀.₃ specimens, refs [73] vs [47]) — any single "Bi₂Te₃ dataset" carries at least this much specimen uncertainty, and the paper should say so.

**Per-couple α [derived]:** e.g. at ~300 K, α_couple = S_p − S_n = 186 − (−190) = **376 µV/K** (refs [42]+[73]); at ~320–350 K using Bi₀.₅Sb₁.₅Te₃ (241) and the 300 K n-value this mixing of specimens/temperatures is **not** recommended — keep p and n legs from paired rows where possible.

## A2. Bi₂Te₃ — temperature-dependent polynomials quoted in a peer-reviewed modelling paper (secondary fit, use with care)

**Source A2:** Heliyon **8** (2022) e10025, **Table 2** ("Material properties used for the modeling [33, 34, 35]"), DOI 10.1016/j.heliyon.2022.e10025. Open access: https://pmc.ncbi.nlm.nih.gov/articles/PMC9399165/table/tbl2/

Printed polynomials (T in K; α in V/K, ρ in Ω·m, k in W/m·K):

- p-Bi₂Te₃: α = 2.71×10⁻³ −2.58×10⁻⁵T +9.59×10⁻⁸T² −1.51×10⁻¹⁰T³ +8.53×10⁻¹⁴T⁴; ρ = 3.94×10⁻⁵ −3.12×10⁻⁷T +9.52×10⁻¹⁰T² −8.07×10⁻¹³T³
- n-Bi₂Te₃: α = 4.29×10⁻⁵ −9.75×10⁻⁷T +9.56×10⁻¹⁰T² +1.39×10⁻¹³T³; ρ = 5.40×10⁻⁵ −3.40×10⁻⁷T +8.29×10⁻¹⁰T² −6.06×10⁻¹³T³; k = −1.27 +0.02T −3.41×10⁻⁵T² +2.18×10⁻⁸T³ −1.55×10⁻¹⁵T⁴

**[Derived — evaluating the printed α and ρ polynomials]:**

| T (K) | p α (µV/K) | p ρ (µΩ·m) | n α (µV/K) | n ρ (µΩ·m) | n k (W/m·K) |
|---|---|---|---|---|---|
| 300 | +214.9 | 9.69 | −159.8 | 10.25 | 2.25 |
| 400 | +253.7 | 15.27 | −185.2 | 11.86 | 2.67 |
| 500 | +241.3 | 20.53 | −188.2 | 15.50 | 2.93 |

**⚠ Do NOT use the p-type k polynomial as printed:** it reads 13.04 −0.14T +5.81×10⁻⁴T² −1.03×10⁻⁶T³ **+6.62×10⁻⁵T⁴**, which evaluates to ~5×10⁵ W/m·K at 300 K — an obvious typographical error in the T⁴ coefficient in the published table. The original sources [33–35] of that table were not accessible to verify the intended coefficient (§C). Also note the n-type k from this fit (2.25–2.93 W/m·K) is substantially higher than the total-k values in Source A1 (1.03–1.14 W/m·K) — the two sources are **not** consistent, and this discrepancy must be acknowledged whichever is adopted. These polynomials are literature *fits used for modelling*, not a primary measured dataset; provenance is one step weaker than A1.

## A3. Bi₂Te₃ — manufacturer / single-point measured values (verified)

1. **EVERREDtronics, "Thermoelectric Materials" page** (manufacturer, Bi₂Te₃-based ingot material, "up to around 450 K"): https://www.everredtronics.com/thermoelectric-materials/
   - p-type: k = 1.2–1.6 W/m·K; S = 200–230 µV/K; σ = 850–1250 (in units of 10² S/m, i.e. 8.5×10⁴–1.25×10⁵ S/m ⇒ ρ [derived] ≈ 8.0–11.8 µΩ·m); ZT ≥ 1.1 at 300 K.
   - n-type: k = 1.2–1.6 W/m·K; S = 205–235 µV/K (magnitude); σ = 950–1250 ×10² S/m (ρ [derived] ≈ 8.0–10.5 µΩ·m); ZT ≥ 1.0 at 300 K.
   - No temperature dependence given — room-temperature specification ranges only.
2. **Thermal Design, 2nd ed., Appendix E, Table E.1** (O'Reilly preview, open): https://www.oreilly.com/library/view/thermal-design-2nd/9781119685975/b05.xhtml
   - p-Bi₂Te₃ single crystal, 300 K: |α| = 230 µV/K, σ = 500 (Ω·cm)⁻¹ (ρ [derived] = 20.0 µΩ·m), k_e = 0.6, **k_total = 2.0 W/m·K**, ZT = 0.5 (source cited there: Jeon et al.).
   - p-BiSbTe nanocomposite, 400 K: |α| = 220 µV/K, σ = 700 (Ω·cm)⁻¹, k_e = 0.6, **k_total = 1.0 W/m·K**, ZT = 1.4 (Poudel et al.).
   - n-Bi₂Te₂.₇Se₀.₃ nanocomposite, 400 K: |α| = 210 µV/K, σ = 700 (Ω·cm)⁻¹, k_e = 0.6, **k_total = 1.2 W/m·K**, ZT = 1.0 (Yan et al.).
3. **TECTEG module TEG2-126LDT datasheet** (Bi₂Te₃ module, module-level — verified PDF): http://tecteg.com/wp-content/uploads/2026/05/TEG2-126LDT-Spec.-sheet.1.1.pdf
   - At T_h = 200 °C, T_c = 30 °C: V_oc = 8.6 V, matched-load R = 6.0 Ω, V_load = 4.3 V, I_load = 0.7 A, P_max = 3.0 W, heat flow through module = 52 W; module 40×40×5.1 mm; AC resistance 3.8–4.2 Ω measured at 27 °C, 1000 Hz.
   - Low-ΔT points also printed (e.g. T_h = 40 °C, T_c = 30 °C: matched-load V = 0.6 V, I = 0.03 A, R_load = 4.5 Ω).
   - **[Derived]:** with 126 couples (from the part number / standard TECTEG nomenclature — *not printed in the excerpt verified*, so treat cautiously), α_module = V_oc/ΔT = 8.6/170 ≈ 50.6 mV/K ⇒ ≈ 402 µV/K per couple — consistent with A1's ~376 µV/K at 300 K.
4. **n-type Bi₂Te₃ single crystal, Chin. Phys. B 23 (2014) 117202** (open PDF: https://cpb.iphy.ac.cn/en/article/pdf/preview/10.1088/1674-1056/23/11/117202.pdf): at 300 K, S = −245 µV/K, σ = 5.6×10⁴ S/m (ρ [derived] = 17.9 µΩ·m), power factor 3.3×10⁻³ W/(K²·m), ZT = 0.74; properties measured 300–520 K but the T-dependence is in figures only (not digitised here).

**Bottom line for Bi₂Te₃:** No single open source provides a dense, primary, measured α(T)+ρ(T)+k_total(T) table 300–550 K for a named commercial specimen. The defensible construction is: **S(T) and σ(T) anchored on A1's measured points (300–500 K) + total k anchored on the "(kT)" rows of A1 / Table E.1 values (1.0–1.2 W/m·K at ~400 K for nanocomposites; 2.0 W/m·K at 300 K for single crystal)**, with the specimen spread stated. A2's polynomials may be used only as a smooth interpolant, with the p-k typo and the k discrepancy disclosed.

---

## A4. PbTe — measured data, including BELOW 500 K (the key gap)

### A4.1 Compilation table (same source as A1)

**Source:** J. Phys. Energy 4 (2022) 022002, **Table 1**, PbTe rows. URL/DOI as in A1. κ column is κ_L unless marked (kT). ρ is **[derived]** = 1/(100σ).

**p-type PbTe:**

| Composition | T (K) | S (µV/K) | σ (Ω⁻¹cm⁻¹) | ρ [derived] (µΩ·m) | κ_L (W/m·K) | zT | Ref |
|---|---|---|---|---|---|---|---|
| PbTe:Na (n_H ≈ 9×10¹⁹) | **300** | 62 | 2840 | 3.52 | 2.05 | 0.10 | [95] |
| PbTe:Na (n_H ≈ 9×10¹⁹) | 750 | 270 | 338 | 29.6 | 0.80 | 1.4 | [95] |
| Pb₀.₉₈Na₀.₀₂Te–4%SrTe | **300** | 79 | 1452 | 6.89 | 1.96 | 0.09 | [28] |
| Pb₀.₉₈Na₀.₀₂Te–4%SrTe | 915 | 281 | 297 | 33.7 | 0.52 | 2.2 | [28] |
| PbTe₀.₈₅Se₀.₁₅–2%Na | **300** | 50 | 2427 | 4.12 | 1.41 | 0.06 | [15] |
| PbTe₀.₈₅Se₀.₁₅–2%Na | 850 | 222 | 485 | 20.6 | 0.52 | 1.8 | [15] |
| PbTe–2%MgTe–2%Na₂Te | **300** | 67 | 2388 | 4.19 | 2.05 | 0.10 | [98] |
| PbTe–2%MgTe–2%Na₂Te | 780 | 250 | 397 | 25.2 | 0.74 | 1.6 | [98] |
| Pb₀.₉₈Tl₀.₀₂Te | **300** | 137 | 431 | 23.2 | **2.17 (total)** | 0.10 | [14] |
| Pb₀.₉₈Tl₀.₀₂Te | 773 | 332 | 172 | 58.1 | **0.95 (total)** | 1.5 | [14] |

**n-type PbTe:**

| Composition | T (K) | S (µV/K) | σ (Ω⁻¹cm⁻¹) | ρ [derived] (µΩ·m) | κ_L (W/m·K) | zT | Ref |
|---|---|---|---|---|---|---|---|
| PbTe₀.₉₉₈₈I₀.₀₀₁₂ | **300** | −83 | 3436 | 2.91 | 1.53 | 0.27 | [105] |
| PbTe₀.₉₉₈₈I₀.₀₀₁₂ | 723 | −206 | 571 | 17.5 | 0.78 | 1.4 | [105] |
| PbTe:I (1.8×10¹⁹ cm⁻³) | **300** | −81 | 3816 | 2.62 | **3.32 (total)** | 0.22 | [106] |
| PbTe:I (1.8×10¹⁹ cm⁻³) | 725 | −212 | (not printed) | — | — | 1.39 | [106] |
| PbTe–4%InSb | **323** | −132 | 428 | 23.4 | 2.25 | 0.09 | [40] |
| PbTe–1%CdTe–0.055%PbI₂ | **300** | −88 | 2901 | 3.45 | 0.89 | 0.21 | [104] |
| PbTe–1%CdTe–0.055%PbI₂ | 720 | −225 | 322 | 31.1 | 0.50 | 1.2 | [104] |

**This directly resolves the sub-500 K question:** measured PbTe at 300–323 K is *not* an extrapolation into the unknown — S, σ and κ_L at 300 K are tabulated above from at least six independent specimens. Typical 300 K values for optimally doped material: |S| ≈ 50–137 µV/K, ρ ≈ 2.6–6.9 µΩ·m (heavily doped) up to ~23 µΩ·m (lightly doped), κ_L ≈ 1.4–2.25 W/m·K, total k ≈ 2.2–3.3 W/m·K. Note ρ *rises* strongly with T (e.g. PbTe:Na 3.5 → 29.6 µΩ·m, 300 → 750 K) and |S| rises (62 → 270 µV/K) — a flat or linearly-extrapolated sub-500 K table that does not show this trend is wrong in shape, not just in level.

### A4.2 Primary measured PbTe dataset with explicit 300 K values and a 300–630 K range

**Source A4.2:** Gainza et al., *"Influence of Nanostructuration on PbTe Alloys Synthesized by Arc-Melting"*, Materials **12** (2019) 3783. Open access: https://pmc.ncbi.nlm.nih.gov/articles/PMC6888120/ (PMCID PMC6888120).

- Specimens: pristine PbTe (n-type in this preparation, n ≈ 1.9×10¹⁸ cm⁻³, slight Te deficiency f_occ = 0.986(5) by NPD, Table 1), Pb₀.₉₉Sb₀.₀₁Te, and LAST18 (Ag₀.₀₅Sb₀.₀₅Pb₀.₉₀Te). Transport measured 2–390 K (PPMS) and above RT to ~630 K (homemade apparatus), §2.
- **Table 2 (all at 300 K)** — pristine PbTe, this work: **k = 1.6 W/m·K, S = −215 µV/K, ρ = 1×10⁻⁴ Ω·m (= 100 µΩ·m)**. (High ρ because this specimen is lightly doped — contrast A4.1's optimally doped specimens.)
- Table 2 also reproduces, at 300 K, Pei et al.'s PbTe (n = 4.3×10¹⁸ cm⁻³): **k = 2.1 W/m·K, S = −170 µV/K, ρ = 1.2×10⁻⁵ Ω·m (12 µΩ·m)**; and a heavily doped PbTe (n = 9.4×10¹⁹): k = 5.5, S = −40 µV/K, ρ = 1×10⁻⁶ Ω·m.
- Text (§3, discussing Fig. 5): pristine PbTe k falls monotonically above the ~30 K Umklapp maximum to **1.6 W/m·K at RT**; other authors ~2 W/m·K. Mobility of this specimen 205 cm²/V·s at RT.
- Text (§3, discussing Fig. 6): LAST18 S reaches **+620 µV/K at 480 K** and **+540 µV/K at 580 K** (printed numbers); pristine PbTe ρ "stood below 1×10⁻³ Ω·m from RT up to 550 K"; power factor beyond 500 K = 0.33 (PbTe) and 0.23 (LAST18) mW·m⁻¹K⁻². ZT ≈ 0.59 at 630 K for pristine PbTe (calculated using RT k as a lower-limit bound — authors' own stated method).
- The full α(T), ρ(T) curves 300–630 K exist only as **Figures 5 and 6** — no printed table; **not digitised here** (per the no-digitise-guess rule). If the simulation needs those curves, they must be digitised from the open-access figures with the digitisation stated in the paper, or the authors contacted.

### A4.3 Manufacturer PbTe specification (verified PDF)

**Source A4.3:** TECTEG, *"Raw alloyed TEG power material, P & N-type PbTe"* ingot datasheet (PbTe-P / PbTe-N, Ø22×61 mm): https://tecteg.com/wp-content/uploads/2015/10/Ingot-Raw-Material-PbTe-N-and-P.pdf — "ALL measurements are performed between 300 & 700 K":

| Quantity | p-type | n-type | Condition (as printed) |
|---|---|---|---|
| Electrical conductivity σ | 900–1200 ×10² S/m | 900–1200 ×10² S/m | 300 K (ρ [derived] ≈ 8.3–11.1 µΩ·m) |
| Seebeck α | 100–180 µV/K | 250–350 µV/K (magnitude) | 500–700 K |
| Thermal conductivity k | 1.1–2.0 W/m·K | 2.2–3.0 W/m·K | 300–700 K |
| Power factor | ≥ 0.0018 W/m·K² | ≥ 0.0048 W/m·K² | 600 K |
| Peak ZT | ≥ 0.9 | ≥ 1.1 | (temperature not printed in excerpt) |

EVERREDtronics' PbTe page (same URL as A3.1) independently gives the same σ range (900–1200 ×10² S/m) and k ranges, and states measurements over 300–700 K.

**Bottom line for PbTe:** Use A4.1 for anchored measured points at 300 K and at 720–915 K (interpolation between two *measured* endpoints is far more defensible than the current 500 K-start table with an invented sub-500 K extension); use A4.3 as the commercial-material cross-check (its 300 K σ and 500–700 K α brackets overlap A4.1). The 400–500 K interval still has no printed measured point in any source found — interpolation between the 300 K and ≥720 K anchors, disclosed as interpolation, is the honest treatment.

---

## A5. Contact resistance and thermal bypass — measured values, and what r_f = 1.15 / k_f = 1.05 actually imply

### A5.1 Measured electrical contact resistivity ρ_c

| Value | System / context | Source (verified location) |
|---|---|---|
| **< 7×10⁻⁶ Ω·cm²** (abstract: "below 7×10⁻⁶"; body: "of 10⁻⁶ Ω·cm²") | Skutterudite tubular TEG, modified resistance welding; ΔT = 425 K, power density 0.52 W/cm² | Kim et al., Materials 2020 — https://www.mdpi.com/654628 (abstract + §1/conclusions as indexed) |
| **~1 µΩ·cm² (1×10⁻⁶ Ω·cm²)** | Ti contact hot-pressed on nanostructured half-Heusler; device 8.9 W/cm², 8.9% at ΔT = 678 °C | J. Electron. Mater. 2016 — https://link.springer.com/article/10.1007/s11664-016-4692-1 (abstract) |
| **10⁻⁵–10⁻⁷ Ω·cm²** (range studied; COP gain 1.5–2.5× if reduced to the 10⁻⁷ minimum) | Bi₂Te₃-based TEC modules for IR detectors, Table I: "Contact resistance r_c (Ω cm²): 10⁻⁵–10⁻⁷" | J. Appl. Phys. 137 (2025) 094503 — https://pubs.aip.org/aip/jap/article/137/9/094503/3338890 (abstract + Table I) |
| **Device-level:** total resistance 230 mΩ = legs 210 mΩ + contacts/electrodes 20 mΩ | Mg₃Bi₂/Bi₂Te₃-based wearable module, 18 pairs | Cell Rep. Phys. Sci. 2 (2021) 100412 — https://www.cell.com/cell-reports-physical-science/pdfExtended/S2666-3864(21)00102-8 (text: "total resistance … 230 mΩ, composed of … legs (210 mΩ) and … contact layers and electrodes (20 mΩ)") |
| **10⁻¹¹ Ω·m² (= 10⁻⁷ Ω·cm²) electrical; 10⁻⁶ m²K/W thermal** per interface | Superlattice thin-film TE, measured by Chowdhury et al., as used in a module simulation | Sustainability 13 (2021) 12522, § citing ref [30] — https://www.wisdomlib.org/uploads/journals/mdpi-sust/2021-volume-13-issue-22--2071-1050-13-22-12522-.pdf |

### A5.2 Assessment of r_f = 1.15 **[derived — arithmetic]**

For a leg of resistivity ρ and length L with two contacts of resistivity ρ_c, the resistance multiplier is r_f = 1 + 2ρ_c/(ρL). With ρ = 1×10⁻⁵ Ω·m (typical Bi₂Te₃/PbTe leg):

| ρ_c | L = 1.5 mm | L = 2 mm | L = 5 mm |
|---|---|---|---|
| 1 µΩ·cm² (best, hot-pressed) | 1.013 | 1.010 | 1.004 |
| 10 µΩ·cm² (good commercial) | 1.133 | 1.100 | 1.040 |
| 20 µΩ·cm² | 1.267 | 1.200 | 1.080 |
| 100 µΩ·cm² (poor/degraded) | 2.33 | 2.00 | 1.40 |

- **r_f = 1.15 corresponds to ρ_c ≈ 15 µΩ·cm² for a 2 mm leg (≈ 11 µΩ·cm² for 1.5 mm)** — i.e. a *good-but-not-best* commercial contact, squarely inside the measured 10⁻⁷–10⁻⁵ Ω·cm² literature range and close to the one fully device-level measurement found (230/210 = **1.095**). **Verdict: r_f = 1.15 is defensible and slightly conservative**, provided the paper states the leg length and the implied ρ_c, and cites the device-level 1.095 measurement plus the 10⁻⁵–10⁻⁷ range. Without a stated leg length, r_f is meaningless — ρ_c is the transferable quantity.
- Segmented-leg contact resistances (Drabkin et al., Semiconductors 51 (2017) 996–998, DOI 10.1134/S1063782617080097) are reported in the abstract as giving ≤ 5% efficiency loss for a 4-segment ~1 cm leg in the worst case — see §B for the caveat on its printed range.

### A5.3 Assessment of k_f = 1.05 (thermal bypass / parasitic heat leak)

- **No verified source was found that measures a universal "~5% bypass" for TEG modules.** What the literature establishes (verified): the air gap between legs conducts and radiates heat hot→cold in parallel with the legs, and substrate spreading/conduction adds a further parallel path; the effect grows as fill factor falls and as hot-side temperature rises (radiation ∝ T⁴) — Yee et al., *"Cost performance trade-off in thermoelectric modules with low fractional area coverage"*, MRS Proc. (abstract, Cambridge Core: https://resolve-he.cambridge.org/core/journals/mrs-online-proceedings-library-archive/article/abs/cost-performance-tradeoff-in-thermoelectric-modules-with-low-fractional-area-coverage/06F23D253F9A75B91218CABA9E497E57): "the air gap between the legs contributes to parasitic heat loss from the hot to the cold substrate through heat conduction and radiative heat transfer; the optimum fill factor under atmospheric air pressure is on the order of a few percent."
- Thermal *contact* resistivity at module/heat-exchanger interfaces is separately measured at ~10⁻⁶ m²K/W for well-made interfaces (A5.1, last row) — this is a series resistance (reduces ΔT across the legs), conceptually different from a bypass multiplier, and the model should not conflate them.
- **Verdict: k_f = 1.05 is plausible only for a high-fill-factor, low-temperature (Bi₂Te₃) module in air.** For the PbTe stage at 500–850 K, radiative bypass across the gap will be materially larger than 5% unless the module is evacuated/backfilled or radiation-shielded; no measured number supporting 1.05 at those temperatures was found. Recommend: keep 1.05 for the Bi₂Te₃ stage with the fill-factor caveat cited; for PbTe either raise it with a sensitivity study (e.g. 1.05 / 1.15 / 1.30) or state explicitly that 1.05 assumes vacuum/inert encapsulation. Do not present 1.05 as "measured".

---

## A6. Stirling cold-end evidence — Araoz et al. 2014 (FULL TEXT VERIFIED)

**Source A6:** Araoz, Salomon, Alejo & Fransson, *"Non-ideal Stirling engine thermodynamic model suitable for the integration into overall energy systems"*, Appl. Therm. Eng. **73** (2014) 203–219, DOI 10.1016/j.applthermaleng.2014.07.050. Full text verified via the Internet Archive OCR copy: https://archive.org/stream/Prt3A978-1-4419-0851-32F2/1-s2.0-S1359431114006267-main_djvu.txt

**Validation accuracy (abstract + §4, Tables 1–2):**
- Abstract: "average absolute errors around **±4% for the brake power, and ±5% for the brake efficiency** at different frequencies. However, the model also showed large errors (**±15%**) for these calculations at higher frequencies and low pressures."
- Table 1 (mean pressure 2.76 MPa, heater 704 °C, H₂): ACM brake-power absolute errors vs NASA LeRC GPU-3 measurements = 6.15% (16.67 Hz), 0.84% (25 Hz), 0.84% (33.33 Hz), 0.68% (41.67 Hz), 4.83% (50 Hz), 8.40% (58.33 Hz); measured brake power rises 1.13 → 2.70 kW over that frequency range (ACM: 1.06 → 2.93 kW).
- Table 2 (brake efficiency): ACM errors = 13.69% (16.67 Hz), 0.89%, 7.32%, 4.49%, 2.73%, 5.38% (58.33 Hz); measured efficiency 23.06–25.82%.
- §4.1 text: at Th = 704 °C and intermediate pressure, max error ~±5% at middle frequencies, over-prediction ~±8% at higher frequencies.

**Cold-end / coolant treatment — what Araoz actually does (this is the important negative result):**
- The coolant enters as a **fixed boundary condition, not a swept variable**: Fig. 8 caption: "Engine Efficiency at Mean Pressure = 2.76 MPa; **T_water_in = 15 °C**"; Table 7 (temperature inputs): **T_water_in = 298 K** (adiabatic flame temperature 1410 K; fouling factors 0); Table 3 (the §5 simulation run): average heater temperature 976 K, **average cooler temperature 300 K**, 50 Hz, 5.5×10⁶ N/m², H₂. Table 4: expansion work 395 J/cycle, compression work 170 J/cycle, pressure-drop loss 16 J/cycle, net work 209 J/cycle. Table 5: cooler heat flow −170 J/cycle.
- **Araoz et al. report NO cooler/coolant-temperature sweep and NO dW/dT_cooler anywhere in the paper.** The full text was searched: every cooler mention is model formulation (cooler heat-transfer module, §§2.2.2.2), the fixed inputs above, or heat-flow bookkeeping. Anyone citing Araoz 2014 for a cold-end sensitivity value is misciting it. What Araoz *does* provide for our purpose: an independently validated GPU-3 model whose brake-power accuracy (±4% average) bounds how much trust a GPU-3 cold-end sensitivity from *any* similar second-order model deserves, and a worked point at T_k = 300 K / T_h = 976 K (net 209 J/cycle at 50 Hz ⇒ ~10.45 kW indicated-net before the Table 1-style pumping/mechanical deductions — note this run is at 5.5 MPa, not the 2.76 MPa validation condition, so do not mix the two).

## A7. Stirling cold-end evidence — Timoumi et al. 2008 (FULL TEXT VERIFIED)

**Source A7:** Timoumi, Tlili & Ben Nasrallah, *"Design and performance optimization of GPU-3 Stirling engines"*, Energy **33** (2008) 1100–1114, DOI 10.1016/j.energy.2008.02.005. Full text verified: https://www.zanotowane.pl/1192/7860/

- **Table 2 (p. 1107):** their dynamic model *with all losses* predicts indicated power **4273 W** (99.5 J/cycle… as printed: heat 262, power 4273 W, efficiency 38.49%) vs **experiment 3958 W, efficiency 35%** (Urieli & Berchowitz data) — i.e. +8.0% on power, +3.5 points on efficiency. §4 text: average power 4.27 kW, heater heat flow 10.8 kW, efficiency 39.5% (the 39.5 vs 38.49% figures appear in different places in the paper — flag if quoting).
- **Parametric studies actually performed (§§5.1–5.6):** regenerator matrix conductivity, regenerator heat capacity, regenerator porosity (optimum 65.5%), **regenerator temperature gradient (T_fr − T_rh)** — §5.3: "although engine losses increase when the temperature gradient of the regenerator rises, the performance of the engine also increases" (Fig. 10, figure only, no printed numbers) — regenerator volume, fluid mass (efficiency max ~40% at 0.8 g), expansion volume and displacer conductivity. Optimised design (abstract): efficiency 39% → 51%, power +~20%.
- **Like Araoz, Timoumi et al. do NOT report a cooler-temperature sweep or a dW/dT_cooler value.** The regenerator-gradient study is the nearest analogue (it widens/narrows the effective hot-to-cold span at the regenerator ends), but it is not a coolant-temperature sensitivity and must not be quoted as one.

---

# B. SECONDARY-SOURCE REPORTS (abstracts / other papers quoting the source — not full-text verified)

1. **Araoz et al. 2015** (gamma prototype, Appl. Therm. Eng. 83, 16–30, DOI 10.1016/j.applthermaleng.2015.03.006), abstract via Academia.edu manuscript copy: model vs experiment errors "±1%–8% for the temperature in the heater side, **less than ±1% error for the cooler temperatures**, and ±1–8% for the brake power". Useful: it validates cooler *temperature* prediction to <1%, but again reports no power-vs-cooler-temperature slope.
2. **Almajri, Mahmoud & Al-Dadah (2017)**, alpha-type Stirling CFD/thermodynamic parametric study (Univ. of Birmingham record: https://research.birmingham.ac.uk/en/publications/modelling-and-parametric-study-of-an-efficient-alpha-type-stirlin/): abstract states maximum power at hot/cold sides 600 °C / 20 °C, and "**further decreasing of the cold end temperature to −20 °C can produce 162 W**", with 170 W the highest power in a heater/cooler-volume variation. The abstract does **not** state the power at +20 °C cold end in the same configuration, so **no W/K slope can be computed from the abstract alone** — full text needed before use.
3. **HTD gamma prototype modelling (ResearchGate-indexed abstract):** "lowering the cooling temperature [to] −50 °C can enhance the shaft power by 49% for helium reaching 1000 W and 35% for nitrogen reaching 700 W." Baseline cooling temperature is not stated in the indexed excerpt, so this is a percentage without a verified ΔT — **do not convert to W/K**.
4. **Drabkin et al. 2017** (segmented-leg contacts, §A5.2): the Springer abstract as indexed states contact resistances "in the range of 0.8–3.5 Ω·cm²" — this is almost certainly a rendering/indexing artefact (it contradicts the same abstract's 2×10⁻⁶ Ω·cm² measurement sensitivity and the ≤5% efficiency-loss conclusion); the 0.8–3.5 figure is **not** used in §A. The ≤5%-loss conclusion is used, flagged here as abstract-only.
5. **Chen et al. 2016**, *"Accuracy enhancement of thermoelectric simulation by modeling the electrical contact"*, J. Therm. Sci. Eng. Appl. 8(4) 044502, DOI 10.1115/1.4033881 — abstract (Aalborg Univ. record) establishes only that electrical interface resistance is a significant, nonlinear/statistical error source in TEM simulation; no number verified.
6. **Formosa & Despesse 2010** (Energy Convers. Manag. 51, 1855–1863, via Archive full text): analytical GPU-3-validated model; "the effect of the cooler effectiveness is underlined" and its isothermal prediction is 13% higher in efficiency than adiabatic models at P_mean = 4.13 MPa, f = 41.72 Hz (He). Cooler *effectiveness*, not cooler *temperature* — no W/K value.

# C. NOT OBTAINABLE (paywalled / not found — stated explicitly)

1. **Witting et al. 2019, Adv. Electron. Mater. 5, 1800904** — full text paywalled at Wiley (https://advanced.onlinelibrary.wiley.com/doi/abs/10.1002/aelm.201800904); only the abstract was accessible. None of its (likely excellent) reference Bi₂Te₃ values could be verified, so none are reported. The "npj Comput. Mater." attribution in the brief is incorrect.
2. **Goldsmid's Bi₂Te₃ data / CRC Handbook of Thermoelectrics tables** — no accessible reproduction with a full α(T), ρ(T), k(T) table was found; the CRC-derived values that do circulate appear only as the single-temperature rows in §A3.2.
3. **Pei / Snyder primary PbTe datasets** (e.g. Pei et al., Nature 2011; Adv. Mater. 2012 band-engineering data) — primary papers paywalled; their numbers enter §A only as reproduced in the open compilations A4.1/A4.2, with the compilation as the citable source.
4. **Heliyon Table 2 refs [33–35]** (the origin of the Bi₂Te₃ polynomials, incl. the corrupted p-type k coefficient) — not accessible; the polynomial must not be "repaired" by guessing the exponent.
5. **A published, validated GPU-3 (or any Stirling) dW/dT_cooler in W/K** — **not found in any accessible source.** Araoz 2014 and Timoumi 2008, the two canonical validated GPU-3 models, both hold the cold end fixed. The Stirling–TEG paper's ∂W/∂T_k ≈ −20.2 W/K therefore currently has **no independent published counterpart**; the honest framing is: (i) cite Araoz's ±4%/±5% validation as the accuracy class of GPU-3 second-order models, (ii) present −20.2 W/K as the paper's own model result, and (iii) optionally add the qualitative, abstract-level support that lowering cold-end temperature raises power (B2/B3) without quoting a slope from them.
6. **Manufacturer high-temperature PbTe *module* datasheets** (as opposed to ingot material, A4.3) with V/I/P vs T_h/T_c tables — TECTEG cascade-module PDFs exist (e.g. CMO-32-62S) but the verified excerpt gives module data for an oxide/Bi₂Te₃ cascade, not a PbTe module; no PbTe module-level characterisation was verified.

---

## Recommended substitutions for the simulation (summary for the modeller)

- **Bi₂Te₃:** p-leg = Bi₀.₅Sb₁.₅Te₃, n-leg = Bi₂Te₂.₇Se₀.₃; S and σ from §A1 measured points (300–500 K), total k from §A1 "(kT)" rows / §A3.2 (state specimen spread). α_couple(300 K) ≈ 376 µV/K [derived from A1 refs 42+73].
- **PbTe:** p-leg = PbTe:Na-type, n-leg = PbTe:I-type; measured anchors at **300 K and 720–750 K** from §A4.1 (this *removes* the sub-500 K extrapolation problem — replace it with disclosed interpolation between measured endpoints); cross-check against TECTEG ranges in §A4.3.
- **r_f = 1.15:** keep, but re-express as ρ_c ≈ 11–15 µΩ·cm² at the model's leg length, citing §A5.1 (measured range 10⁻⁷–10⁻⁵ Ω·cm²; device-level multiplier 1.095).
- **k_f = 1.05:** keep only for the Bi₂Te₃ stage with a fill-factor caveat; add a sensitivity case for the PbTe stage (radiative bypass at 500–850 K is not covered by any verified 5% figure).
- **Cold end:** cite Araoz 2014 for validation accuracy only (±4% power / ±5% efficiency; ±15% at high frequency + low pressure; coolant fixed at 15 °C / T_k = 300 K). Do not cite Araoz or Timoumi for a cold-end slope — neither contains one.
