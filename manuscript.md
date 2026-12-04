# When does a thermoelectric cascade pay? A feasibility-coupled, uncertainty-quantified simulation study of Stirling–thermoelectric waste-heat recovery

Mohamed Tamer Mohamed ^a,\*^, Mohamed Awad Nabieh ^b^

^a^ Communications and Information Engineering Program, Zewail City of Science and Technology, Giza, Egypt
^b^ Department of Electronics and Communications Engineering, Egypt-Japan University of Science and Technology (E-JUST), New Borg El Arab City, Alexandria, Egypt
\* Corresponding author: s-mohamed.tamer@zewailcity.edu.eg

---

## Abstract

Cascading a thermoelectric generator (TEG) with a Stirling engine is an intuitively attractive waste-heat recovery scheme, but *where* the TEG is placed determines whether it pays. We assess placement with a coupled simulation built for this question: a Schmidt + five-cell adiabatic Stirling model with an unfitted decoupled loss ladder (signed Ergun regenerator friction, frequency-consistent conduction), a temperature-dependent TEG device model verified against a boundary-value solver with full Thomson physics, and a system layer in which the heater temperature is *solved* against a finite exhaust stream and every configuration carries its own feasibility constraints and an identical cooling path. Against the GPU-3 benchmark the loss model predicts 5.16 kW indicated at 32.1 % efficiency versus 3,958 W brake at 35.0 % measured; after the published drive-efficiency range (0.69–0.84) the model's brake-equivalent band (3.56–4.34 kW) brackets the measurement. On an 1100 K exhaust stream (heat-capacity rate 150 W/K, heater UA 300 W/K), exhaust bottoming (configuration A) adds 5.69 kW delivered at the reference point (engine alone 4.56 kW; total 10.26 kW, +125 % on the indicated basis; delivered electrical 3.47 → 9.16 kW before cooling auxiliaries). The in-system cold-end placement (configuration B) is a net liability at the reference point at every array size (−886 to −327 W) and across the cooling regime map; under an expanded paired uncertainty analysis it remains negative at the median (−415 to −460 W) with a 12–17 % probability of a positive gain, so the rejection is stated probabilistically, not absolutely. Optimisation at full-fidelity verification raises the best totals to 12.18 kW (A) and 11.87 kW (A+B) — equipping the optimised A design with the cold-end array still subtracts 0.31 kW — over a verified six-design Pareto front spanning 11.27–11.87 kW at extracted-heat efficiencies of 12.1–13.0 %. The transferable result is a screening criterion for rejection-path placement, re-derived on the corrected model: a TEG pays there only if η_TEG·K_array exceeds the engine's cold-end sensitivity |∂W/∂T_k| = 20.2 W/K; a Bi₂Te₃ array reaches ≈4 W/K, short by a factor of ≈5, and the criterion agrees with the coupled model's classifications at every point evaluated. A cascade TEG belongs on heat streams whose temperature nobody else is paying for.

**Keywords:** Stirling engine; thermoelectric generator; waste-heat recovery; GPU-3; feasibility coupling; uncertainty quantification

---

## 1. Introduction

Stirling engines convert external heat to work at high theoretical efficiency and are a recurring candidate for waste-heat recovery, while thermoelectric generators (TEGs) offer solid-state conversion of low-grade heat with no moving parts. Combining the two — harvesting heat the engine rejects, or heat downstream of it — is an old idea that our own school prototype work [1] explored experimentally at small scale. The published record on such hybrids is mixed: exhaust-side thermoelectric recovery on engines has shown genuine if modest gains [2,3], cold-side integration studies report benefits that depend sensitively on the thermal boundary conditions assumed [4,5],  What the literature lacks is a placement assessment in which (i) the heat source is finite, so the engine's hot-end temperature is solved rather than imposed; (ii) every configuration is checked against its *own* feasibility constraints; (iii) competing configurations share an identical cooling path, so the comparison is fair; and (iv) the engine's cold-end temperature sensitivity — the quantity that decides the cold-end placement — is computed, uncertainty-quantified and confronted with a screening criterion rather than assumed away.

This paper provides that assessment as a simulation study. Its contributions are: (1) a corrected, openly deposited model chain — adiabatic Stirling core, decoupled loss ladder with a sign-consistent Ergun regenerator model, temperature-dependent TEG device model verified against a Thomson-effect boundary-value solver, and a feasibility-coupled system layer — validated at the GPU-3 benchmark point with the indicated/brake accounting made explicit; (2) a per-configuration comparison of exhaust bottoming (A), cold-end insertion (B) and their combination (A+B) under identical source and cooling constraints, with hybridisation benefits isolated; (3) a paired uncertainty analysis over an expanded parameter set (regenerator effectiveness, pressure-drop correlation factor, TEG contact and bypass factors, cooling UA) that states the cold-end conclusion probabilistically; and (4) a screening criterion for rejection-path TEG placement, re-derived from the corrected model, that agrees with the coupled model at every point evaluated. Section 2 describes the models and the corrections applied to them in this revision; Section 3 validates the engine and device models; Section 4 reports the system results; Section 5 discusses the criterion, the property-data uncertainty and the practical balance; Section 6 lists limitations; Section 7 concludes.

## 2. Models and methods

### 2.1 Stirling engine

The engine model follows Urieli's formulation [6]: a Schmidt (isothermal) analysis provides the reference cycle, and a five-cell adiabatic model (compression space, cooler, regenerator, heater, expansion space) integrates the cell energy and mass balances over the cycle with ideal-gas helium, the GPU-3 geometry of Table 1 [7,8], and convergence to a periodic state. On top of the adiabatic core, a decoupled loss ladder subtracts, in order, flow-friction dissipation in the heater, regenerator and cooler, and adds regenerator-ineffectiveness and conduction heat loads to the heater duty. Three corrections to the ladder were made in this revision, each verified by an automated test (Section 2.5):

1. **Regenerator friction.** The pressure gradient uses the *signed* Ergun form [9] Δp/L = 150μ(1−ε)²/(ε³d_w²)·u + 1.75(1−ε)/(ε³d_w)·ρu|u|, with superficial velocity u on the published flow area. An earlier implementation used |u| in the viscous term, which kept that term positive under flow reversal and understated |Δp| — hence dissipation — over half the cycle; the corrected benchmark power is 20 % lower (Section 3). Dissipation is the cycle integral of |Δp|·|ṁ|/ρ and is non-negative by construction.
2. **Conduction.** The housing conduction load is a *rate*, Q̇_cond = C_cond·(T_h − T_k) with C_cond = 0.4178 W/K, calibrated so the rate equals 6.9 J/cycle at the GPU-3 benchmark frequency (41.72 Hz) and ΔT = 689 K [9]; the per-cycle energy is the rate divided by the operating frequency. The earlier form held the per-cycle loss constant, which mis-states the loss at every frequency except the calibration point — material here because frequency is a design variable (25–55 Hz).
3. **Bookkeeping.** Heater, cooler and regenerator dissipation are evaluated from the adiabatic solution's mass-flow waveforms; the engine energy identity Q_h = W + Q_k holds exactly in the implementation and is asserted in the test suite.

The regenerator effectiveness ε_r = 0.95 is an assumption, not a fit; its sensitivity is reported (Section 3). No parameter of the engine model is fitted to the benchmark.

**Table 1.** GPU-3 parameters used (geometry after [7,8]; operating point: helium, p_mean = 4.13 MPa, f = 41.72 Hz, T_h = 977 K, T_k = 288 K).

| Quantity | Value |
|---|---|
| Swept volumes (compression / expansion) | 113.1 / 120.8 cm³ |
| Dead volumes (comp. / exp. / cooler / heater / regenerator) | 28.7 / 30.5 / 13.5 / 70.8 / 50.6 cm³ |
| Heater | 40 tubes, 3.02 mm i.d. × 245.3 mm |
| Cooler | 312 tubes, 1.08 mm i.d. × 46.1 mm |
| Regenerator | wire mesh, ε = 0.697, wire 40 µm, length 22.6 mm, flow area 24.06 cm² |

### 2.2 Thermoelectric device

The production device model is the standard mean-temperature formulation per module (127 couples; legs 1.4 × 1.4 × 1.2 mm): with couple Seebeck coefficient α(T), per-leg resistivity ρ(T) and conductivity k(T) from the tabulated data compiled in [10,11] (Bi₂Te₃ 300–550 K; PbTe 500–850 K), module resistance R = 2NρL/A·r_f and conductance K = 2NkA/L·k_f, with contact-resistance factor r_f = 1.15 and thermal-bypass factor k_f = 1.05 (both 1.0 for the ideal verification device). Open-circuit voltage, current, power and hot-side heat follow the usual closed forms at a specified load ratio; a zero-ΔT guard keeps the efficiency defined at degenerate points.

The device model is *verified* (Section 3.2) against an independent boundary-value solver written for this revision: a couple-level finite-volume discretisation of d/dx(k dT/dx) + ρJ² − τJ dT/dx = 0 with Thomson coefficient τ = T·d(α/2)/dT (symmetric leg split, stated as an assumption), Picard iteration on properties and operating current, independently computed hot- and cold-face fluxes, and explicit convergence flags. Hot-junction temperatures are capped per material (Bi₂Te₃ 550 K, PbTe 850 K, the table maxima) in every system-level solve; a bisection that cannot bracket the requested heat duty within the cap raises an error rather than returning a boundary value.

### 2.3 System coupling and configurations

The heat source is an exhaust stream at T_src = 1100 K with heat-capacity rate C_s = 150 W/K. The engine heater has conductance UA_H = 300 W/K; a design is heater-feasible if the UA required to deliver its Q_h at its T_h does not exceed UA_H, and T_h is solved from that balance rather than imposed (at the reference point T_h = 981 K and the stream leaves the heater at 998 K). **Feasibility is evaluated per configuration**: the B-inserted engine state draws a different Q_h than the base state and is checked separately. Four configurations are compared: BASE (engine alone), A (exhaust bottoming on the post-heater stream), B (TEG inserted in the engine's cold-end rejection path), A+B.

Cooling is *fair*: BASE and B reject through the same cold-side exchanger (UA_C) with the same interface allowance (ΔT_IF = 4 K); scenarios are water (300 K, UA_C 950 W/K), mild air (305 K, 475) and hot-climate air (315 K, 300). In configuration B the exchanger carries only the heat the TEG did not extract, Q_k − P_gross; gross TEG generation, delivered power (× 0.95 electrical factor) and the conversion loss (dissipated in the power conditioner, outside the thermal path) are carried as separate quantities, and the B fixed-point iteration runs to |ΔT_k| < 0.01 K with its residual reported. An array that cannot absorb Q_k below the material cap makes the design infeasible — recorded as such, never clamped. A passive-block control (same added thermal resistance, no generation) separates B's penalty from its harvest. Configuration A uses the sliced bottoming model built on Section 2.2's device model: the stream is cooled in 20 K slices toward T_stack, each slice's modules at the slice log-mean temperature minus a 12 K approach, PbTe where the junction is ≥ 560 K else Bi₂Te₃, junctions capped at 850 K; module counts are continuous during optimisation and integer (229) at the reference design. Bypass is explicit throughout: N_B = 0 modules *is* the bypass design, in the dataset and the optimiser alike.

Performance is reported on three bases, never mixed: indicated (engine net work from the loss model, plus delivered TEG power where a TEG is present), delivered electrical (indicated engine power × drive efficiency 0.80 × generator efficiency 0.95, plus delivered TEG power), and net practical (delivered, minus cooling auxiliaries, Section 5.3). Efficiency denominators are stated wherever used: η_eng = W/Q_h for the engine; η_ext = W/Q_extracted with Q_extracted the heat actually drawn from the source stream; the fixed-reference η_ref of earlier drafts (proportional to power by construction) is no longer used as an objective or a headline.

### 2.4 Dataset, surrogates and optimisation

A 300-point Latin-hypercube dataset (seed 123) spans T_h ∈ [880, 1020] K, p_mean ∈ [2.8, 6.9] MPa, f ∈ [25, 55] Hz, N_B ∈ [0, 800], ΔT_int ∈ [2, 12] K, T_stack ∈ [400, 520] K under water cooling, each point evaluated with the reduced-fidelity model (360-step cycle) under per-configuration feasibility; 283 points evaluated successfully, 179 are base-feasible and 201 B-feasible, and 17 points are recorded as configuration-B-infeasible (array unable to absorb Q_k below the cap). Gradient-boosting regressors predict each configuration's power; gradient-boosting classifiers predict each feasibility label. Classifier quality is reported in full (accuracy, precision, recall, false-positive rate, confusion matrix, and accuracy inside the uncertain probability band 0.3–0.7), and the optimiser only accepts surrogate candidates whose predicted feasibility probability is ≥ 0.9. Optimisation is performed three ways: per-configuration maximum power by surrogate-assisted search; a direct differential-evolution baseline on the true reduced model (bounded budget, Section 4.4) to test whether the surrogate pipeline adds anything; and NSGA-II on the genuinely competing objectives (W_A+B, η_ext,A+B) over three seeds. **Every reported optimum and every Pareto candidate is re-verified on the full-fidelity model (720-step cycle) with true feasibility checks, and the Pareto front is non-dominated-filtered at full fidelity only.**

### 2.5 Uncertainty, sensitivity and testing

Uncertainty in configuration B's net gain is propagated by paired Monte Carlo (60 draws per cooling scenario, identical draws for BASE and B) over regenerator effectiveness U[0.90, 0.98], a pressure-drop correlation multiplier U[0.80, 1.25] applied to the dissipation integral, TEG contact factor U[1.05, 1.30], TEG bypass factor U[1.00, 1.15] and cooling UA × U[0.90, 1.10]; medians at 30 and 60 draws check sampling convergence. This parameter set is deliberately wider than the one used in earlier drafts of this study, and the conclusion's strength is stated accordingly. Global sensitivity of W_A+B uses Sobol indices (Saltelli sampling, N = 1024, 8,192 model evaluations on the surrogate) over the box T_h ∈ [880, 920] K, p ∈ [2.8, 6.5] MPa, f ∈ [25, 55] Hz, N_B ∈ [0, 800], ΔT_int ∈ [2, 12] K, T_stack ∈ [400, 520] K — the code's sampling domain and this text are identical — with a perturbation test (×0.5, ×1.5) on the outputs of classifier-predicted-infeasible samples to bound their influence on the indices. All physical models sit in one authoritative codebase (system.py, system2.py, teg.py, teg_seg.py, losses.py, adiabatic.py); superseded implementations are archived and labelled. An automated assertion suite (tests_physics.py) covers Ergun odd-symmetry and dissipation sign, the engine energy identity, TEG balance/Carnot/mesh independence, zero-flow and zero-ΔT edges, bracket rejection, and the B coupling split; dependencies are pinned in requirements.txt; seeds are stated wherever randomness is used.

## 3. Validation

### 3.1 Engine: GPU-3 benchmark

At the benchmark point the adiabatic core gives 7,677 W at 62.38 % efficiency, against Urieli's published adiabatic solution of 8,300 W at 62.5 % [6] — the efficiency agrees to 0.12 percentage points and the charge mass to 0.2 % (1.138 g vs 1.136 g), with no fitted parameter; this is verification against an independent implementation of the same idealised model, not experimental validation. The corrected loss ladder gives **5,165 W indicated at 32.1 %**, against the measured **3,958 W brake at 35.0 %** [7,8]: indicated power overpredicts by 30 % (the pre-correction ladder overpredicted by 63 %), while efficiency now *underpredicts* by 2.9 points because the model's heater duty carries the full ineffectiveness and conduction loads. The two power figures are not the same quantity: the experiment is brake power, downstream of the drive. Applying the drive-efficiency range Thieme reports for this engine family (0.69–0.84 [12]) to the model's indicated power gives a brake-equivalent band of **3.56–4.34 kW, which brackets the measured 3,958 W**. The remaining indicated-basis gap is attributed to mechanisms the decoupled ladder does not model — finite-rate heat transfer in the exchangers, shuttle loss, gas-spring hysteresis and the coupled (rather than post-processed) pressure field — and is carried as model-form uncertainty (Sections 5–6). Regenerator effectiveness moves efficiency only: ε_r = 0.90/0.95/0.97 gives 26.4/32.1/35.2 % at constant 5,165 W, so the measured 35.0 % lies inside the model's ε_r range while the power comparison is unaffected. Validation remains single-point: published GPU-3 data at other pressures, frequencies and temperatures in a form extractable for quantitative comparison are scarce, and we do not manufacture additional points.

### 3.2 TEG device

For an ideal constant-property device the mean-temperature model reproduces the analytic matched-load power V_oc²/4R and the ZT maximum-efficiency formula exactly. The boundary-value solver closes its energy balance to a relative residual of ≈ 9 × 10⁻⁴ at 80 slices (shrinking with refinement), keeps every efficiency below the corresponding Carnot value, and is mesh-independent in power to four significant figures between 20 and 160 slices. Against it, the production mean-temperature model overpredicts module power by 2.0–5.2 % at the tested conditions (Bi₂Te₃ 500/300 K: −5.2 % segmented-vs-mean; 450/310 K: −2.0 %; PbTe 800/500 K: −2.8 %); this bias is reported, not corrected away, and is small next to the system-level effects below. The property-averaging question is revisited at stack level in Section 5.2.

**Table 2.** Benchmark summary (GPU-3, helium, 4.13 MPa, 41.72 Hz, 977/288 K).

| Model | Power | Efficiency | Basis |
|---|---|---|---|
| Adiabatic core | 7,677 W | 62.38 % | indicated, idealised |
| Published adiabatic [7] | 8,300 W | 62.5 % | indicated, idealised |
| Loss ladder (this work, corrected) | 5,165 W | 32.1 % | indicated |
| Loss ladder, brake-equivalent (×0.69–0.84) | 3,564–4,339 W | — | brake |
| Experiment [7,8] | 3,958 W | 35.0 % | brake |

![Figure 1](step2_ladder.png)
*Figure 1. GPU-3 benchmark ladder: adiabatic core, corrected loss model with its brake-equivalent band, and the measured brake power.*

## 4. System results

### 4.1 Reference point

At the reference design (p_mean = 4.13 MPa, f = 41.72 Hz, water cooling, T_h solved = 981 K, engine cold end 315 K under base cooling) the engine alone delivers 4.56 kW at η_eng = 29.8 % (Q_h = 15.30 kW). Configuration A adds 5.69 kW delivered from 229 modules, for 10.26 kW total (**+125 %** on the indicated basis). Configuration B is negative at every size: at N = 800 the array harvests 63 W delivered while the raised cold end costs the engine 389 W (passive control), net **−327 W**; at N = 200 the net is −886 W. Equipping A with B (A+B, B at N = 800) gives 10.00 kW — *less* than A alone, so at the reference point the cold-end array subtracts value even when the bottoming array is present.

**Table 3.** Reference point by configuration (water cooling; indicated basis, TEG at delivered power).

| Configuration | Engine (kW) | TEG delivered (kW) | Total (kW) | vs BASE |
|---|---|---|---|---|
| BASE | 4.56 | — | 4.56 | — |
| A | 4.56 | 5.69 | 10.26 | +125 % |
| B (N = 800) | 4.17 | 0.06 | 4.24 | −7 % |
| A+B (B at N = 800) | 4.17 | 5.83 | 10.00 | +119 % |

### 4.2 Regime map and uncertainty for configuration B

Across the cooling regime map (three scenarios × N ∈ {200, 400, 800}) B's net gain is negative at all nine points, from −282 W (hot air, N = 800) to −886 W (water, N = 200): poorer cooling does not rescue the placement, because the same conditions that raise the TEG's ΔT also raise the engine's cold-end penalty. Under the expanded paired uncertainty analysis of Section 2.5, B's net gain at N = 800 has median −460 W (water), −447 W (mild air) and −415 W (hot air), with interquartile ranges of roughly ±200 W and **P(gain > 0) = 0.12–0.17** across scenarios; medians at 30 and 60 draws agree within 45 W. The honest statement is therefore probabilistic: under the stated model and the expanded parameter set, the cold-end placement is a liability with probability ≈ 0.85, driven by draws in which the pressure-drop penalty is mild and the TEG contact factors are favourable. (An earlier draft's narrower draw set returned no positive draw in 60; the wider, more defensible set does not support that stronger claim, and we do not make it.)

### 4.3 Delivered basis and source-capacity context

On the delivered-electrical basis the reference point reads BASE 3.47 kW, A 9.16 kW (+164 %; the TEG contribution is not drive-discounted), B's net −0.25 to −0.31 kW across the drive range. Configuration A's gain is tied to the source size: it scales with the heat the engine leaves in the stream, and the +125 % figure belongs to C_s = 150 W/K; the source sweep of the previous draft (+43 % at C_s = 75 to +207 % at C_s = 300, same method) is unchanged in character. Cooling auxiliaries for A are costed in Section 5.3.

### 4.4 Optimisation

The feasibility classifiers reach accuracy 0.897 (base) and 0.940 (B) with precision 0.90/0.95, recall 0.93/0.97 and false-positive rates 0.149/0.111; inside the uncertain probability band (0.3–0.7) accuracy falls to 0.52–0.68, which is why the search threshold is set conservatively at 0.9 and no surrogate number is reported unverified. Regressor quality (5-fold cross-validation) is R² = 0.982/0.964/0.945/0.907 for BASE/A/B/A+B with RMSE 162/195/263/303 W and maximum errors up to 1.43 kW — adequate for search, not for reporting. Of 22 unique candidates taken to full-fidelity verification, 17 proved truly feasible; the verified best designs are:

**Table 4.** Verified best design per configuration (full fidelity, true feasibility).

| Config | Best total (kW) | T_h (K) | p (MPa) | f (Hz) | N_B | ΔT_int (K) | T_stack (K) |
|---|---|---|---|---|---|---|---|
| BASE | 6.92 | 956 | 6.73 | 31.9 | — | — | — |
| A | 12.18 | 956 | 6.73 | 31.6 | — | — | 447 |
| B | 6.67 | 949 | 6.67 | 35.0 | 729 | 2.5 | 470 |
| A+B | 11.87 | 956 | 6.73 | 31.6 | 781 | 2.1 | 447 |

Hybridisation, isolated at the optima, mirrors the reference point: bottoming adds +5.26 kW to the best BASE, the best B-equipped design sits 0.25 kW *below* the best BASE, and adding B to the best A design costs 0.31 kW. The verified Pareto front for (W_A+B, η_ext) contains six non-dominated designs from (11.27 kW, 12.96 %) to (11.87 kW, 12.13 %): the efficiency objective buys 0.8 points of extracted-heat efficiency for 0.6 kW of power. As a baseline check, the best feasible rows of the 300-point dataset itself reach 7.07/12.21/6.60/11.57 kW (BASE/A/B/A+B, reduced fidelity): the pipeline's verified A+B best improves on the best sampled A+B design by 0.30 kW, its verified A best matches the best sampled A design, and its distinctive product is the verified Pareto front, which unordered sampling does not organise. No design found by any method equips the cold end profitably, and no claim of global optimality is made: these are the best designs found under the stated searches, each verified at full fidelity.

### 4.5 Sensitivity

Sobol indices for W_A+B over the box stated in Section 2.5 identify mean pressure (S1 0.53, ST 0.56) and module count N_B (S1 0.23, ST 0.27) as the dominant pair, with frequency (0.10/0.12) and stack temperature (0.08/0.09) minor and T_h and ΔT_int negligible *within this box* (T_h's range is narrow by construction). The classifier marks 5.8 % of Saltelli samples predicted-infeasible; perturbing those samples' outputs by ×0.5/×1.5 moves S1 by up to ≈ 0.3 and can swap the order of the dominant pair (at ×0.5, N_B leads). The defensible claim is therefore that (p_mean, N_B) is the dominant pair, not a precise ranking or share.

![Figure 2](step4_v2.png)
*Figure 2. Left: reference-point totals by configuration. Right: configuration B net gain across the cooling regime map (all negative).*

![Figure 3](step5_v3.png)
*Figure 3. Left: verified Pareto front for A+B (full fidelity). Right: Sobol indices for W_A+B.*

## 5. Discussion

### 5.1 The screening criterion, re-derived

Configuration B's economics reduce to a race between two terms: the TEG harvest, bounded by η_TEG·Q_k, and the engine penalty |∂W/∂T_k|·ΔT_k imposed by inserting the array's thermal resistance into the rejection path. Writing the array's total thermal conductance as K_array, the harvest term at the array's own ΔT is η_TEG·K_array·ΔT_TEG, and the placement pays only if, per kelvin of cold-end rise, η_TEG·K_array > |∂W/∂T_k|. On the corrected model the benchmark cold-end sensitivity is **∂W/∂T_k ≈ −20.2 W/K** (the loss-free adiabatic model gives a consistent −21 to −24 W/K family; neither is an independent measurement, Section 6). A Bi₂Te₃ array's η_TEG·K_array at near-ambient rejection temperatures is ≈ 4 W/K at any practical size — the per-module conductance and the low ΔT efficiency multiply against it — short of the 20.2 W/K threshold by a factor of ≈ 5, a structural gap that adding modules cannot close because K_array and the penalty's ΔT scale together. The criterion is a screening approximation, not a theorem: it agrees with the coupled model's sign classification at every point evaluated in this study (reference point, regime map, uncertainty draws at the median), and it explains *why* the exhaust placement succeeds where the cold-end placement fails — on the exhaust stream, no engine derivative is paid per kelvin, so even a modest η_TEG·K_array is pure gain. One sentence: a cascade TEG belongs on heat streams whose temperature nobody else is paying for.

### 5.2 Property-data uncertainty in the bottoming model

The PbTe property table spans 500–850 K, but bottoming legs span from their hot junction down to the 310 K coolant, so the sub-500 K portion of every PbTe leg is extrapolated by construction (production: endpoint clamping). We quantify the exposure three ways on the corrected models. (i) *Segment-size independence:* the sliced stack at 40/20/10/5 K slices gives 5.56/5.69/5.63/5.66 kW delivered — a ±1 % band with no monotone trend. (ii) *Stack-level treatments:* extending the table below 500 K by linear extrapolation changes the reference A harvest to 5.67 kW (−0.4 %); a deliberately pessimistic distortion (α × 0.8, ρ × 1.3, k × 1.2 below 500 K) gives 5.39 kW (−5.3 %). The stack-level spread across the three treatments is therefore 5.39–5.69 kW. (iii) *Module-level exposure:* at a single PbTe module whose leg profile crosses 500 K (700/350 K junctions), the boundary-value solver gives 32.08 W (clamp), 32.44 W (linear, +1.1 %) and 26.54 W (pessimistic, −17.3 %): the sensitivity is real at module level but diluted at stack level, because only the cold tails of the hottest legs sit below 500 K. The clamp is retained for production; the −5 % stack-level stress figure is carried as the property-data uncertainty on A's harvest. Genuine sub-500 K PbTe data would retire this term; we found none in a form usable here.

### 5.3 Practical balance for configuration A

A's 5.69 kW is delivered electrical power at the module terminals' conversion stage, not yet net plant gain. The bottoming stack rejects ≈ 79 kW of heat to its coolant loop (extracted 85.2 kW minus generated), requiring a loop UA of ≈ 8.7 kW/K — roughly nine times the engine's cold-side exchanger — and a pumping allowance of 0.14–0.69 kW (flow ≈ 1.9 kg/s, Δp 50–200 kPa, pump-motor efficiency 0.55–0.70 [13]), putting A's net contribution at **+5.0 to +5.55 kW** at the reference point before any exhaust-backpressure penalty, which we do not model and flag as a further debit. The 229-module count, its manifolding and its contact-resistance control are a real engineering cost that a power-only objective does not price; the Pareto front of Section 4.4 is therefore also reported against extracted-heat efficiency, and designs should be read as thermal upper bounds pending a cost model. None of this reverses the placement conclusion — A's margin is an order of magnitude larger than its auxiliaries — but the headline percentage (+125 % indicated, +164 % delivered) is a *gross* figure and is labelled as such wherever it appears.

### 5.4 Novelty

Against the closest prior work — Omam's Stirling–TEG hybrid modelling [2], Mohammadnia and co-workers' cold-side integration analysis [4], and the hybrid-cycle modelling of [3] — the differences are the finite-source feasibility coupling with per-configuration constraints, the identical-cooling-path comparison with a passive control, the expanded paired uncertainty statement, and the screening criterion in derivative form. The optimisation machinery (surrogates, NSGA-II, Sobol) is standard; its role here is evidentiary — mapping where the conclusions hold — and Section 4.4 reports plainly what it did and did not add over a direct baseline.

## 6. Limitations

1. **Single-point experimental validation.** The engine is validated at one published benchmark point; the brake-equivalent band brackets the measurement, but no multi-condition dataset was available in extractable form. Conclusions are conditional on the model.
2. **The central sensitivity is model-derived.** ∂W/∂T_k ≈ −20.2 W/K comes from the same model family it is used to judge; agreement between the ladder and adiabatic variants is internal consistency, not independent physical evidence. A measured cold-end sensitivity, or an independently validated higher-fidelity model, remains the single most valuable addition to this study.
3. **Model-form uncertainty is named, not sampled.** The UQ covers parameters; the decoupled-ladder structure itself (post-processed friction, no finite-rate exchangers, no shuttle or hysteresis terms) is a further uncertainty the probability statements do not include.
4. **PbTe sub-500 K properties** are extrapolated; the stack-level stress spread is −5 % (Section 5.2), and the module-level sensitivity reaches −17 % under a deliberately pessimistic distortion.
5. **Surrogate limits.** Regressor max errors reach ≈ 1.4 kW (A+B) and classifier accuracy inside the feasibility boundary band is 0.52–0.68; the pipeline mitigates both (conservative 0.9 threshold, full-fidelity re-verification of every reported design), but unexplored regions of the design box are not certified by the surrogates.
6. **Practical debits not modelled:** exhaust backpressure from the bottoming exchanger, module cost and manifolding, contact-resistance ageing, and part-load behaviour.

## 7. Conclusions

1. On a finite 1100 K source with solved heater temperature and per-configuration feasibility, exhaust bottoming is worth **+5.69 kW delivered at the reference point (total 10.26 kW, +125 % indicated; +5.0 to +5.55 kW net of pumping)**, and the optimised designs of Section 4.4 widen, but do not change the character of, that gain.
2. The cold-end placement is a net liability at the reference point at every array size and across the cooling regime map; under expanded paired uncertainty it is negative at the median with P(gain > 0) = 0.12–0.17. Bypass is preferable to every cold-end-equipped design evaluated.
3. The placement question is decided by a screening quantity, η_TEG·K_array vs |∂W/∂T_k| = 20.2 W/K; near-ambient Bi₂Te₃ arrays fall short by ≈ 5×, structurally. The criterion agreed with the coupled model at every point evaluated.
4. Model corrections matter at headline level: the sign-consistent Ergun ladder moved the benchmark from +63 % to +30 % indicated overprediction and put the brake-equivalent band over the measurement; a frequency-blind conduction term and an uncoupled cooling balance each distorted design rankings. Any future hybrid study should treat those three as checklist items.
5. The evidence package (code, dataset, tests, audit and reproduction scripts) is deposited publicly [14]; every number in this paper traces to an executable script.

## Declarations

**Funding:** This research received no external funding.
**Competing interests:** The authors declare no competing interests.
**Data and code availability:** Model code, the 300-design dataset, the audit and reproduction scripts and the assertion test suite are deposited in a public repository: https://github.com/MohamedO6/stirling-teg-simulation
**Author contributions (CRediT):** [To be confirmed by both authors.]

## References

[1] M.T. Mohamed, M.A. Nabieh, Enhancing Stirling Engine Efficiency Through Integration with Thermoelectric Generators, Sharkya STEM School project report, 2024.
[2] S. Hasanpour Omam, Exhaust waste energy recovery using Otto-ATEG-Stirling engine combined cycle, Appl. Therm. Eng. 183 (2021) 116210.
[3] A. Mohammadnia, B.M. Ziapour, Investigation effect of a spectral beam splitter on performance of a hybrid CPV/Stirling/TEG solar power system, Appl. Therm. Eng. 180 (2020) 115799.
[4] A. Mohammadnia, B.M. Ziapour, F. Sedaghati, L. Rosendahl, A. Rezania, Utilizing thermoelectric generator as cavity temperature controller for temperature management in dish-Stirling engine, Appl. Therm. Eng. 165 (2020) 114568.
[5] D. Champier, Thermoelectric generators: a review of applications, Energy Convers. Manag. 140 (2017) 167–181.
[6] I. Urieli, D.M. Berchowitz, Stirling Cycle Engine Analysis, Adam Hilger, 1984.
[7] W.R. Martini, Stirling Engine Design Manual, NASA CR-168088, 2nd ed., 1983.
[8] M. Babaelahi, H. Sayyaadi, A new thermal model based on polytropic numerical simulation of Stirling engines, Appl. Energy 141 (2015) 143–159 (GPU-3 parameter set and test data as compiled therein).
[9] S. Ergun, Fluid flow through packed columns, Chem. Eng. Prog. 48 (1952) 89–94.
[10] D.M. Rowe (ed.), CRC Handbook of Thermoelectrics, CRC Press, 1995 (property tables as compiled therein).
[11] H.J. Goldsmid, Introduction to Thermoelectricity, Springer, 2010.
[12] L.G. Thieme, High-power baseline and motoring test results for the GPU-3 Stirling engine, NASA TM-82646, 1981 (drive-efficiency range); low-power baseline: NASA TM-79103, 1979.
[13] U.S. Department of Energy, Improving Pumping System Performance: A Sourcebook for Industry, 2nd ed., 2006.
[14] M.T. Mohamed, M.A. Nabieh, Stirling–TEG simulation study: code, data and reproduction package, GitHub repository, 2026. https://github.com/MohamedO6/stirling-teg-simulation

---

*Working draft v8 (2026-12-04). Model corrections of review round 8 implemented throughout: signed Ergun ladder, rate-form conduction, BVP-verified TEG device model, per-configuration feasibility, unified bottoming, expanded UQ. Repository: https://github.com/MohamedO6/stirling-teg-simulation*
