# When does a thermoelectric cascade pay? A feasibility-coupled, uncertainty-quantified simulation study of Stirling–thermoelectric waste-heat recovery

Mohamed Tamer Mohamed ^a,\*^, Mohamed Awad Nabieh ^b^

^a^ Communications and Information Engineering Program, Zewail City of Science and Technology, Giza, Egypt
^b^ Department of Electronics and Communications Engineering, Egypt-Japan University of Science and Technology (E-JUST), New Borg El Arab City, Alexandria, Egypt
\* Corresponding author: s-mohamed.tamer@zewailcity.edu.eg

---

## Abstract

Thermoelectric placement in a Stirling waste-heat system trades electrical harvest against the thermal penalty imposed on the engine. We compare exhaust bottoming (A), cold-end insertion (B), and their combination using a five-cell adiabatic engine model, a decoupled loss ladder, finite-source constraints and mean-temperature thermoelectric devices checked against a boundary-value formulation. At the published GPU-3 operating point, the model predicts 5.23 kW indicated at 32.5% efficiency, versus 3.958 kW indicated and 35%; this discrepancy limits quantitative physical claims. On a 1100 K source (150 W/K; heater conductance 300 W/K), continuous-bank exhaust bottoming adds 5.69 kW before auxiliaries. The reference accounting total rises from 4.70 to 10.39 kW. An energy-conserving integer-bank scenario adds 5.06 kW. Cold-end insertion reduces nominal output. Across 60 paired uncertainty attempts per cooling scenario, 0/22, 0/28, 0/44 jointly feasible comparisons show positive gains; the one-sided 95% upper probability bounds are 12.7%, 10.1% and 6.6%, conditional on feasibility and the assumed distributions. Full-model candidate checks find best equipped accounting totals of 12.47 kW for A and 12.36 kW for A+B. A screening identity separates delivered TEG harvest from the engine's cold-end penalty. Exhaust placement is favoured in the evaluated scenarios, subject to illustrative material data, cooling assumptions, finite search coverage and absent independent validation of the coupled response.

**Keywords:** Stirling engine; thermoelectric generator; waste-heat recovery; GPU-3; feasibility coupling; uncertainty quantification

---

## 1. Introduction

Stirling engines and thermoelectric generators (TEGs) can recover energy from different parts of a thermal system; TEG applications are reviewed in [5]. Prior work includes thermoelectric recovery on a redesigned Stirling heater in an engine-exhaust system [2], solar CPV/Stirling/TEG integration [3], and TEG-assisted temperature management of a dish-Stirling cavity [4]. These arrangements have different source, sink and heat-transfer boundaries. A gain in one arrangement therefore does not establish that insertion into an engine's rejection path will improve output. Our earlier student project [1] motivated the question; it does not provide validation data for the present simulations.

This study compares exhaust bottoming, cold-end insertion and their combination under an explicit finite-source constraint. BASE and the inserted configuration share the same rejection exchanger; exhaust bottoming is assigned a separate coolant loop whose burden is reported. The objective is to expose the balance between TEG harvest and engine penalty, retain each configuration's own feasibility status, and quantify sensitivity to stated assumptions. The contribution is a reproducible conditional comparison and an auditable implementation, rather than a new optimisation algorithm or a universally valid placement rule. The screening relation is an accounting identity with a local derivative approximation; its predictive usefulness requires independent information about the engine response.

## 2. Models and methods

### 2.1 Stirling engine

A five-cell ideal-gas model follows the adiabatic formulation associated with Urieli and Berchowitz [6]. Compression and expansion spaces are adiabatic; heater and cooler cells are isothermal; the regenerator is represented by a log-mean temperature. The implementation uses sinusoidal volume variations with a 120° phase angle. This is a GPU-3-class approximation: the actual GPU-3 has non-sinusoidal rhombic-drive motion [6]. Mean pressure is imposed by a mid-run mass rescaling, not by fitting measured output. RK4 integrates the cell states; the final-cycle periodic residual is retained. Periodic quadrature includes the closing interval of every work and loss integral.

The decoupled loss ladder subtracts hydraulic dissipation from cycle work. Heater and cooler tube losses use Darcy correlations; the regenerator uses the signed Ergun form [9], Δp/L = 150μ(1−ε)²u/(ε³d_w²) + 1.75(1−ε)ρu|u|/(ε³d_w). The adopted area of 24.06 cm² is interpreted as the superficial-velocity reference. Its exact source/convention has not been independently established; it is not certified as the GPU-3 gross flow area. The oscillating-flow application is a further correlation assumption. Sign symmetry and non-negative dissipation are implementation checks, not validation of the correlation.

Heater duty is approximated by the adiabatic expansion work plus regenerator ineffectiveness and housing conduction. Conduction is a rate C_cond(T_h−T_k), with the inherited estimate C_cond=0.4178 W/K (about 6.9 J/cycle at 41.72 Hz and ΔT=689 K), divided by frequency for per-cycle bookkeeping. Regenerator effectiveness defaults to 0.95. Neither is fitted to measured power. Rejection is defined by Q_k=Q_h−W; its exact energy identity is therefore an accounting construction and does not independently validate the predicted heater duty.

**Table 1.** Inputs used in the GPU-3-class approximation (nominal geometry associated with [6–8]; exact code values listed).

| Quantity | Value |
|---|---|
| Swept volumes, compression / expansion | 114.13 / 120.82 cm³ |
| Dead volumes, compression / expansion / cooler / heater / regenerator | 28.68 / 30.52 / 13.18 / 70.28 / 50.55 cm³ |
| Heater | 40 tubes, 3.02 mm i.d., 245.3 mm flow length |
| Cooler | 312 tubes, 1.08 mm i.d., 46.1 mm flow length |
| Regenerator | porosity 0.697, 40 μm wire, 22.6 mm length |
| Adopted regenerator velocity-reference area | 24.06 cm²; convention/provenance unresolved |
| Helium | R=2077 J/(kg K), γ=1.66 |
| Comparison point | 977/288 K, 4.13 MPa, 41.72 Hz |

### 2.2 Thermoelectric device

The production model uses one-dimensional mean-temperature module equations: V_oc=Nα(T_m)(T_h−T_c), R=2Nρ(T_m)Lr_f/A, K=2Nk(T_m)Ak_f/L, I=V_oc/[R(1+m)], P=I²Rm and Q_h=NαIT_h+K(T_h−T_c)−I²R/2, where m is the load-resistance ratio and T_m=(T_h+T_c)/2. Matched electrical load m=1 is assumed throughout. Each module has 127 couples. Bi₂Te₃ legs are 1.4×1.4×1.2 mm and PbTe legs 2×2×2 mm; r_f=1.15 and k_f=1.05 are phenomenological contact/bypass allowances.

The complete property arrays are supplied in teg.py and the repository's MODEL_INPUTS.md: Bi₂Te₃ at 300, 350, 400, 450, 500 and 550 K; PbTe at 500, 600, 700, 800 and 850 K. They are illustrative material-class inputs. Although their scale is motivated by thermoelectric references [10,11], no page/table or measured specimen has been established for these exact arrays. They must not be read as validated commercial-module data. Properties are interpolated linearly and clamped beyond table endpoints; the sub-500 K PbTe assumption is varied in Section 5.2.

A separate numerical formulation uses a shared temperature profile for symmetric p/n legs, α_p=α/2 and α_n=−α/2, and solves d/dx(k dT/dx)+ρJ²−T[d(α/2)/dT]J dT/dx=0 by finite volumes and Picard iteration. Contact Joule heat is partitioned equally between boundaries; thermal bypass is a passive parallel heat path. Hot and cold fluxes are evaluated separately with second-order boundary gradients. This BVP shares the same assumed property data and is an internal formulation check, not independent physical evidence. System array solves enforce 550 K and 850 K hot-junction caps for Bi₂Te₃ and PbTe respectively and reject unbracketed heat loads.

### 2.3 System coupling and configurations

The source stream enters at T_src=1100 K with heat-capacity rate C_s=150 W/K. Available heater conductance is UA_H=300 W/K. For an engine heat duty Q_h, the stream outlet is T_out=T_src−Q_h/C_s and UA_req=Q_h/LMTD, using temperature differences T_src−T_h and T_out−T_h. Each configuration must satisfy UA_req≤UA_H with a positive outlet approach. The reference and uncertainty calculations fix T_h=981 K; the search treats T_h as a constrained variable. Partial use of available heater conductance is assumed. The supplied coupled-temperature solver is not the driver of these fixed-temperature results.

BASE rejects through a cold exchanger with interface allowance 4 K. Cooling cases are water (ambient 300 K, UA_C=950 W/K), mild air (305 K, 475 W/K) and hot air (315 K, 300 W/K). Configuration B inserts a Bi₂Te₃ array and its added interface drop. Its cold exchanger receives Q_k−P_gross. The 0.95 electrical conditioning factor is applied after generation; conditioner heat is outside this rejection circuit. Coupling iterates to a cold-end update below 0.01 K; failed convergence or a material-cap violation makes B infeasible. N_B is truncated to an integer; values below one recover the exact bypass state. The continuous LHS almost never samples the exact zero boundary, so explicit bypass controls are added to candidate verification. The engine-penalty decomposition is algebraic, not a separately solved passive-block circuit.

Configuration A extracts heat from the post-heater source toward the chosen stack temperature in 20 K slices. Module hot junctions use each slice's log-mean stream temperature minus a 12 K approach, subject to material caps. PbTe is selected for an uncapped hot-junction target of at least 560 K and Bi₂Te₃ otherwise. Each slice is sized to absorb its allocated heat. A separate idealised coolant loop fixes A's cold junction at ambient+10 K. A+B applies this bottoming calculation after the B engine state. Integer bank rounding is re-solved to conserve source heat (Section 5.3).

The main total is W_account=W_indicated,net+P_TEG,delivered. It is a mixed mechanical/electrical accounting measure, not net plant electrical output. Illustrative delivered output applies assumed drive and generator efficiencies of 0.80 and 0.95 to the engine term only. Auxiliary-adjusted examples subtract stated pumping assumptions. Engine efficiency is W_indicated,net/Q_h; the A+B search objective η_ext is W_account/[C_s(T_src−T_stack)], the heat extracted across heater and bottoming.

### 2.4 Dataset, surrogates and optimisation

A 300-point Latin-hypercube design (seed 123) spans T_h ∈ [880, 1020] K, p_mean ∈ [2.8, 6.9] MPa, f ∈ [25, 55] Hz, N_B ∈ [0, 800], ΔT_int ∈ [2, 12] K and T_stack ∈ [400, 520] K under water cooling. All 300 BASE/A states are retained, including cases where the inserted B array is infeasible: 186 designs are base-feasible and 201 are B-feasible; 16 B states fail the array/coupling constraints. This prevents a failed B array from deleting a valid engine-alone result. Reduced-fidelity evaluations use 360 steps and 14 cycles; reported candidate checks use 720 steps and 30 cycles.

Gradient-boosting regressors and feasibility classifiers guide per-configuration searches and three seeded NSGA-II searches [15] on distinct objectives, W_A+B and η_ext,A+B. The implementation uses scikit-learn [16] and pymoo [17]. Five-fold cross-validation shuffles with seed 0; fitted estimators use random_state=0 and the recorded library defaults. A 120,000-point random candidate pool uses seed 7. NSGA-II uses population 120, 60 generations and seeds 1/2/3. The BASE classifier filters BASE/A candidates, and the B classifier filters B/A+B; probability ≥0.9 is a search filter, not proof of feasibility.

The full-fidelity verification pool combines selected search candidates, sampled winners, their 400 K stack-bound variants, 800-module variants and exact bypass controls. Each configuration is checked against its own source and array constraints. BASE/A candidates remain eligible when B is infeasible. The resulting front is the non-dominated set of evaluated equipped designs; global optimality is not claimed. Best found power is compared with the finite sampled pool at the same model fidelity where appropriate. A separate direct-DE script is supplied as an optional baseline; no unexecuted DE result is attributed to this run.

### 2.5 Uncertainty, sensitivity and testing

Paired Monte Carlo uses 60 attempted draws per cooling scenario with identical engine and cooling parameters applied to BASE and B: regenerator effectiveness U[0.90, 0.98], dissipation multiplier U[0.80, 1.25], TEG contact factor U[1.05, 1.30], thermal-bypass factor U[1.00, 1.15], and cooling UA multiplier U[0.90, 1.10] (seed 2026). These are fixed-operating-point tests at T_h=981 K, p=4.13 MPa and f=41.72 Hz, not re-optimised designs. Gain statistics include only draws in which both configurations satisfy UA_req ≤300 W/K and the B array converges. Counts for each individual configuration and every attempted draw are retained in uq2_results.json. The probability statements therefore concern the assumed input distribution conditional on joint feasibility; infeasible draws are neither successful recovery cases nor evidence of a negative gain. First-30-attempt summaries provide a limited sampling-stability check, not proof of tail convergence.

Sobol analysis uses SALib [18] with 1,024 base Saltelli samples (8,192 surrogate evaluations) on T_h ∈ [880, 920] K, p ∈ [2.8, 6.5] MPa, f ∈ [25, 55] Hz, N_B ∈ [0, 800], ΔT_int ∈ [2, 12] K, T_stack ∈ [400, 520] K. All samples are retained to preserve sampling structure. Predictions outside the classifier's feasible region are explicitly tested with ×0.5/×1.5 output perturbations; these are sensitivity scenarios, not bounds on extrapolation error. The plotted 95% bootstrap confidence intervals use 100 resamples and seed 2026. The assertion suite covers pressure-loss reversal, rate-form conduction, energy identities, device convergence/Carnot/mesh checks, invalid heat loads, paired parameter propagation, exact bypass, and source-conserving integer bank sizing. Supported dependency ranges are specified in requirements.txt; requirements-audit-lock.txt records the exact independent-audit environment.

## 3. Benchmark and numerical verification

### 3.1 Engine: GPU-3 benchmark

At the published operating point, the revised periodic integration gives 7751 W and 62.98% for the sinusoidal adiabatic core. Changing 720 steps/30 cycles to 2,880 steps/60 cycles changes this ideal-core power by 0.0002 W. This is local numerical refinement, not a guarantee across the search domain. The 720-step final-cycle state residual is 2.7e-15, and the charge is 1.1376 g. Historical adiabatic results using other motion assumptions are contextual comparisons, not exact-solution targets for this implementation.

The loss ladder gives 5233 W indicated at 32.51%, compared with **3,958 W indicated and 35%** in Urieli's GPU-3 case study [6]. The like-basis power discrepancy is +32.2%; model efficiency differs by -2.49 percentage points. Mechanical-efficiency rescaling is not used to claim agreement on this indicated basis. NASA's high-power report [12] covers different test conditions and discusses several indicated-power determinations; it is not a substitute calibration for this comparison.

Predicted heater duty is 16.10 kW, whereas 3.958/0.35 implies 11.31 kW if the efficiency uses the same heater-input basis. This discrepancy, the sinusoidal approximation and the unresolved regenerator-area convention limit quantitative transfer to hardware. Changing assumed regenerator effectiveness from 0.90 to 0.95 to 0.97 gives 26.7/32.5/35.6% at unchanged indicated power; overlap with one measured efficiency is sensitivity, not calibration or validation. No multi-condition experimental validation is claimed.

### 3.2 TEG device

Constant-property tests reproduce analytical matched-load power and maximum-efficiency relations. A separate constant-property BVP test checks both hot-side heat and power with contact and bypass factors enabled. At the three tabulated variable-property conditions, the largest absolute BVP energy residual at 80 slices is 1.19e-04 relative to hot-side heat. Mesh results at 40/80/160/320 slices are saved in numerical_review_results.json; a converged iteration flag alone is not an error bound.

| Material | Junctions (K) | Mean-temperature power (W) | BVP power, 80 slices (W) | BVP versus mean (%) |
|---|---|---|---|---|
| bi2te3 | 500/300 | 14.288 | 13.540 | -5.24 |
| bi2te3 | 450/310 | 7.222 | 7.081 | -1.96 |
| pbte | 800/500 | 22.805 | 22.174 | -2.77 |

The formulations share assumed properties, geometry and symmetric-leg assumptions. Their agreement checks implementation and averaging sensitivity; it does not validate material provenance or module performance experimentally. No stack-wide BVP correction is inferred from three module cases.

**Table 2.** Same-basis engine comparison at 977/288 K, 4.13 MPa and 41.72 Hz.

| Quantity | Indicated power (W) | Thermal efficiency (%) |
|---|---|---|
| Sinusoidal adiabatic core | 7751 | 62.98 |
| Decoupled loss ladder | 5233 | 32.51 |
| Published experiment [6] | 3,958 | 35.0 |

![Figure 1](step2_ladder.png)
*Figure 1. Engine comparison on an indicated-power basis. No mechanical-efficiency rescaling is used to claim agreement.*

## 4. System results

### 4.1 Reference point

At the nominal reference point (p_mean=4.13 MPa, f=41.72 Hz, water cooling, T_h≈981 K), the reduced-fidelity BASE state has T_k=315.2 K and heater duty 15.31 kW. Continuous-bank sizing gives 229.53 module-equivalents for A; this is not a buildable integer array. Integer sizing is reported separately in Section 5.3. All totals below sum indicated-net engine output and conditioned TEG output; they are accounting totals before cooling auxiliaries, not fully net plant electrical power.

**Table 3.** Nominal reference (reduced fidelity, continuous bottoming banks).

| Configuration | Engine (kW) | TEG delivered (kW) | Accounting total (kW) | vs BASE |
|---|---|---|---|---|
| BASE | 4.70 | — | 4.70 | — |
| A | 4.70 | 5.69 | 10.39 | +121% |
| B (N=800) | 4.31 | 0.06 | 4.38 | -7% |
| A+B (B at N=800) | 4.31 | 5.82 | 10.13 | +116% |

### 4.2 Regime map and uncertainty for configuration B

The nominal B gain is negative at all nine evaluated cooling/array combinations (Figure 2). Paired comparisons apply identical engine and cooling parameters to both branches, with finite-source feasibility checked separately for each. Conditional gain statistics are:

| Cooling | BASE feasible | B feasible | Jointly feasible | Median gain (W) | 90% empirical interval (W) | Positive gains | One-sided 95% upper probability |
|---|---|---|---|---|---|---|---|
| Water | 22/60 | 30/60 | 22/60 | -314 | [-328, -299] | 0/22 | 12.7% |
| Mild air | 28/60 | 42/60 | 28/60 | -298 | [-314, -286] | 0/28 | 10.1% |
| Hot air | 44/60 | 56/60 | 44/60 | -277 | [-298, -266] | 0/44 | 6.6% |

The last column is a binomial upper confidence bound conditional on the jointly feasible subset and the assumed parameter distribution; observing no positives does not establish a zero physical probability. The first-30-attempt medians differ from the full-run medians by about 1 W or less. This checks the central estimate only; sample sizes are insufficient to establish a universal no-gain claim or a precise rare-event probability. No model-form uncertainty is included.

### 4.3 Delivered basis and source-capacity context

With drive efficiency 0.80 and generator efficiency 0.95, BASE electrical output is 3.57 kW and A electrical output is 9.26 kW before A's cooling demand. The gross electrical increase is 159%; the 121% accounting increase uses a different, explicitly stated denominator. At N=800, rescaling only engine output over an illustrative assumed drive-efficiency interval 0.69–0.84 gives a B delivered gain between -0.248 and -0.192 kW at this reference point. Other operating points were not re-ranked on a delivered-electrical basis. Source-capacity percentages from superseded models are not carried forward as current quantitative results; A's benefit remains conditional on the specified 150 W/K source.

### 4.4 Optimisation

Five-fold cross-validation gives BASE: R² 0.977, RMSE 186 W; A: R² 0.964, RMSE 197 W; B: R² 0.939, RMSE 285 W; A+B: R² 0.923, RMSE 282 W. The base/B classifier accuracies are 0.903/0.930; accuracy inside the 0.3–0.7 boundary band is 0.65/0.61. Full confusion matrices and errors are recorded in ai_layer3_results.json. These models guide candidate selection only.

The final union contains 48 full-fidelity evaluations, of which 28 are base-feasible and 42 are B-feasible. Sampled winners and monotone stack-temperature-bound variants are included alongside search-selected candidates. Reported B/A+B rows require an equipped array; exact bypass controls are evaluated separately.

**Table 4.** Best found designs in the evaluated candidate union (full fidelity).

| Config | Best total (kW) | T_h (K) | p (MPa) | f (Hz) | N_B | ΔT_int (K) | T_stack (K) |
|---|---|---|---|---|---|---|---|
| BASE | 7.21 | 907.7 | 6.522 | 45.91 | — | — | — |
| A | 12.47 | 941.1 | 6.679 | 32.81 | — | — | 400.0 |
| B | 6.96 | 946.1 | 6.818 | 35.27 | 800 | 2.02 | — |
| A+B | 12.36 | 946.1 | 6.818 | 35.27 | 800 | 2.02 | 400.0 |

The best found A total exceeds the best found BASE total by 5.27 kW. The best equipped B total differs from BASE by -0.25 kW, and the best found A+B total differs from A by -0.11 kW. These compare finite-search winners at different settings; the matched reference comparisons of Section 4.1 isolate insertion effects at one operating point. The evaluated equipped A+B Pareto front has 3 non-dominated designs spanning 11.86–12.36 kW and 11.77–12.63% extracted-heat efficiency. It is a front of evaluated designs, not a certificate of global optimality.

### 4.5 Sensitivity

Within the stated sampling box, pressure has S1/ST=0.56/0.61 and array size has 0.22/0.27; frequency and stack temperature are smaller in the central surrogate analysis. The classifier labels 5.8% of samples infeasible. Perturbing those predictions by ×0.5/×1.5 shifts individual first-order indices by up to 0.42 and total-order indices by up to 0.42, and can reverse the order of pressure and array size. These are substantial extrapolation effects. The indices describe this surrogate and chosen box; they do not establish precise variance shares on an independently verified feasible domain.

![Figure 2](step4_v2.png)
*Figure 2. Nominal accounting totals and B gains at fixed T_h=981 K; BASE/B share a rejection exchanger and A uses a separate coolant loop; source: reference_results.json.*

![Figure 3](step5_v3.png)
*Figure 3. Full-fidelity front of evaluated equipped A+B designs and surrogate Sobol indices; sources: ai_layer3_results.json and sobol3_results.json.*

## 5. Discussion

### 5.1 Harvest–penalty accounting and local screening

At fixed hot-end temperature, pressure and frequency, the accounting gain is ΔW = P_del + W_eng(T_k,B) − W_eng(T_k,BASE). For a positive cold-end rise δT_k, define the model's average sensitivity over that interval as D_bar = [W_eng(T_k,BASE) − W_eng(T_k,B)]/δT_k. The exact accounting sign condition is then P_del/δT_k > D_bar. A local approximation replaces D_bar with −∂W/∂T_k; it is useful for screening, but does not supply an independent prediction of the coupled cold-end rise.

At the water-cooled reference with 800 modules, δT_k=20.05 K, P_del=61.12 W and the engine penalty is 386.89 W. Thus the delivered harvest per kelvin is 3.05 W/K, below the interval-average engine penalty of 19.29 W/K. Their difference reproduces the -325.77 W accounting loss. A separate model-derived secant over 288–330 K at T_h=977 K is -20.18 W/K. It is a finite-interval estimate, not an independently measured local derivative or a universal constant.

Writing Q_h,TEG = K_eff ΔT_TEG and P_del = η_del Q_h,TEG gives the equivalent condition η_del K_eff (ΔT_TEG/δT_k) > D_bar. K_eff is the loaded-device effective conductance, not simply the open-circuit material conductance; ΔT_TEG and the engine's incremental δT_k are different temperatures. Module count, contact drops and exchanger feedback change these quantities together. The evaluated negative gains therefore do not establish a size-independent impossibility theorem. On the accounting basis used here, exhaust bottoming avoids this direct cold-end penalty; its practical benefit still depends on cooling, backpressure and other auxiliaries. On a delivered-electrical basis, the engine term must additionally include drive and generator efficiencies.

### 5.2 Property-data uncertainty in the bottoming model

The PbTe property table spans 500–850 K; temperatures below 500 K therefore require an extrapolation assumption. The production model clamps to the endpoint values. The following are executed sensitivity scenarios, not calibrated uncertainty bounds.

The 40/20/10/5 K stream discretisations give 5.564/5.689/5.627/5.658 kW. This is observed discretisation sensitivity, not proof of mesh-independent physical accuracy.

For low-temperature sensitivity, the table is explicitly extended to 300 K before changing its values. Linear extrapolation uses the 500–600 K slope. The illustrative stress scales Seebeck coefficient by 0.8, resistivity by 1.3 and conductivity by 1.2 through 475 K, then returns continuously to the original 500 K entries.

| Treatment | Stack delivered power (kW) | PbTe module BVP power at 700/350 K (W) |
|---|---|---|
| clamp | 5.689 | 32.081 |
| linear | 5.670 | 32.439 |
| stress | 5.303 | 24.865 |

All cases, including applied properties and solver residuals, are stored in property_treatments_results.json. These assumptions are not independent measurements; missing sub-500 K properties remain an unresolved physical uncertainty.

### 5.3 Practical balance for configuration A

The continuous-bank estimate of 5.69 kW is conditioned electrical generation before auxiliaries. It uses 229.53 module-equivalents. Rounding each bank upward while solving its hot junction again to preserve the available stream heat gives 245 modules and 5.06 kW; simply rounding the counts at unchanged junction temperatures would violate the source balance. The integer result is a specific sizing scenario, not a complete exchanger design.

The stack rejects approximately 79 kW. An assumed 10 K mean rejection approach corresponds to an effective conductance of about 7.9 kW/K; a separately assumed 10 K water warm-up requires about 1.9 kg/s. Using the hydraulic-power relation [13], with assumed circuit losses of 50–200 kPa and assumed pump–motor efficiencies 0.55–0.70, pumping demand is 0.14–0.69 kW. The continuous-bank contribution would therefore be 5.00–5.55 kW after pumping, whereas the integer-bank sizing scenario gives 4.37–4.92 kW. Both exclude exhaust backpressure and a detailed cooling-loop design. Gross accounting percentages and these conditional auxiliary-adjusted gains must not be interpreted as measured net plant performance.

### 5.4 Novelty

The related exhaust-heater [2], solar hybrid [3] and cavity-temperature-control [4] studies use different thermal arrangements. The present contribution is a reproducible placement comparison with explicit source feasibility, matched BASE/B cooling, separate accounting of the bottoming loop, and declared uncertainty assumptions. The derivative screening relation is an accounting decomposition, not a new physical law. Gradient boosting, NSGA-II and Sobol analysis are established methods used here for candidate selection and sensitivity. This study does not establish exhaustive priority over all prior integration studies or a universally optimal placement. Its transfer beyond the evaluated cases depends on resolving the physical limitations below.

## 6. Limitations

1. **Limited physical agreement.** The engine overpredicts the single indicated-power benchmark. Actual rhombic kinematics, finite-rate exchanger behaviour, shuttle loss, gas-spring hysteresis and a coupled pressure field are absent. Numerical convergence does not remove these model-form errors.
2. **No independent cold-end-response validation.** The derivative and insertion penalty come from the same model. A measured response or independently validated higher-fidelity comparison is the strongest next physical test.
3. **Unverified numerical property provenance.** The exact thermoelectric arrays are illustrative, with no identified specimen or page/table traceability. Sub-500 K PbTe extrapolation adds another uncertainty; selected perturbations do not bound it. The inherited regenerator velocity-reference area/convention also needs source reconciliation.
4. **Conditional uncertainty.** Uniform input ranges are assumptions, not measured distributions. Only jointly feasible draws enter gain statistics. The small feasible samples, fixed hot-end setting and unsampled model-form uncertainty preclude a universal probability statement.
5. **Finite search and surrogate error.** Classifier errors and selected candidate coverage limit the search. Re-evaluation confirms the reported points, not unvisited regions or global optimality. Main totals mix indicated engine work and conditioned TEG electricity and are not delivered-electrical optima.
6. **Incomplete installed-system design.** Bottoming uses a separate prescribed-temperature coolant loop and continuous sizing for the main comparison. Pumping estimates are scenarios; exhaust backpressure, detailed exchanger area, module cost, interfaces, ageing and part-load behaviour are unresolved. No measured plant gain is claimed.

## 7. Conclusions

1. On the specified finite source, continuous-bank exhaust bottoming adds 5.69 kW before auxiliaries; an energy-conserving integer-bank scenario gives 5.06 kW. Benefits are conditional on the cooling, material and interface assumptions.
2. Cold-end insertion is negative at the nominal reference and regime-map points. Correctly paired uncertainty tests find 0/22, 0/28, 0/44 positive jointly feasible gains for water/mild-air/hot-air cooling, respectively. Finite-sample upper bounds and rejected source-infeasible draws are reported rather than claiming zero physical probability.
3. The model-derived cold-end sensitivity and a loaded-device screening criterion explain the nominal placement ranking, but neither is independently validated by the present internal checks.
4. The best found full-fidelity totals are 12.47 kW for A and 12.36 kW for equipped A+B. Global optimality is not established; the reported front covers the evaluated candidate union.
5. Code, raw draws, per-configuration feasibility records, numerical tests and candidate-reproduction scripts are supplied publicly [14]. Independent physical evidence for the cold-end response remains the most valuable next validation step.

## Declarations

**Funding:** This research received no external funding.
**Competing interests:** The authors declare no competing interests.
**Data and code availability:** Model code, the 300-design dataset, the audit and reproduction scripts and the assertion test suite are deposited in a public repository: https://github.com/MohamedO6/stirling-teg-simulation
**Author contributions (CRediT):** Mohamed Tamer Mohamed and Mohamed Awad Nabieh: Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Writing – original draft, Writing – review & editing. The authors contributed jointly to these activities.

## References

[1] M.T. Mohamed, M.A. Nabieh, Enhancing Stirling Engine Efficiency Through Integration with Thermoelectric Generators, Sharkya STEM School project report, 2024.

[2] S. Hasanpour Omam, Exhaust waste energy recovery using Otto-ATEG-Stirling engine combined cycle, Appl. Therm. Eng. 183 (2021) 116210. [Source](https://doi.org/10.1016/j.applthermaleng.2020.116210)

[3] A. Mohammadnia, B.M. Ziapour, Investigation effect of a spectral beam splitter on performance of a hybrid CPV/Stirling/TEG solar power system, Appl. Therm. Eng. 180 (2020) 115799. [Source](https://doi.org/10.1016/j.applthermaleng.2020.115799)

[4] A. Mohammadnia, B.M. Ziapour, F. Sedaghati, L. Rosendahl, A. Rezania, Utilizing thermoelectric generator as cavity temperature controller for temperature management in dish-Stirling engine, Appl. Therm. Eng. 165 (2020) 114568. [Source](https://doi.org/10.1016/j.applthermaleng.2019.114568)

[5] D. Champier, Thermoelectric generators: a review of applications, Energy Convers. Manag. 140 (2017) 167–181.

[6] I. Urieli, D.M. Berchowitz, Stirling Cycle Engine Analysis, Adam Hilger, 1984. Case study—The General Motors GPU-3 engine, pp. 35–39. [Source](https://people.ohio.edu/urieli/stirling/engines/Rhombic-GPU-3.pdf)

[7] W.R. Martini, Stirling Engine Design Manual, NASA CR-168088, 2nd ed., 1983. [Source](https://ntrs.nasa.gov/citations/19830022057)

[8] M. Babaelahi, H. Sayyaadi, A new thermal model based on polytropic numerical simulation of Stirling engines, Appl. Energy 141 (2015) 143–159 (GPU-3 parameter set and test data as compiled therein). [Source](https://doi.org/10.1016/j.apenergy.2014.12.033)

[9] S. Ergun, Fluid flow through packed columns, Chem. Eng. Prog. 48 (1952) 89–94.

[10] D.M. Rowe (ed.), CRC Handbook of Thermoelectrics, CRC Press, 1995 (general theory and material context; exact arrays used here are illustrative).

[11] H.J. Goldsmid, Introduction to Thermoelectricity, Springer, 2010.

[12] L.G. Thieme, High-Power Baseline and Motoring Test Results for the GPU-3 Stirling Engine, NASA TM-82646, 1981. [Source](https://ntrs.nasa.gov/citations/19810023544)

[13] U.S. Department of Energy, Improving Pumping System Performance: A Sourcebook for Industry, 2nd ed., 2006. [Source](https://www.energy.gov/sites/default/files/2014/05/f16/pump.pdf)

[14] M.T. Mohamed, M.A. Nabieh, Stirling–TEG simulation study: code, data and reproduction package, GitHub repository, 2026. [Source](https://github.com/MohamedO6/stirling-teg-simulation)

[15] K. Deb, A. Pratap, S. Agarwal, T. Meyarivan, A fast and elitist multiobjective genetic algorithm: NSGA-II, IEEE Trans. Evol. Comput. 6(2) (2002) 182–197. [Source](https://doi.org/10.1109/4235.996017)

[16] F. Pedregosa et al., Scikit-learn: Machine Learning in Python, J. Mach. Learn. Res. 12 (2011) 2825–2830. [Source](https://jmlr.org/papers/v12/pedregosa11a.html)

[17] J. Blank, K. Deb, pymoo: Multi-Objective Optimization in Python, IEEE Access 8 (2020) 89497–89509. [Source](https://doi.org/10.1109/ACCESS.2020.2990567)

[18] J. Herman, W. Usher, SALib: An open-source Python library for Sensitivity Analysis, J. Open Source Softw. 2(9) (2017) 97. [Source](https://doi.org/10.21105/joss.00097)

---

*Independent computational revision, 2026-12-04. See AUDIT.md and NOTES.md for scope and reproducibility.*
