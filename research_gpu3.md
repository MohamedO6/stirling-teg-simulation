# GPU-3 Traceable Published Data — Research Report

Compiled 2026-12-04. Every number below carries its document, location (page / table / figure), and URL.
Nothing here is estimated by the compiler. Where a value is my own arithmetic from verified inputs, it is
labelled **[DERIVED]**. Where a scan/OCR was poor, that is stated next to the value.

**Status key:** (a) VERIFIED = read directly from an accessible primary document in this session ·
(b) SECONDARY = reported by a later paper/dataset, not the primary test report ·
(c) NOT OBTAINABLE = searched for, not found in accessible form.

**Sources used**

| ID | Document | URL |
|---|---|---|
| U | Urieli & Berchowitz, *Stirling Cycle Engine Analysis* (1984), GPU-3 case-study excerpt, book pp. 31–39 (PDF, 11 scanned pages) | https://people.ohio.edu/urieli/stirling/engines/Rhombic-GPU-3.pdf |
| M | Martini, *Stirling Engine Design Manual*, 2nd ed., NASA CR-168088, Jan 1983, Ch. 3 (full-text OCR via archive.org; original pages are poor-quality scans) | https://ntrs.nasa.gov/citations/19830022057 · text: https://archive.org/stream/NASA_NTRS_Archive_19830022057/NASA_NTRS_Archive_19830022057_djvu.txt |
| T-low | Thieme, *Low-Power Baseline Test Results for the GPU-3 Stirling Engine*, NASA TM-79103, Apr 1979 | https://ntrs.nasa.gov/api/citations/19790018852/downloads/19790018852.pdf |
| T-high | Thieme, *High-Power Baseline and Motoring Test Results for the GPU-3 Stirling Engine*, NASA TM-82646, Jun 1981 | https://ntrs.nasa.gov/citations/19810023544 · PDF: https://ntrs.nasa.gov/api/citations/19810023544/downloads/19810023544.pdf |
| E | *NASA Lewis Stirling Engine Computer Code Evaluation*, NASA CR-182248, Jan 1989 | https://permanent.fdlp.gov/gpo30986/19890015370-1989015370.pdf |

---

## 1. Rhombic-drive kinematics (Q1)

### 1(a) VERIFIED — Urieli & Berchowitz [U]

**Volume-variation equations — Fig. 2.9, book p. 33** (θ = crank angle, θ = 0 at displacer TDC;
subscript *p* = piston (compression), *d* = displacer (expansion)):

- V_c(θ) = V_clc + A_p · [ y_p(θ) + y_p(θ+π) ] / 2
- V_e(θ) = V_cle + A_d · [ y_d(θ) + y_d(θ+π) ] / 2
- y_p(θ) = √(L² − (e − r sinθ)²) − r cosθ
- y_d(θ) = √(L² − (e − r cosθ)²) − r sinθ

**Drive parameters and closed-form swept volumes — Fig. 2.10, book p. 34:**

- Crank radius **r = 1.38 cm**; connecting-rod length **L = 4.60 cm**; eccentricity **e = 2.08 cm**
- b₁ = √(L²−(e−r)²), b₂ = √((L−r)²−e²), b₃ = √(L²−(e+r)²), b₄ = √((L+r)²−e²)
- V_swc = 2·A_p·(b₁−b₃);  V_swe = A_d·(b₄−b₂)
- Text, p. 34: *"the phase angle α is 120 degrees for the GPU-3 engine"* (the figure caption prints the
  general expression α = 180 − ½[tan⁻¹(b₄/e) + tan⁻¹(b₂/e)]).

**Table 2.5 "GPU-3 Stirling engine specification", book p. 35 (continued p. 36):**

| Item | Value (as printed) |
|---|---|
| Working fluid / charge pressure | Helium / 4.13 MPa |
| Mean cycle pressure | 4.13 MPa (note: *calculated from charge pressure*) |
| Frequency | 41.7 Hz |
| Heater tube: number / OD / ID / mean length | 40 / 4.8 mm / 3.0 mm / 245.3 mm |
| Cooler tube: number / OD / ID / mean length | 312 / 1.6 mm / 1.1 mm / 46.1 mm |
| Regenerator: number of matrices | 8 |
| Regenerator: matrix diameter / length | 22.6 mm / 22.6 mm |
| Regenerator: material / wire diameter | Stainless steel / 0.04 mm |
| Cylinder (piston) diameter | 69.9 mm |
| Displacer diameter | 69.6 mm |
| **Displacer stroke** | **31.2 mm** |
| Piston-rod diameter | 22.2 mm |
| Displacer-rod diameter | 9.6 mm |

**Table 2.5 (cont.), p. 36 — regenerator matrix details:** wire diameter 0.0406 mm; screen mesh
200 wires/inch; number of screens **305**; angle of rotation between adjacent screens 6.9°;
filler (solid) factor **30.3 %**.

**Table 2.6 "GPU-3 volume calculations", book p. 36 (cm³):**
V_clc = 28.68 · V_cle = 30.52 · V_swc = 114.13 · V_swe = 120.82 · V_h = 70.28 · V_k = 13.18 · V_r = 50.55.

**[DERIVED — arithmetic check by compiler, not a source]** Using r, L, e above: b₄−b₂ = 3.149 cm and
A(bore 69.9 mm) = 38.37 cm² gives V_swe = 120.8 cm³ ✓; with A_p = bore area − displacer-rod area
= 37.66 cm², 2·A_p·(b₁−b₃) = 114.1 cm³ ✓. The Fig. 2.10 geometry therefore reproduces Table 2.6.

### 1(a) VERIFIED — Thieme TM-79103 [T-low], Table I (Appendix A, pp. 15–16)

Identical drive values, independently published: connecting-rod length **4.60 cm (1.81 in)**,
crank radius **1.38 cm (0.543 in)**, eccentricity **2.08 cm (0.82 in)**. Plus:
cylinder bore with liner **6.99 cm (2.75 in)**; bore above liner **7.01 cm**;
**stroke 3.15 cm (1.24 in)**; displacement (max change in total working-space volume) **119.6 cm³**;
piston-rod dia **2.22 cm**; displacer-rod dia **0.953 cm**; displacer dia **6.96 cm**;
displacer wall thickness 0.159 cm; expansion-space clearance 0.163 cm; compression-space clearance 0.030 cm.

> Note the two stroke conventions now documented: **piston stroke 3.15 cm** [T-low Table I] vs
> **displacer stroke 3.12 cm** [U Table 2.5]. They are different quantities; do not merge them.

### 1(a) VERIFIED — Martini [M], §3.1.1 (p. 12) and Fig. 3-4 (p. 16)

Martini reproduces the same Table 3-1 dimensions (source "79 a" = TM-79103) and **Fig. 3-4,
"Schematic Showing Geometric Relations Between Piston Positions and Crankshaft Angle"** — the same
rhombic geometry as Urieli Fig. 2.9/2.10. Martini's OCR of Table 3-1 is partly illegible; the legible
drive entries agree (rod 4.60 cm / "3.830 in" is an OCR artefact of the table layout — use [T-low]/[U]).

### 1(b) SECONDARY

- Prieto & García, *Characteristics and performance data of Stirling engines* (Univ. of Oviedo dataset):
  expansion and compression crank radius **13.8 mm** each, connecting-rod length **46.0 mm** each,
  eccentricity **20.8 mm**, expansion stroke **31.49 mm**, compression stroke **31.48 mm**, phase angle
  **120°**, displaced volumes V_E = 120.8 cm³, V_C = 118.58 cm³, net swept volume 119.70 cm³.
  URL: https://prod-dcd-datasets-public-files-eu-west-1.s3.eu-west-1.amazonaws.com/2a8d7ffb-26b7-41b7-a051-5967d5937a78
- Araoz et al. "Simple-II" model, Table 3 (via academia.edu copy): piston stroke 31.2 mm, mean pressure
  4.13 MPa, frequency 41.7 Hz, porosity 0.697 — **but it prints phase angle 90°, which contradicts the
  primary sources (120°). Do not use that table for the phase angle.**

### 1(c) NOT OBTAINABLE

- **Tabulated volume vs crank angle**: no such table exists in [U], [M] or [T-low]; only the equations
  of Fig. 2.9/2.10 [U] / Fig. 3-4 [M]. Volumes must be computed from those equations.
- **Gear geometry** (rhombic-drive gear teeth, module, centre distance): not given in any source checked.

---

## 2. Regenerator geometry and the 24.06 cm² question (Q2)

### 2(a) VERIFIED

| Quantity | Value | Source |
|---|---|---|
| Canisters per cylinder | **8** | [U] Table 2.5, p. 35; [T-low] Table I |
| Inside length (each) | **2.26 cm (0.89 in)** | [T-low] Table I; [U]: 22.6 mm |
| Inside diameter (each) | **2.26 cm (0.89 in)** | [T-low] Table I; [U]: 22.6 mm |
| Matrix material | 304 stainless-steel wire cloth | [T-low] Table I |
| Mesh | **200 × 200** per inch | [T-low] Table I; [U]: 200 wires/in |
| Wire diameter | **0.00406 cm (0.0016 in) = 40.6 µm** | [T-low] Table I; [U] cont.: 0.0406 mm |
| Number of layers/screens | **308** [T-low] / **305** [U] — sources differ by 3 | Table I vs Table 2.5 cont. |
| Filler (solid) factor | **30.3 %** → void fraction **0.697** | [T-low] Table I; [U] Table 2.5 cont. |
| Matrix void (dead) volume, total | **50.60 cm³** [T-low Table II] · **50.55 cm³** [U Table 2.6, V_r] · **53.4 cm³** "within matrix and retaining disks" [M Table 3-2] | see below |
| Total regenerator dead volume | **65.51 cm³** [T-low Table II] · **65.5 cm³** [M Table 3-2] | both |

Dead-volume breakdowns differ between the two NASA tabulations while the totals agree:
[T-low] Table II: between regenerators and heater tubes 8.75 + within matrix 50.60 + between
regenerators and cooler tubes 6.16 = 65.51 cm³. [M] Table 3-2: entrance 7.36 + within matrix and
retaining disks 53.4 + between regenerators and coolers 2.59 + snap-ring grooves 2.18 = 65.5 cm³.

### 2 — Reconciliation of the model's areas **[DERIVED from verified inputs]**

- Gross cross-section of ONE canister: π·(2.26/2)² = **4.01 cm²**; × 8 canisters = **32.09 cm² gross housing area**.
- Gross matrix volume: 32.09 cm² × 2.26 cm = 72.5 cm³. Void fraction from the measured void volume:
  50.55 / 72.5 = **0.697** — i.e. the model's porosity 0.697 is exactly the filler-factor basis
  (1 − 0.303) and is consistent with [U] V_r = 50.55 cm³. (Using [M]'s 53.4 cm³, which includes
  retaining disks, would give 0.736 — a different bookkeeping, not a different matrix.)
- Free-flow area at ε = 0.697: 0.697 × 32.09 = **22.37 cm²**.
- **24.06 cm² is NOT the gross area.** It is traceable only as a *free-flow* area: Prieto & García's
  dataset (secondary, §1(b)) lists "Regenerator free-flow area A_xr = **24.06 cm²**" together with a
  porosity of **0.741** and a regenerator length of 24.6 mm — a self-consistent but *different*
  convention set (24.06 / 32.09 = 0.750). 

**Consequence for the model:** `losses.py` currently sets `A_free = 24.06e-4 m²` commented
"published free-flow area". That value is published (Prieto & García) but it belongs to the
ε = 0.741 / L = 24.6 mm convention, while the model simultaneously uses ε = 0.697 and L = 22.6 mm
from [U]/[T-low]. On the [U]/[T-low] convention the consistent free-flow area is **22.37 cm²**
and the gross (superficial-velocity) reference area is **32.09 cm²**. Pick one convention set and
cite it; mixing 24.06 with 0.697 is not traceable to any single source.

---

## 3. Multi-condition experimental data (Q3)

Quantities are labelled **exactly as each source labels them**. "Engine output" in [T-low] is
alternator output ÷ alternator efficiency; [T-high] output is dynamometer (brake) power.

### 3(a) VERIFIED — the benchmark point itself [U], pp. 37–39

Operating point (p. 38): helium, mean pressure **4.13 MPa**, frequency **41.72 Hz**, heater (hot-space)
temperature **977 K**, cooler (cold-space) temperature **288 K**. Result (p. 38):
**"measured power output was 3958 W, at a thermal efficiency of 35 %"**.

> ⚠ Labelling caution: in the [U] excerpt (pp. 35–39) the 3,958 W is called only *"measured power
> output"* — the excerpt does **not** label it indicated or brake. (Urieli's own adiabatic *model*
> result for the same point, p. 39, is separate: W = 199 J/cycle, Q_h = 318 J/cycle, η = 62.5 %,
> Ẇ = 8,300 W, Q̇_h = 13,260 W, charge mass 1.136 g — a calculation, not a measurement.)

### 3(a) VERIFIED — Martini [M], Tables 3-3 to 3-7 (all data source "79 a" = TM-79103)

**Table 3-3 (p. 17) — 8 measured points.** Transcribed from the archive.org OCR of a poor-quality
scan; re-check digits against the printed table before quoting in a manuscript.
Columns in order H₂ ×4, then He ×4:

| Row (as labelled) | H₂ pts 1–4 | He pts 5–8 |
|---|---|---|
| Engine speed, Hz | 24.9 · 33.12 · 41.75 · 50.13 | 50.0 · 25.50 · 49.97 · 24.95 |
| Cooling-water flow, g/s | 136 · 134 · 143 · 135 | 134 · 132 · 126 · (illegible) |
| Cooling-water inlet, K | 281.1 · 281.1 · 281.1 · 281.1 | 281.6 · 281.1 · 280.0 · 280.0 |
| Mean gas pressure, MPa | 2.179 · 2.179 · 2.165 · 2.213 | 4.274 · 4.260 · 2.820 · 2.568 |
| **Brake power, W** | 1036 · 1291 · 1560 · 1715 | 2514 · 1853 · 1408 · 1208 |
| Heater-tube temp., K | 991.7 · 997.8 · 1008.9 · 1020 | 1058.3 · 1023.9 · 1026.7 · 1007.8 |
| Brake efficiency, % | 23.9 · 24.7 · 24.1 · 24.3 | 13.8 · 25.9 · 18.3 · 25.7 |

(The table also lists cooling-water ΔT, expansion-space wall, and several gas temperatures per point;
the He ΔT row OCR is unreliable and is omitted here rather than guessed.)

**Table 3-4 (p. 18) — INDICATED power, H₂**, header gas 704 °C (1300 °F), cooling-water inlet
15 °C (59 °F); footnote: *"Based upon energy balance at cold end."* Values kW (hp in source):
at 2.76 MPa (400 psia): 1000 rpm 1.57 (2.1) · 1500 rpm 2.05 (2.75) · 2000 rpm 2.57 (3.45) ·
2500 rpm 3.13 (4.2) · 3000 rpm 3.47 (4.65) · 3500 rpm 3.65 (4.90). The 1.38 MPa rows and the
4.14 MPa / 3500 rpm row are blank in the accessible OCR.

**Table 3-5 (p. 19) — BRAKE power, H₂**, mean pressure 2.76 MPa, cooling-water inlet 15 °C.
Brake power, kW, at speeds 1000/1500/2000/2500/3000/3500 rpm:
header gas 704 °C: 1.52 · 2.00 · 2.62 · 3.15 · 3.50 · 3.62 —
header gas 649 °C: 1.20 · 1.80 · 2.48 · 3.00 · 3.25 · 3.27 —
header gas 593 °C: 1.15 · 1.82 · 2.30 · 2.77 · 2.85 · 2.80.
(This is a genuine heater-temperature variation series at fixed pressure and coolant inlet.)

**Table 3-7 (p. 21) — BRAKE power, He**, cooling-water inlet 13 °C (56 °F); the nominal heater-gas
temperature in the table header was not legible in the OCR (values are far below the 650–705 °C
series, so it is a low-temperature series — do not cite a header temperature for it).
kW (hp): at 2.76 MPa: 1000 rpm 0.69 (0.93) · 1500 rpm 0.93 (1.25) · 2000 rpm 1.01 (1.35) ·
2500 rpm 0.94 (1.26) · 3000 rpm 0.70 (0.94) · 3500 rpm 0.27 (0.36);
at 5.52 MPa: 2000 rpm 2.59 (3.47) · 2500 rpm 2.96 (3.97) · 3000 rpm 2.73 (3.66) · 3500 rpm 1.80 (2.42).

**Table 3-6 (Part III) could not be located in the accessible OCR text of [M]** — see §5.

### 3(a) VERIFIED — Thieme TM-79103 [T-low] (low-power baseline, alternator load)

Test matrix (Test Procedure, p. 7): heater-tube gas **595 / 650 / 705 °C** (1100/1200/1300 °F),
mean compression-space pressure **1.4–6.9 MPa** (200–1000 psi), speed **1000–3500 rpm**, He and H₂.
Results are published as **curves** (Figs. 4–9), not tables; the 67 detailed points are on microfiche
(Appendix F) — see §5. Text-stated values:

- Max engine output, **He: 3.92 kW (5.25 hp) at 6.9 MPa, 650 °C** heater gas; min bsfc 602 g/kW·h
  = **13.9 % brake thermal efficiency** (Results §, p. 8; Summary item 6).
- Max engine output, **H₂: 4.48 kW (6.0 hp) at 4.1 MPa, 3500 rpm, 705 °C**; min bsfc 492 g/kW·h
  = **16.9 %** at 2.8 MPa, 2500 rpm (p. 9; Summary item 5).
- Energy-balance examples (Fig. 10, text p. 10), He, 650 °C, 3000 rpm: engine output **1.05 kW
  (1.4 hp) at 2.8 MPa** and **3.9 kW (5.2 hp) at 6.9 MPa**; >98 % of heat input accounted for.
- Sample data point **HE3-63B** (Appendix F, pp. 26–31): He, 1300 °F (705 °C) heater-tube gas,
  **600 psi (4.13 MPa) mean compression-space pressure**, **2500 rpm**, 2nd scan, 16 Jun 1978.
  Printed steady-state data include cooling-water inlet **TCWIN = 54 °F (12 °C)**, speed 2503 rpm,
  mean compression pressure 600 psi. (The calculated-output row of the scanned printout could not
  be aligned reliably — its power/efficiency values are **not** reported here.)
- Figure captions state the water inlet temperature for the plotted series: **13 °C (56 °F)**
  (Figs. 4 and 5).

### 3(a) VERIFIED — Thieme TM-82646 [T-high] (high-power baseline, dynamometer)

All tests at **heater-tube gas 677 °C (1250 °F)**; mean compression-space pressure **2.8–6.9 MPa**;
speed **1500–3500 rpm**; cooling-water inlet **not controlled, 19–21 °C, average 20 °C (68 °F)**
(Abstract; Test Procedure; Figs. 5–6 captions). Results are **curves** (Figs. 5, 6, 15, 16);
the report states explicitly (Conclusions / Appendix A): *"The detailed data taken during these
tests have not been included as part of this report"* (available from the author; one sample
printout is reproduced as a poor-quality scan and was not reliably extractable).

Text-stated values (Abstract, Results, Summary):

| Quantity (as labelled in source) | Value | Conditions |
|---|---|---|
| Max **brake** power, He | **4.26 kW (5.71 hp)** | 6.9 MPa, 2500 rpm |
| Max **brake** power, H₂ | **6.82 kW (9.14 hp)** | 6.9 MPa, 3500 rpm |
| Highest **brake thermal efficiency**, He | **21.3 %** (bsfc 390 g/kW·h) | 6.9 MPa, 1500 rpm |
| Highest **brake thermal efficiency**, H₂ | **26.4 %** (bsfc 315 g/kW·h) | 6.9 MPa, 1500 rpm |
| Max **indicated** power, H₂ | **8.6 kW (11.5 hp)** | 6.9 MPa, 3500 rpm |
| Indicated power, He at 6.9 MPa | **not reported — "appeared to be in error"** | — |
| Fuel power input at the max-efficiency points (Fig. 14 text) | H₂ **15.8 kW**, He **15.4 kW** | 6.9 MPa, 1500 rpm |
| Brake thermal efficiency at 3500 rpm, 6.9 MPa | He **8.6 %**, H₂ **13.8 %** | Fig. 14 discussion |

Indicated power in [T-high] was obtained three ways (p-v diagrams; brake + energy-balance mechanical
losses; brake + motoring losses), Figs. 15–16 — graphical only.

### 3(b) SECONDARY multi-condition values

- Prieto & García dataset (§1(b)): GPU-3 at p_m = 27.6 bar, heater wall 977 K, cooler wall 288 K (H₂)
  / 286 K (He): max **indicated** power 3850 W (H₂, at 4500 rpm) / 2480 W (He, at 2900 rpm);
  max **brake** power 2700 W (H₂, 3600 rpm) / 1600 W (He, 2350 rpm). Note these maxima are at
  speeds outside the NASA test ranges above; treat as dataset-compiled, not primary.

---

## 4. Coolant / cooler temperature variation (Q4)

### 4(a) VERIFIED — the direct answer: **no controlled coolant-temperature sweep exists in these sources**

- [T-low] Test Procedure, p. 7: *"The cooling-water inlet temperature was **not controlled** and
  varied about 5.5 °C (10 °F) over the series of tests. However, this temperature did remain
  constant for any given test run."*
- [T-high] Test Procedure: heater-tube gas and cooling-water inlet *"were not varied for these
  tests"*; inlet *"was not controlled and varied from 19 to 21 °C"*; average 20 °C.
- [E] CR-182248, GPU-3 comparison section: *"The coolant inlet temperature was **held constant
  at 20 °C for all GPU-3 data points** used in this study"* — the varied conditions there were
  speed, mean pressure, heater-tube gas temperature and working fluid only.

Coolant inlet temperatures that do appear are **single fixed values per test series**, differing
between series (and confounded with different heater temperatures/pressures, so no ∂W/∂T_coolant
can be extracted from them): **13 °C** [T-low Figs. 4–5; M Table 3-7] · **15 °C** [M Tables 3-4, 3-5] ·
**12 °C** [T-low sample point HE3-63B] · **≈8 °C (281 K)** [M Table 3-3] · **20 °C avg** [T-high; E].

### 4(a) VERIFIED — indirect cold-end evidence (internal gas temperature, not coolant)

- [T-low], p. 8: at fixed heater-tube gas temperature **and fixed cooling-water inlet temperature**,
  the **compression-space gas temperature rose from 91 °C (195 °F) at 2.8 MPa / 3000 rpm to
  119 °C (247 °F) at 6.9 MPa / 3000 rpm** — i.e. the effective cold-end gas temperature in this
  engine moves substantially with pressure even when the coolant boundary does not. This is the
  closest published evidence bearing on cold-end sensitivity; it is **not** a coolant-variation
  experiment and cannot be converted into a W-per-K coolant sensitivity.
- [U]'s T_k = 288 K is a prescribed boundary condition of the case study, not a varied measurement.

### 4(c) NOT OBTAINABLE

- Any GPU-3 operating points at **deliberately varied coolant/cooler inlet temperature with all
  other conditions held fixed**: not present in [U], [M], [T-low], [T-high] or [E], and no other
  traceable source was found. **Published cold-end (coolant) sensitivity data for the GPU-3 do not
  appear to exist in the accessible literature.** Any ∂W/∂T_k evidence must therefore come from
  the model itself or from the internal-temperature observation above, clearly labelled as such.

---

## 5. Explicitly not obtainable / not verified in this session

1. **TM-79103 microfiche data** (67 points, Appendix F): referenced by the report, not accessible;
   only the one printed sample point (HE3-63B, §3) is available, and its calculated-output row was
   not reliably readable from the scan.
2. **TM-82646 detailed data**: by the report's own statement not included; only the text-stated
   extrema in §3 and the graphical Figs. 5/6/15/16 exist in the report.
3. **Martini Table 3-6 (Part III)**: not present in the accessible archive.org OCR text (Tables
   3-4, 3-5, 3-7 were); its values are therefore not reported.
4. **Martini Table 3-3 fine rows** (cooling-water ΔT and some gas-temperature rows): OCR of a
   poor-quality scan was unreliable; omitted rather than guessed.
5. **TM-82646 Appendix A sample printout**: reproduced as a poor-quality scan; no numbers extracted.
6. **Gear geometry** and **tabulated V(θ)**: see §1(c).
7. **A DOI** for the NASA reports: none exists; NTRS citation IDs are 19830022057 (CR-168088),
   19810023544 (TM-82646), 19790018852 (TM-79103 download record).

---

## 6. Bottom line for the manuscript

- **Kinematics**: fully traceable now — r = 1.38 cm, L = 4.60 cm, e = 2.08 cm, α = 120°, equations
  [U] Fig. 2.9/2.10, cross-checked against Table 2.6 swept volumes (114.13 / 120.82 cm³).
- **Regenerator**: 8 canisters, 22.6 mm ID × 22.6 mm long, 200×200 mesh, 40.6 µm wire, filler
  factor 30.3 % → ε = 0.697 ✓. Gross area **32.09 cm²**; consistent free-flow area **22.37 cm²**.
  The 24.06 cm² in the code is Prieto & García's free-flow area under a different convention
  (ε = 0.741, L = 24.6 mm) — it must not be paired with ε = 0.697.
- **Multi-condition data**: usable tabulated series exist in Martini Tables 3-4 (indicated, H₂),
  3-5 (brake, H₂, three heater temperatures) and 3-7 (brake, He), plus text-stated extrema in both
  Thieme reports — enough for a small multi-point comparison, provided Martini's OCR digits are
  re-checked against the printed tables first.
- **Coolant variation**: none published. Do not cite any source as coolant-sensitivity evidence;
  the only cold-end datum is [T-low]'s compression-space gas temperature rise (91 → 119 °C with
  pressure at fixed coolant inlet).
- **3,958 W label**: [U] calls it "measured power output" only. Any manuscript statement calling it
  specifically *brake* or *indicated* needs a source beyond the [U] pp. 35–39 excerpt.
