# When does a thermoelectric cascade pay? A feasibility-coupled, uncertainty-quantified simulation study of Stirling–thermoelectric waste-heat recovery

Mohamed Tamer Mohamed ^a,\*^, Mohamed Awad Nabieh ^b^

^a^ Communications and Information Engineering Program, Zewail City of Science and Technology, Giza, Egypt
^b^ Department of Electronics and Communications Engineering, Egypt-Japan University of Science and Technology (E-JUST), New Borg El Arab City, Alexandria, Egypt
\* Corresponding author: s-mohamed.tamer@zewailcity.edu.eg

---

## Abstract

Where a thermoelectric generator (TEG) is inserted into a Stirling waste-heat system determines whether its electrical harvest exceeds the penalty it imposes on the engine. We compare exhaust bottoming (A), cold-end insertion (B), and their combination using a five-cell adiabatic engine model with an unfitted loss ladder, a finite-source feasibility constraint, and temperature-dependent TEG models checked against analytical limits and a boundary-value solver. At the GPU-3 benchmark, the model predicts 5.16 kW indicated at 32.1% efficiency; a brake-equivalent band of 3.56–4.34 kW includes the measured 3.958 kW, although this single-point comparison does not validate the coupled system. On an 1100 K source (150 W/K; heater conductance 300 W/K), continuous-bank exhaust bottoming adds 5.69 kW before cooling auxiliaries. The reference total increases from 4.56 to 10.25 kW on the stated accounting basis; delivered electrical output increases from 3.47 to 9.16 kW. Cold-end insertion reduces nominal output. In 60 paired uncertainty attempts per cooling scenario, 0/22, 0/28, 0/44 jointly source-feasible comparisons show a positive gain; the corresponding one-sided 95% upper probability bounds are 12.7%, 10.1% and 6.6%, conditional on joint feasibility and the assumed distributions. Full-fidelity candidate checks find best equipped totals of 12.58 kW (A) and 12.19 kW (A+B). A local screening criterion compares loaded-array conversion per kelvin with the engine's model-derived cold-end sensitivity. The findings support exhaust placement in the evaluated scenarios, subject to property extrapolation, cooling assumptions, finite search coverage and absent independent validation of the cold-end response.

**Keywords:** Stirling engine; thermoelectric generator; waste-heat recovery; GPU-3; feasibility coupling; uncertainty quantification

---

## 1. Introduction

Stirling engines convert external heat to work at high theoretical efficiency and are a recurring candidate for waste-heat recovery, while thermoelectric generators (TEGs) offer solid-state conversion of low-grade heat with no moving parts. Combining the two — harvesting heat the engine rejects, or heat downstream of it — is an old idea that our own school prototype work [1] explored experimentally at small scale. The published record on such hybrids is mixed: exhaust-side thermoelectric recovery on engines has shown genuine if modest gains [2,3], cold-side integration studies examine temperature management under specified thermal boundary conditions [4,5]. This study examines placement with the following modelling choices: (i) the finite heat source constrains hot-end temperature through heater feasibility; (ii) every configuration is checked against its *own* feasibility constraints; (iii) BASE and B share an identical rejection exchanger, so the comparison is fair; and (iv) the engine's cold-end temperature sensitivity — the quantity that decides the cold-end placement — is computed, uncertainty-quantified and confronted with a screening criterion rather than assumed away.

This paper provides that assessment as a simulation study. Its contributions are: (1) a corrected, openly deposited model chain — adiabatic Stirling core, decoupled loss ladder with a sign-consistent Ergun regenerator model, temperature-dependent TEG device model verified against a Thomson-effect boundary-value solver, and a feasibility-coupled system layer — benchmarked against the GPU-3 record with the indicated/brake accounting made explicit; (2) a per-configuration comparison of exhaust bottoming (A), cold-end insertion (B) and their combination (A+B) under a common source constraint, with a shared BASE/B rejection exchanger and a separate bottoming coolant loop; (3) a paired uncertainty analysis over an expanded parameter set (regenerator effectiveness, pressure-drop correlation factor, TEG contact and bypass factors, cooling UA) that states the cold-end conclusion probabilistically; and (4) a screening criterion for rejection-path TEG placement, re-derived from the corrected model, that separates delivered TEG harvest from the modelled engine penalty. Section 2 describes the models and the corrections applied to them in this revision; Section 3 assesses the engine benchmark and device checks; Section 4 reports the system results; Section 5 discusses the criterion, the property-data uncertainty and the practical balance; Section 6 lists limitations; Section 7 concludes.

## 2. Models and methods

### 2.1 Stirling engine

The engine model follows Urieli's formulation [6]: a Schmidt (isothermal) analysis provides the reference cycle, and a five-cell adiabatic model (compression space, cooler, regenerator, heater, expansion space) integrates the cell energy and mass balances over the cycle with ideal-gas helium, the GPU-3 geometry of Table 1 [7,8], and convergence to a periodic state. On top of the adiabatic core, a decoupled loss ladder subtracts, in order, flow-friction dissipation in the heater, regenerator and cooler, and adds regenerator-ineffectiveness and conduction heat loads to the heater duty. Three corrections to the ladder were made in this revision, each verified by an automated test (Section 2.5):

1. **Regenerator friction.** The pressure gradient uses the *signed* Ergun form [9] Δp/L = 150μ(1−ε)²/(ε³d_w²)·u + 1.75(1−ε)/(ε³d_w)·ρu|u|, with superficial velocity u on the published flow area. An earlier implementation used |u| in the viscous term, which kept that term positive under flow reversal and understated |Δp| — hence dissipation — over half the cycle; the corrected benchmark power is 20 % lower (Section 3). Dissipation is the cycle integral of |Δp|·|ṁ|/ρ and is non-negative by construction.
2. **Conduction.** The housing conduction load is a *rate*, Q̇_cond = C_cond·(T_h − T_k) with C_cond = 0.4178 W/K, calibrated so the rate equals 6.9 J/cycle at the GPU-3 benchmark frequency (41.72 Hz) and ΔT = 689 K [7,8]; the per-cycle energy is the rate divided by the operating frequency. The earlier form held the per-cycle loss constant, which mis-states the loss at every frequency except the calibration point — material here because frequency is a design variable (25–55 Hz).
3. **Bookkeeping.** Heater, cooler and regenerator dissipation are evaluated from the adiabatic solution's mass-flow waveforms; the engine energy identity Q_h = W + Q_k holds exactly in the implementation and is asserted in the test suite.

The regenerator effectiveness ε_r = 0.95 is an assumption, not a fit; its sensitivity is reported (Section 3). No parameter of the engine model is fitted to the benchmark.

**Table 1.** GPU-3 parameters used (geometry after [7,8]; operating point: helium, p_mean = 4.13 MPa, f = 41.72 Hz, T_h = 977 K, T_k = 288 K).

| Quantity | Value |
|---|---|
| Swept volumes (compression / expansion) | 114.13 / 120.82 cm³ |
| Dead volumes (comp. / exp. / cooler / heater / regenerator) | 28.68 / 30.52 / 13.18 / 70.28 / 50.55 cm³ |
| Heater | 40 tubes, 3.02 mm i.d. × 245.3 mm |
| Cooler | 312 tubes, 1.08 mm i.d. × 46.1 mm |
| Regenerator | wire mesh, ε = 0.697, wire 40 µm, length 22.6 mm, flow area 24.06 cm² |

### 2.2 Thermoelectric device

The production device model is the standard mean-temperature formulation per module (127 couples; Bi₂Te₃ legs 1.4 × 1.4 × 1.2 mm and PbTe legs 2 × 2 × 2 mm): with couple Seebeck coefficient α(T), per-leg resistivity ρ(T) and conductivity k(T) from the tabulated data compiled in [10,11] (Bi₂Te₃ 300–550 K; PbTe 500–850 K), module resistance R = 2NρL/A·r_f and conductance K = 2NkA/L·k_f, with contact-resistance factor r_f = 1.15 and thermal-bypass factor k_f = 1.05 (both 1.0 for the ideal verification device). Open-circuit voltage, current, power and hot-side heat follow the usual closed forms at a specified load ratio; a zero-ΔT guard keeps the efficiency defined at degenerate points.

The device model is *verified* (Section 3.2) against an independent boundary-value solver written for this revision: a couple-level finite-volume discretisation of d/dx(k dT/dx) + ρJ² − τJ dT/dx = 0 with Thomson coefficient τ = T·d(α/2)/dT (symmetric leg split, stated as an assumption), Picard iteration on properties and operating current, independently computed hot- and cold-face fluxes, and explicit convergence flags. Hot-junction temperatures are capped per material (Bi₂Te₃ 550 K, PbTe 850 K, the table maxima) in every system-level solve; a bisection that cannot bracket the requested heat duty within the cap raises an error rather than returning a boundary value.

### 2.3 System coupling and configurations

The heat source is an exhaust stream at T_src = 1100 K with heat-capacity rate C_s = 150 W/K. The engine heater has conductance UA_H = 300 W/K; a design is heater-feasible if the UA required to deliver its Q_h at its T_h does not exceed UA_H, and T_h is solved for the nominal reference. In the search, T_h is a design variable constrained by UA_req ≤ UA_H; hot-end control is assumed to reduce effective conductance below the available maximum when needed (at the reference point T_h = 981 K and the stream leaves the heater at 998 K). **Feasibility is evaluated per configuration**: the B-inserted engine state draws a different Q_h than the base state and is checked separately. Four configurations are compared: BASE (engine alone), A (exhaust bottoming on the post-heater stream), B (TEG inserted in the engine's cold-end rejection path), A+B.

Cooling is *fair*: BASE and B reject through the same cold-side exchanger (UA_C) with the same interface allowance (ΔT_IF = 4 K); scenarios are water (300 K, UA_C 950 W/K), mild air (305 K, 475) and hot-climate air (315 K, 300). In configuration B the exchanger carries only the heat the TEG did not extract, Q_k − P_gross; gross TEG generation, delivered power (× 0.95 electrical factor) and the conversion loss (dissipated in the power conditioner, outside the thermal path) are carried as separate quantities, and the B fixed-point iteration runs to |ΔT_k| < 0.01 K with its residual reported. An array that cannot absorb Q_k below the material cap makes the design infeasible — recorded as such, never clamped. Evaluating engine output at B's cold-end temperature without adding TEG generation isolates the engine-penalty term algebraically; it is not a separately solved passive-block thermal circuit. Configuration A uses the sliced bottoming model built on Section 2.2's device model: the stream is cooled in 20 K slices toward T_stack, each slice's modules at the slice log-mean temperature minus a 12 K approach, PbTe where the junction is ≥ 560 K else Bi₂Te₃, hot junctions capped at 850 K for PbTe and 550 K for Bi₂Te₃; continuous bank sizing is used for the main comparison; an energy-conserving integer-bank scenario is reported separately in Section 5.3. Bypass is explicit throughout: N_B = 0 modules *is* the bypass design, in the dataset and the optimiser alike.

Performance is reported on three bases, never mixed: indicated (engine net work from the loss model, plus delivered TEG power where a TEG is present), delivered electrical (indicated engine power × drive efficiency 0.80 × generator efficiency 0.95, plus delivered TEG power), and net practical (delivered, minus cooling auxiliaries, Section 5.3). Efficiency denominators are stated wherever used: η_eng = W/Q_h for the engine; η_ext = W/Q_extracted with Q_extracted the heat actually drawn from the source stream; the fixed-reference η_ref of earlier drafts (proportional to power by construction) is no longer used as an objective or a headline.

### 2.4 Dataset, surrogates and optimisation

A 300-point Latin-hypercube design (seed 123) spans T_h ∈ [880, 1020] K, p_mean ∈ [2.8, 6.9] MPa, f ∈ [25, 55] Hz, N_B ∈ [0, 800], ΔT_int ∈ [2, 12] K and T_stack ∈ [400, 520] K under water cooling. All 300 BASE/A states are retained, including cases where the inserted B array is infeasible: 188 designs are base-feasible and 201 are B-feasible; 17 B states fail the array/coupling constraints. This prevents a failed B array from deleting a valid engine-alone result. Reduced-fidelity evaluations use 360 steps and 14 cycles; reported candidate checks use 720 steps and 30 cycles.

Gradient-boosting regressors and feasibility classifiers guide per-configuration searches and three seeded NSGA-II searches on genuinely distinct objectives, W_A+B and η_ext,A+B. Classifier probability ≥0.9 is a search filter, not proof of feasibility. The full-fidelity verification pool combines selected search candidates, sampled winners, their 400 K stack-bound variants, 800-module variants and exact bypass controls. Each configuration is checked against its own source and array constraints. BASE/A candidates remain eligible when B is infeasible. The resulting front is the non-dominated set of evaluated equipped designs; global optimality is not claimed. Best found power is compared with the finite sampled pool at the same model fidelity where appropriate. A separate direct-DE script is supplied as an optional baseline; no unexecuted DE result is attributed to this run.

### 2.5 Uncertainty, sensitivity and testing

Paired Monte Carlo uses 60 attempted draws per cooling scenario with identical engine and cooling parameters applied to BASE and B: regenerator effectiveness U[0.90, 0.98], dissipation multiplier U[0.80, 1.25], TEG contact factor U[1.05, 1.30], thermal-bypass factor U[1.00, 1.15], and cooling UA multiplier U[0.90, 1.10] (seed 2026). These are fixed-operating-point tests at T_h=981 K, p=4.13 MPa and f=41.72 Hz, not re-optimised designs. Gain statistics include only draws in which both configurations satisfy UA_req ≤300 W/K and the B array converges. Counts for each individual configuration and every attempted draw are retained in uq2_results.json. The probability statements therefore concern the assumed input distribution conditional on joint feasibility; infeasible draws are neither successful recovery cases nor evidence of a negative gain. First-30-attempt summaries provide a limited sampling-stability check, not proof of tail convergence.

Sobol analysis uses 1,024 base Saltelli samples (8,192 surrogate evaluations) on T_h ∈ [880, 920] K, p ∈ [2.8, 6.5] MPa, f ∈ [25, 55] Hz, N_B ∈ [0, 800], ΔT_int ∈ [2, 12] K, T_stack ∈ [400, 520] K. All samples are retained to preserve sampling structure. Predictions outside the classifier's feasible region are explicitly tested with ×0.5/×1.5 output perturbations; these are sensitivity scenarios, not bounds on extrapolation error. Confidence-interval resampling uses seed 2026. The assertion suite covers pressure-loss reversal, rate-form conduction, energy identities, device convergence/Carnot/mesh checks, invalid heat loads, paired parameter propagation, exact bypass, and source-conserving integer bank sizing. Supported dependency ranges are specified in requirements.txt; requirements-audit-lock.txt records the exact independent-audit environment.

## 3. Validation

### 3.1 Engine: GPU-3 benchmark

At the benchmark point the adiabatic core gives 7,677 W at 62.38 % efficiency, against Urieli's published adiabatic solution of 8,300 W at 62.5 % [6] — the efficiency agrees to 0.12 percentage points and the charge mass to 0.2 % (1.138 g vs 1.136 g), with no fitted parameter; this is verification against an independent implementation of the same idealised model, not experimental validation. The corrected loss ladder gives **5,165 W indicated at 32.1 %**, against the measured **3,958 W brake at 35.0 %** [7,8]: indicated power overpredicts by 30 % (the pre-correction ladder overpredicted by 63 %), while efficiency now *underpredicts* by 2.9 points because the model's heater duty carries the full ineffectiveness and conduction loads. The two power figures are not the same quantity: the experiment is brake power, downstream of the drive. Applying the drive-efficiency range Thieme reports for this engine family (0.69–0.84 [12]) to the model's indicated power gives a brake-equivalent band of **3.56–4.34 kW, which brackets the measured 3,958 W**. The remaining indicated-basis gap is attributed to mechanisms the decoupled ladder does not model — finite-rate heat transfer in the exchangers, shuttle loss, gas-spring hysteresis and the coupled (rather than post-processed) pressure field — and is carried as model-form uncertainty (Sections 5–6). Regenerator effectiveness moves efficiency only: ε_r = 0.90/0.95/0.97 gives 26.4/32.1/35.2 % at constant 5,165 W, so the measured 35.0 % lies inside the model's ε_r range while the power comparison is unaffected. Bracketing brake power does not establish heater-duty accuracy: the model uses approximately 16.09 kW at this benchmark, whereas 3.958 kW/0.35 implies approximately 11.31 kW if the experimental efficiency uses the same heater-input basis. Mechanical rescaling does not resolve that heat-input discrepancy. Validation remains single-point: published GPU-3 data at other pressures, frequencies and temperatures in a form extractable for quantitative comparison are scarce, and we do not manufacture additional points.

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

At the nominal reference point (p_mean=4.13 MPa, f=41.72 Hz, water cooling, T_h≈981 K), the reduced-fidelity BASE state has T_k=315.3 K and heater duty 15.29 kW. Continuous-bank sizing gives 229.59 module-equivalents for A; this is not a buildable integer array. Integer sizing is reported separately in Section 5.3. All totals below sum indicated-net engine output and conditioned TEG output; they are accounting totals before cooling auxiliaries, not fully net plant electrical power.

**Table 3.** Nominal reference (reduced fidelity, continuous bottoming banks).

| Configuration | Engine (kW) | TEG delivered (kW) | Accounting total (kW) | vs BASE |
|---|---|---|---|---|
| BASE | 4.56 | — | 4.56 | — |
| A | 4.56 | 5.69 | 10.25 | +125% |
| B (N=800) | 4.17 | 0.06 | 4.23 | -7% |
| A+B (B at N=800) | 4.17 | 5.82 | 9.99 | +119% |

### 4.2 Regime map and uncertainty for configuration B

The nominal B gain is negative at all nine evaluated cooling/array combinations (Figure 2). Correct pairing requires the same regenerator and pressure-loss parameters in both branches. In the independent code audit, BASE was found to accept these parameters without passing them to its engine calculation; the previous 12–17% positive-gain estimate compared different engine parameterisations and is withdrawn. The corrected results, with finite-source checks on both branches, are:

| Cooling | BASE feasible | B feasible | Jointly feasible | Median gain (W) | 90% empirical interval (W) | Positive gains | One-sided 95% upper probability |
|---|---|---|---|---|---|---|---|
| Water | 22/60 | 30/60 | 22/60 | -315 | [-329, -300] | 0/22 | 12.7% |
| Mild air | 28/60 | 44/60 | 28/60 | -299 | [-315, -286] | 0/28 | 10.1% |
| Hot air | 44/60 | 56/60 | 44/60 | -278 | [-299, -266] | 0/44 | 6.6% |

The last column is a binomial upper confidence bound conditional on the jointly feasible subset and the assumed parameter distribution; observing no positives does not establish a zero physical probability. The first-30-attempt medians differ from the full-run medians by about 1 W or less. This checks the central estimate only; sample sizes are insufficient to establish a universal no-gain claim or a precise rare-event probability. No model-form uncertainty is included.

### 4.3 Delivered basis and source-capacity context

With drive efficiency 0.80 and generator efficiency 0.95, BASE electrical output is 3.47 kW and A electrical output is 9.16 kW before A's cooling demand. The gross electrical increase is 164%; the 125% accounting increase uses a different, explicitly stated denominator. At N=800, rescaling only engine output over drive efficiencies 0.69–0.84 gives a B delivered gain between -0.248 and -0.193 kW at this reference point. Other operating points were not re-ranked on a delivered-electrical basis. Source-capacity percentages from superseded models are not carried forward as current quantitative results; A's benefit remains conditional on the specified 150 W/K source.

### 4.4 Optimisation

Five-fold cross-validation gives BASE: R² 0.980, RMSE 172 W; A: R² 0.963, RMSE 198 W; B: R² 0.945, RMSE 263 W; A+B: R² 0.907, RMSE 302 W. The base/B classifier accuracies are 0.907/0.940; accuracy inside the 0.3–0.7 boundary band is 0.45/0.68. Full confusion matrices and errors are recorded in ai_layer3_results.json. These models guide candidate selection only.

The final union contains 56 full-fidelity evaluations, of which 36 are base-feasible and 51 are B-feasible. Sampled winners and monotone stack-temperature-bound variants are included alongside search-selected candidates. Reported B/A+B rows require an equipped array; exact bypass controls are evaluated separately.

**Table 4.** Best found designs in the evaluated candidate union (full fidelity).

| Config | Best total (kW) | T_h (K) | p (MPa) | f (Hz) | N_B | ΔT_int (K) | T_stack (K) |
|---|---|---|---|---|---|---|---|
| BASE | 7.17 | 946.6 | 6.810 | 33.91 | — | — | — |
| A | 12.58 | 946.6 | 6.810 | 33.91 | — | — | 400.0 |
| B | 6.77 | 921.2 | 6.674 | 41.79 | 800 | 2.00 | 400.0 |
| A+B | 12.19 | 954.2 | 6.706 | 32.91 | 800 | 2.08 | 400.0 |

The best found A total exceeds the best found BASE total by 5.41 kW. The best equipped B total differs from BASE by -0.40 kW, and the best found A+B total differs from A by -0.39 kW. These compare finite-search winners at different settings; the matched reference comparisons of Section 4.1 isolate insertion effects at one operating point. The evaluated equipped A+B Pareto front has 7 non-dominated designs spanning 11.04–12.19 kW and 11.61–12.69% extracted-heat efficiency. It is a front of evaluated designs, not a certificate of global optimality.

### 4.5 Sensitivity

Within the stated sampling box, pressure has S1/ST=0.52/0.56 and array size has 0.24/0.27; frequency and stack temperature are smaller in the central surrogate analysis. The classifier labels 5.8% of samples infeasible. Perturbing those predictions by ×0.5/×1.5 shifts individual first-order indices by up to 0.41 and total-order indices by up to 0.42, and can reverse the order of pressure and array size. These are substantial extrapolation effects. The indices describe this surrogate and chosen box; they do not establish precise variance shares on an independently verified feasible domain.

![Figure 2](step4_v2.png)
*Figure 2. Nominal accounting totals and B gains at fixed T_h=981 K under shared cooling; source: reference_results.json.*

![Figure 3](step5_v3.png)
*Figure 3. Full-fidelity front of evaluated equipped A+B designs and surrogate Sobol indices; sources: ai_layer3_results.json and sobol3_results.json.*

## 5. Discussion

### 5.1 The screening criterion, re-derived

At fixed hot-end temperature, pressure and frequency, the accounting gain is ΔW = P_del + W_eng(T_k,B) − W_eng(T_k,BASE). For a positive cold-end rise δT_k, define the model's average sensitivity over that interval as D_bar = [W_eng(T_k,BASE) − W_eng(T_k,B)]/δT_k. The exact accounting sign condition is then P_del/δT_k > D_bar. A local approximation replaces D_bar with −∂W/∂T_k; it is useful for screening, but does not supply an independent prediction of the coupled cold-end rise.

At the water-cooled reference with 800 modules, δT_k=20.22 K, P_del=62.54 W and the engine penalty is 389.18 W. Thus the delivered harvest per kelvin is 3.09 W/K, below the interval-average engine penalty of 19.25 W/K. Their difference reproduces the -326.64 W accounting loss. The benchmark derivative of approximately −20.2 W/K is model-derived at a different cold-end condition and should not be treated as a universal constant.

Writing Q_h,TEG = K_eff ΔT_TEG and P_del = η_del Q_h,TEG gives the equivalent condition η_del K_eff (ΔT_TEG/δT_k) > D_bar. K_eff is the loaded-device effective conductance, not simply the open-circuit material conductance; ΔT_TEG and the engine's incremental δT_k are different temperatures. Module count, contact drops and exchanger feedback change these quantities together. The evaluated negative gains therefore do not establish a size-independent impossibility theorem. On the accounting basis used here, exhaust bottoming avoids this direct cold-end penalty; its practical benefit still depends on cooling, backpressure and other auxiliaries. On a delivered-electrical basis, the engine term must additionally include drive and generator efficiencies.

### 5.2 Property-data uncertainty in the bottoming model

The PbTe property table spans 500–850 K; temperatures below 500 K therefore require an extrapolation assumption. The production model clamps to the endpoint values. The following are executed sensitivity scenarios, not calibrated uncertainty bounds.

The 40/20/10/5 K stream discretisations give 5.564/5.689/5.627/5.658 kW. This is observed discretisation sensitivity, not proof of mesh-independent physical accuracy.

For low-temperature sensitivity, the table is explicitly extended to 300 K before changing its values. Linear extrapolation uses the 500–600 K slope. The illustrative stress scales Seebeck coefficient by 0.8, resistivity by 1.3 and conductivity by 1.2 through 475 K, then returns continuously to the original 500 K entries. The original script applied a below-500 mask to a table with no entries below 500, so its purported alternative treatments were identical; those outputs are superseded.

| Treatment | Stack delivered power (kW) | PbTe module BVP power at 700/350 K (W) |
|---|---|---|
| clamp | 5.689 | 32.081 |
| linear | 5.670 | 32.439 |
| stress | 5.303 | 24.865 |

All cases, including applied properties and solver residuals, are stored in property_treatments_results.json. These assumptions are not independent measurements; missing sub-500 K properties remain an unresolved physical uncertainty.

### 5.3 Practical balance for configuration A

The continuous-bank estimate of 5.69 kW is conditioned electrical generation before auxiliaries. It uses 229.59 module-equivalents. Rounding each bank upward while solving its hot junction again to preserve the available stream heat gives 245 modules and 5.06 kW; simply rounding the counts at unchanged junction temperatures would violate the source balance. The integer result is a specific sizing scenario, not a complete exchanger design.

The stack rejects approximately 79 kW. An assumed 10 K mean rejection approach corresponds to an effective conductance of about 7.9 kW/K; a separately assumed 10 K water warm-up requires about 1.9 kg/s. For circuit pressure losses of 50–200 kPa and pump–motor efficiencies 0.55–0.70 [13], pumping demand is 0.14–0.69 kW. The continuous-bank contribution would therefore be 5.00–5.55 kW after pumping, whereas the integer-bank sizing scenario gives 4.37–4.92 kW. Both exclude exhaust backpressure and a detailed cooling-loop design. Gross accounting percentages and these conditional auxiliary-adjusted gains must not be interpreted as measured net plant performance.

### 5.4 Novelty

Against the closest prior work — Omam's Stirling–TEG hybrid modelling [2], Mohammadnia and co-workers' cavity-temperature-control study [4], and the hybrid solar-cycle modelling of [3] — the differences are the finite-source feasibility coupling with per-configuration constraints, the shared BASE/B rejection exchanger and explicit engine-penalty accounting, the expanded paired uncertainty statement, and the screening criterion in derivative form. The optimisation machinery is standard; its role is candidate selection and finite-domain exploration, with independent numerical re-evaluation of the reported designs. The feasible sampled pool supplies the reported comparison baseline.

## 6. Limitations

1. **Single-point experimental comparison.** The engine is compared with one published benchmark point; the brake-equivalent band brackets the measurement, but no multi-condition dataset was available in extractable form. Conclusions are conditional on the model.
2. **The central sensitivity is model-derived.** ∂W/∂T_k ≈ −20.2 W/K comes from the same model family it is used to judge; agreement between the ladder and adiabatic variants is internal consistency, not independent physical evidence. A measured cold-end sensitivity, or an independently validated higher-fidelity model, remains the single most valuable addition to this study.
3. **Model-form uncertainty is named, not sampled.** The UQ covers parameters; the decoupled-ladder structure itself (post-processed friction, no finite-rate exchangers, no shuttle or hysteresis terms) is a further uncertainty the probability statements do not include.
4. **PbTe sub-500 K properties** are extrapolated. Section 5.2 reports responses to selected extended-table scenarios, not a physical or statistical error bound.
5. **Surrogate limits.** Regressor maximum errors reach 1.48 kW (A+B), and classifier accuracy inside the feasibility boundary band is 0.45–0.68; the pipeline mitigates both (conservative 0.9 threshold, full-fidelity re-verification of every reported design), but unexplored regions of the design box are not certified by the surrogates.
6. **Practical debits not modelled:** exhaust backpressure from the bottoming exchanger, module cost and manifolding, contact-resistance ageing, and part-load behaviour.

## 7. Conclusions

1. On the specified finite source, continuous-bank exhaust bottoming adds 5.69 kW before auxiliaries; an energy-conserving integer-bank scenario gives 5.06 kW. Benefits are conditional on the cooling, material and interface assumptions.
2. Cold-end insertion is negative at the nominal reference and regime-map points. Correctly paired uncertainty tests find 0/22, 0/28, 0/44 positive jointly feasible gains for water/mild-air/hot-air cooling, respectively. Finite-sample upper bounds and rejected source-infeasible draws are reported rather than claiming zero physical probability.
3. The model-derived cold-end sensitivity and a loaded-device screening criterion explain the nominal placement ranking, but neither is independently validated by the present internal checks.
4. The best found full-fidelity totals are 12.58 kW for A and 12.19 kW for equipped A+B. Global optimality is not established; the reported front covers the evaluated candidate union.
5. Code, raw draws, per-configuration feasibility records, numerical tests and candidate-reproduction scripts are supplied publicly [14]. Independent physical evidence for the cold-end response remains the most valuable next validation step.

## Declarations

**Funding:** This research received no external funding.
**Competing interests:** The authors declare no competing interests.
**Data and code availability:** Model code, the 300-design dataset, the audit and reproduction scripts and the assertion test suite are deposited in a public repository: https://github.com/MohamedO6/stirling-teg-simulation
**Author contributions (CRediT):** Mohamed Tamer Mohamed and Mohamed Awad Nabieh: Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Writing – original draft, Writing – review & editing. The authors contributed jointly to these activities.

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

*Independent computational revision, 2026-12-04. See AUDIT.md and NOTES.md for scope and reproducibility.*
