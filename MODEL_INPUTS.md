# Model inputs and traceability (upgraded 2026-12-04)

Every external number used by the upgraded model, with its source.
Derived quantities are labelled [derived]; declared assumptions are
labelled [assumption]. Full evidence notes: research_gpu3.md,
research_teg_coldend.md, research_literature.md in this repository.

## 1. Engine geometry and kinematics (GPU-3)

| Quantity | Value | Source |
|---|---|---|
| Bore | 69.9 mm | Martini CR-168088 Table 3-1 |
| Crank radius r | 13.8 mm | Martini Table 3-1; Urieli & Berchowitz Fig. 2.9/2.10 |
| Rod length L | 46.0 mm | same |
| Eccentricity e | 20.8 mm | same |
| Nominal phase | 120° | Martini; Urieli (model fundamental: 118.3°) |
| Dead volumes (model allocation) | Ve_cl 30.52, Vh 70.28, Vr 50.55, Vk 13.18, Vc_cl 28.68 cm³ (total 193.21) | Urieli case study; Babaelahi & Sayyaadi 2015 |
| Dead volume (measured allocation) | total 193.15 cm³, distributed differently | Martini Table 3-2 |
| Heater tubes | 40 × Ø 3.02 mm × 245.3 mm (void 70.3 cm³ [derived check]) | Babaelahi/Urieli set |
| Cooler tubes | 312 × Ø 1.08 mm × 46.1 mm (void 13.18 cm³ [derived check]) | same |
| Regenerator | 8 canisters Ø 22.6 × 22.6 mm, wire 40 µm, porosity 0.697 | Martini Table 3-1/3-2; Cheng & Yu 2010 |
| Regenerator areas [derived] | gross 32.09 cm²; free-flow 0.697 × gross = 22.37 cm²; void 50.6 cm³ | from the row above |
| Ergun velocity area | free-flow (PRIMARY) | Kays & London screen convention via Martini §5.3.3.1.1 (G = ṁ/(ε·A_frontal)); gross = packed-bed Ergun basis, reported as bound; 24.06 cm² = Prieto–García free-flow area under ε = 0.741, L = 24.6 mm (do not mix) |
| Displacer annular clearance volume | 3.34 cm³ → gap·L_d = 1.521e-5 m² [derived] | Martini Table 3-2 (shuttle loss, eq. 5-55 form) |
| Gas properties | He: R 2077, γ 1.66; H₂: R 4120, γ 1.41; μ, k power laws from 273 K tabulated values | standard tables [assumption: exponents 0.68–0.71] |

## 2. Experimental comparison data

| Dataset | Values used | Source |
|---|---|---|
| Headline point | 3,958 W, 35% at 977/288 K, 4.13 MPa, 41.72 Hz, He ("measured power output"; indicated per case-study context) | Urieli & Berchowitz pp. 35–39 |
| Urieli's own adiabatic result | 199 J/cycle, 62.5%, 8.30 kW, Q_h 13.26 kW, charge 1.136 g | same, p. 39 |
| H₂ indicated series | 1.57/2.05/2.57/3.13/3.47/3.65 kW at 1000–3500 rpm, 2.76 MPa, header 704 °C (cold-end-balance basis) | Martini Table 3-4 (source TM-79103) |
| H₂ brake series | 704 °C: 1.52/2.00/2.62/3.15/3.50/3.62 kW; 649 °C and 593 °C rows in validation.py | Martini Table 3-5 |
| He brake points | 2,514/1,853/1,408/1,208 W (gas-temperature rows NOT reliably extractable — no model runs published) | Martini Table 3-3 |
| Extrema (context) | max brake 4.26 kW He / 6.82 kW H₂ at 6.9 MPa; max indicated 8.6 kW H₂; coolant inlet uncontrolled in all series | Thieme TM-82646; TM-79103 |
| Compression-space gas T | 91 → 119 °C as p rose 2.8 → 6.9 MPa at fixed coolant inlet | TM-79103 p. 8 |

## 3. TEG property data

Construction code: teg.py (MATERIALS_LEGS). α per leg; ρ = 1/σ [derived]
where the source tabulates σ; total k per Section 3 notes.

### Bi₂Te₃ (p: Bi₀.₅Sb₁.₅Te₃ class; n: Bi₂Te₂.₇Se₀.₃ class), 300–550 K
- α(T), ρ(T) per leg: polynomials printed in Heliyon 8 (2022) e10025
  Table 2 (fits to that paper's refs [33–35]). Evaluated: p α
  215/254/241 µV/K, ρ 9.7/15.3/20.5 µΩ·m at 300/400/500 K; n α
  −160/−185/−188, ρ 10.3/11.9/15.5.
- Cross-check vs measured compilation (Freer et al., J. Phys. Energy 4
  (2022) 022002, Table 1): p rows 186 µV/K @300 K [42], 241 @320 [45],
  237 @350 [71]; n rows −190 @300 [73], −167 @300 [47]. Couple α(300 K):
  model 375 vs 376 µV/K [derived from [42]+[73]].
- Total k per leg: measured total-k rows of the same compilation —
  p: 1.03 W/m·K @323 K [72], 1.09 @500 K [69] (linear between, clamped);
  n: 1.14 @398 K [73] (constant; single anchor). The compilation's
  other k column entries are lattice-only and were NOT used as totals.
  Heliyon's k polynomials rejected (n-type 2.25–2.93 conflicts with the
  measured totals; p-type as printed evaluates to ~5×10⁵ — a misprint,
  reported not repaired).
- Specimen spread (state in paper): n-type ρ at 300 K is 10.4 [73] vs
  16.9 µΩ·m [47] for the same nominal composition.

### PbTe (p: PbTe:Na [95]; n: PbTe₀.₉₉₈₈I₀.₀₀₁₂ [105]), 300–850 K
- Measured anchors (Freer et al. [10] Table 1): p — 300 K: S 62 µV/K, σ 2840 S/cm,
  κ_L 2.05; 750 K: 270, 338, 0.80. n — 300 K: −83, 3436, 1.53; 723 K:
  −206, 571, 0.78.
- ρ [derived] = 1/(100σ) Ω·m. Total k = κ_L + LσT, L = 2.0e-8 V²/K²
  [assumption, degenerate-limit Lorenz number].
- Between anchors: piecewise-linear interpolation [construction];
  400–500 K has no printed measured point in any source found — the
  interpolation is disclosed, not presented as data. Above 723–750 K:
  linear extrapolation of S and ρ, κ_L clamped [construction].
- Cross-checks: Gainza et al., Materials 12 (2019) 3783 Table 2
  (pristine PbTe 300 K: k 1.6, S −215, ρ 100 µΩ·m — lightly doped, not
  used); TECTEG PbTe ingot datasheet (σ 900–1200×10² S/m at 300 K;
  α ranges at 500–700 K; k ranges) — brackets overlap the anchors.
- Alternative specimen for the property-data UQ: n-leg PbTe–1%CdTe–
  0.055%PbI₂ [104]: 300 K −88 µV/K, 2901 S/cm, κ_L 0.89; 720 K −225,
  322, 0.50.

### Module factors
- r_f = 1.15 [assumption with measured basis]: ⇔ ρ_c ≈ 9 µΩ·cm² at
  L = 1.2 mm, ≈15 at L = 2 mm [derived: r_f = 1 + 2ρ_c/(ρL), ρ = 1e-5].
  Measured ρ_c range 1e-7–1e-5 Ω·cm² (J. Appl. Phys. 137 (2025) 094503
  Table I); device-level multiplier 1.095 (Cell Rep. Phys. Sci. 2
  (2021) 100412: legs 210 mΩ + contacts 20 mΩ).
- k_f = 1.05 [assumption]: Bi₂Te₃ stage only (high fill factor, low T).
  No measured universal bypass figure exists; PbTe stage sensitivity
  1.05/1.15/1.30 reported (radiative bypass at 500–850 K).
- p/n symmetry: the BVP uses leg-averaged (ρ̄, k̄) with couple α —
  formulation assumption, stated in teg_seg.py. The mean-T model uses
  (ρ_p + ρ_n) and (k_p + k_n) exactly via props().

## 4. System and balance-of-plant inputs [all assumptions, stated]

| Quantity | Value |
|---|---|
| Source stream | 1100 K, C = 150 W/K |
| Heater conductance UA_H | 300 W/K (feasibility constraint) |
| Reference Th | 975 K (coupled solution; 981 K would need 360 W/K) |
| Cooling scenarios | water (300 K, UA_C 950), air mild (305, 475), air hot (315, 300) W/K |
| Interface allowances | DT_IF 4 K (both configs); dT_int 6 K nominal for B (design variable 2–12) |
| TEG conditioning | 0.95 |
| Bottoming | slices 20 K, approach 12 K, PbTe ≥ 560 K junction, stack 430 K, A cold junctions T_amb + 10 K |
| Water loop | ΔT 8 K, Δp 30 kPa, pump η 0.60, ρ 997, cp 4178 |
| Air path | Δp 250 Pa, fan η 0.50, rise 12 K (engine) / 8 K (A loop, pinch cap) |
| Exhaust draft | ṁ = 150/1100 kg/s, Δp 300 Pa (150/600 sensitivity), η 0.55 |
| Generator | η 0.92 (delivered/net bases only) |
| TIM | 1e-4 m²K/W per interface, 40×40 mm footprint (diagnostic) |
| ε_r | 0.95 nominal; UQ U[0.90, 0.98] |

## 5. Cold-end evidence status

No published coolant-temperature sweep or validated dW/dT_cooler exists
for the GPU-3 (Araoz et al. 2014: coolant a fixed boundary, validation
±4% brake power / ±5% efficiency average, ±15% at high frequency and
low pressure; Timoumi et al. 2008: no sweep; Thieme TM-79103/82646:
coolant uncontrolled). The model's −16.9 W/K secant (288–330 K,
Th 977 K) is a model result without independent counterpart.
