"""Synchronise numerical sections with the executable evidence, without inventing data."""
import json
import re
from pathlib import Path


def section(text, heading, next_heading, body):
    pattern = r'(?ms)^'+re.escape(heading)+r'\n.*?(?=^'+re.escape(next_heading)+r'\n)'
    text,count=re.subn(pattern,lambda _:heading+'\n\n'+body.strip()+'\n\n',text)
    if count!=1: raise ValueError(f'expected one section: {heading}, found {count}')
    return text


def main():
    R=json.loads(Path('ai_layer3_results.json').read_text(encoding="utf-8"))
    if 'verification' not in R: raise RuntimeError('run full candidate-union verification first')
    U=json.loads(Path('uq2_results.json').read_text(encoding="utf-8"))['scenarios']
    S=json.loads(Path('sobol3_results.json').read_text(encoding="utf-8"))
    D=json.loads(Path('dataset3_audit.json').read_text(encoding="utf-8"))
    F=json.loads(Path('reference_results.json').read_text(encoding="utf-8"))
    P=json.loads(Path('property_treatments_results.json').read_text(encoding="utf-8"))
    N=json.loads(Path('numerical_review_results.json').read_text(encoding='utf-8'))
    engine=N['loss_benchmark']; core=N['core'][1]
    w=F['scenarios']['water']; base=w['BASE_W']; pa=w['A_TEG_W']; b=w['arrays']['800']
    best=R['best']; front=R['front']; verify=R['verification']
    contributions='Mohamed Tamer Mohamed and Mohamed Awad Nabieh: Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Writing – original draft, Writing – review & editing. The authors contributed jointly to these activities.'
    probability=', '.join(f"{U[n]['positive']}/{U[n]['n']}" for n in ['water','airmild','airhot'])
    upper=[100*U[n]['upper_95_probability_positive'] for n in ['water','airmild','airhot']]
    medians=[U[n]['median_W'] for n in ['water','airmild','airhot']]
    abstract=f'''Thermoelectric placement in a Stirling waste-heat system trades electrical harvest against the thermal penalty imposed on the engine. We compare exhaust bottoming (A), cold-end insertion (B), and their combination using a five-cell adiabatic engine model, a decoupled loss ladder, finite-source constraints and mean-temperature thermoelectric devices checked against a boundary-value formulation. At the published GPU-3 operating point, the model predicts {engine['W_net']/1000:.2f} kW indicated at {100*engine['eta_eng']:.1f}% efficiency, versus 3.958 kW indicated and 35%; this discrepancy limits quantitative physical claims. On a 1100 K source (150 W/K; heater conductance 300 W/K), continuous-bank exhaust bottoming adds {pa/1000:.2f} kW before auxiliaries. The reference accounting total rises from {base/1000:.2f} to {w['A_W']/1000:.2f} kW. An energy-conserving integer-bank scenario adds {w['A_integer_TEG_W']/1000:.2f} kW. Cold-end insertion reduces nominal output. Across 60 paired uncertainty attempts per cooling scenario, {probability} jointly feasible comparisons show positive gains; the one-sided 95% upper probability bounds are {upper[0]:.1f}%, {upper[1]:.1f}% and {upper[2]:.1f}%, conditional on feasibility and the assumed distributions. Full-model candidate checks find best equipped accounting totals of {best['A'][1]/1000:.2f} kW for A and {best['A+B'][1]/1000:.2f} kW for A+B. A screening identity separates delivered TEG harvest from the engine's cold-end penalty. Exhaust placement is favoured in the evaluated scenarios, subject to illustrative material data, cooling assumptions, finite search coverage and absent independent validation of the coupled response.'''

    methods=f'''A 300-point Latin-hypercube design (seed 123) spans T_h ∈ [880, 1020] K, p_mean ∈ [2.8, 6.9] MPa, f ∈ [25, 55] Hz, N_B ∈ [0, 800], ΔT_int ∈ [2, 12] K and T_stack ∈ [400, 520] K under water cooling. All {D['base_evaluated']} BASE/A states are retained, including cases where the inserted B array is infeasible: {D['base_feasible']} designs are base-feasible and {D['B_feasible']} are B-feasible; {D['rows']-D['B_evaluated']} B states fail the array/coupling constraints. This prevents a failed B array from deleting a valid engine-alone result. Reduced-fidelity evaluations use 360 steps and 14 cycles; reported candidate checks use 720 steps and 30 cycles.

Gradient-boosting regressors and feasibility classifiers guide per-configuration searches and three seeded NSGA-II searches [15] on distinct objectives, W_A+B and η_ext,A+B. The implementation uses scikit-learn [16] and pymoo [17]. Five-fold cross-validation shuffles with seed 0; fitted estimators use random_state=0 and the recorded library defaults. A 120,000-point random candidate pool uses seed 7. NSGA-II uses population 120, 60 generations and seeds 1/2/3. The BASE classifier filters BASE/A candidates, and the B classifier filters B/A+B; probability ≥0.9 is a search filter, not proof of feasibility.

The full-fidelity verification pool combines selected search candidates, sampled winners, their 400 K stack-bound variants, 800-module variants and exact bypass controls. Each configuration is checked against its own source and array constraints. BASE/A candidates remain eligible when B is infeasible. The resulting front is the non-dominated set of evaluated equipped designs; global optimality is not claimed. Best found power is compared with the finite sampled pool at the same model fidelity where appropriate. A separate direct-DE script is supplied as an optional baseline; no unexecuted DE result is attributed to this run.'''
    uncertainty=f'''Paired Monte Carlo uses 60 attempted draws per cooling scenario with identical engine and cooling parameters applied to BASE and B: regenerator effectiveness U[0.90, 0.98], dissipation multiplier U[0.80, 1.25], TEG contact factor U[1.05, 1.30], thermal-bypass factor U[1.00, 1.15], and cooling UA multiplier U[0.90, 1.10] (seed 2026). These are fixed-operating-point tests at T_h=981 K, p=4.13 MPa and f=41.72 Hz, not re-optimised designs. Gain statistics include only draws in which both configurations satisfy UA_req ≤300 W/K and the B array converges. Counts for each individual configuration and every attempted draw are retained in uq2_results.json. The probability statements therefore concern the assumed input distribution conditional on joint feasibility; infeasible draws are neither successful recovery cases nor evidence of a negative gain. First-30-attempt summaries provide a limited sampling-stability check, not proof of tail convergence.

Sobol analysis uses 1,024 base Saltelli samples (8,192 surrogate evaluations) on T_h ∈ [880, 920] K, p ∈ [2.8, 6.5] MPa, f ∈ [25, 55] Hz, N_B ∈ [0, 800], ΔT_int ∈ [2, 12] K, T_stack ∈ [400, 520] K. All samples are retained to preserve sampling structure. Predictions outside the classifier's feasible region are explicitly tested with ×0.5/×1.5 output perturbations; these are sensitivity scenarios, not bounds on extrapolation error. Confidence-interval resampling uses seed 2026. The assertion suite covers pressure-loss reversal, rate-form conduction, energy identities, device convergence/Carnot/mesh checks, invalid heat loads, paired parameter propagation, exact bypass, and source-conserving integer bank sizing. Supported dependency ranges are specified in requirements.txt; requirements-audit-lock.txt records the exact independent-audit environment.'''
    ref=f'''At the nominal reference point (p_mean=4.13 MPa, f=41.72 Hz, water cooling, T_h≈981 K), the reduced-fidelity BASE state has T_k={w['BASE_Tk_K']:.1f} K and heater duty {w['heater_duty_W']/1000:.2f} kW. Continuous-bank sizing gives {w['module_count_continuous']:.2f} module-equivalents for A; this is not a buildable integer array. Integer sizing is reported separately in Section 5.3. All totals below sum indicated-net engine output and conditioned TEG output; they are accounting totals before cooling auxiliaries, not fully net plant electrical power.

**Table 3.** Nominal reference (reduced fidelity, continuous bottoming banks).

| Configuration | Engine (kW) | TEG delivered (kW) | Accounting total (kW) | vs BASE |
|---|---|---|---|---|
| BASE | {base/1000:.2f} | — | {base/1000:.2f} | — |
| A | {base/1000:.2f} | {pa/1000:.2f} | {w['A_W']/1000:.2f} | +{100*pa/base:.0f}% |
| B (N=800) | {b['engine_W']/1000:.2f} | {b['TEG_W']/1000:.2f} | {b['total_W']/1000:.2f} | {100*b['gain_W']/base:.0f}% |
| A+B (B at N=800) | {b['engine_W']/1000:.2f} | {(w['AB_W']-b['engine_W'])/1000:.2f} | {w['AB_W']/1000:.2f} | +{100*(w['AB_W']/base-1):.0f}% |'''
    rows=[]
    for name,label in [('water','Water'),('airmild','Mild air'),('airhot','Hot air')]:
        q=U[name]; bands=q['band90_W']
        rows.append(f"| {label} | {q['base_feasible']}/60 | {q['B_feasible']}/60 | {q['n']}/60 | {q['median_W']:.0f} | [{bands[0]:.0f}, {bands[1]:.0f}] | {q['positive']}/{q['n']} | {100*q['upper_95_probability_positive']:.1f}% |")
    uqtext='''The nominal B gain is negative at all nine evaluated cooling/array combinations (Figure 2). Paired comparisons apply identical engine and cooling parameters to both branches, with finite-source feasibility checked separately for each. Conditional gain statistics are:

| Cooling | BASE feasible | B feasible | Jointly feasible | Median gain (W) | 90% empirical interval (W) | Positive gains | One-sided 95% upper probability |
|---|---|---|---|---|---|---|---|
'''+ '\n'.join(rows)+'''

The last column is a binomial upper confidence bound conditional on the jointly feasible subset and the assumed parameter distribution; observing no positives does not establish a zero physical probability. The first-30-attempt medians differ from the full-run medians by about 1 W or less. This checks the central estimate only; sample sizes are insufficient to establish a universal no-gain claim or a precise rare-event probability. No model-form uncertainty is included.'''
    delivered=f'''With drive efficiency 0.80 and generator efficiency 0.95, BASE electrical output is {base*.76/1000:.2f} kW and A electrical output is {(base*.76+pa)/1000:.2f} kW before A's cooling demand. The gross electrical increase is {100*pa/(base*.76):.0f}%; the {100*pa/base:.0f}% accounting increase uses a different, explicitly stated denominator. At N=800, rescaling only engine output over drive efficiencies 0.69–0.84 gives a B delivered gain between {(b['TEG_W']+(b['engine_W']-base)*.84*.95)/1000:.3f} and {(b['TEG_W']+(b['engine_W']-base)*.69*.95)/1000:.3f} kW at this reference point. Other operating points were not re-ranked on a delivered-electrical basis. Source-capacity percentages from superseded models are not carried forward as current quantitative results; A's benefit remains conditional on the specified 150 W/K source.'''
    table=[]
    for cfg in ['BASE','A','B','A+B']:
        x,power=best[cfg]
        count='—' if cfg in ['BASE','A'] else str(int(x[3]))
        interface='—' if cfg in ['BASE','A'] else f'{x[4]:.2f}'
        stack='—' if cfg in ('BASE','B') else f'{x[5]:.1f}'
        table.append(f"| {cfg} | {power/1000:.2f} | {x[0]:.1f} | {x[1]/1e6:.3f} | {x[2]:.2f} | {count} | {interface} | {stack} |")
    stats='; '.join(f"{cfg}: R² {R[cfg]['r2']:.3f}, RMSE {R[cfg]['rmse']:.0f} W" for cfg in ['BASE','A','B','A+B'])
    optimisation=f'''Five-fold cross-validation gives {stats}. The base/B classifier accuracies are {R['feas_base']['acc']:.3f}/{R['feas_B']['acc']:.3f}; accuracy inside the 0.3–0.7 boundary band is {R['feas_base']['band_acc']:.2f}/{R['feas_B']['band_acc']:.2f}. Full confusion matrices and errors are recorded in ai_layer3_results.json. These models guide candidate selection only.

The final union contains {verify['candidates']} full-fidelity evaluations, of which {verify['base_feasible']} are base-feasible and {verify['B_feasible']} are B-feasible. Sampled winners and monotone stack-temperature-bound variants are included alongside search-selected candidates. Reported B/A+B rows require an equipped array; exact bypass controls are evaluated separately.

**Table 4.** Best found designs in the evaluated candidate union (full fidelity).

| Config | Best total (kW) | T_h (K) | p (MPa) | f (Hz) | N_B | ΔT_int (K) | T_stack (K) |
|---|---|---|---|---|---|---|---|
'''+ '\n'.join(table)+f'''

The best found A total exceeds the best found BASE total by {(best['A'][1]-best['BASE'][1])/1000:.2f} kW. The best equipped B total differs from BASE by {(best['B'][1]-best['BASE'][1])/1000:.2f} kW, and the best found A+B total differs from A by {(best['A+B'][1]-best['A'][1])/1000:.2f} kW. These compare finite-search winners at different settings; the matched reference comparisons of Section 4.1 isolate insertion effects at one operating point. The evaluated equipped A+B Pareto front has {len(front)} non-dominated designs spanning {min(v[0] for v in front)/1000:.2f}–{max(v[0] for v in front)/1000:.2f} kW and {100*min(v[1] for v in front):.2f}–{100*max(v[1] for v in front):.2f}% extracted-heat efficiency. It is a front of evaluated designs, not a certificate of global optimality.'''
    central=S['as-modelled']
    max_first=max(abs(S[label][n][0]-central[n][0]) for label in ['infeasible x0.5','infeasible x1.5'] for n in central)
    max_total=max(abs(S[label][n][1]-central[n][1]) for label in ['infeasible x0.5','infeasible x1.5'] for n in central)
    sensitivity=f'''Within the stated sampling box, pressure has S1/ST={central['p'][0]:.2f}/{central['p'][1]:.2f} and array size has {central['NB'][0]:.2f}/{central['NB'][1]:.2f}; frequency and stack temperature are smaller in the central surrogate analysis. The classifier labels {100*S['infeasible_share']:.1f}% of samples infeasible. Perturbing those predictions by ×0.5/×1.5 shifts individual first-order indices by up to {max_first:.2f} and total-order indices by up to {max_total:.2f}, and can reverse the order of pressure and array size. These are substantial extrapolation effects. The indices describe this surrogate and chosen box; they do not establish precise variance shares on an independently verified feasible domain.

![Figure 2](step4_v2.png)
*Figure 2. Nominal accounting totals and B gains at fixed T_h=981 K under shared cooling; source: reference_results.json.*

![Figure 3](step5_v3.png)
*Figure 3. Full-fidelity front of evaluated equipped A+B designs and surrogate Sobol indices; sources: ai_layer3_results.json and sobol3_results.json.*'''
    practical=f'''The continuous-bank estimate of {pa/1000:.2f} kW is conditioned electrical generation before auxiliaries. It uses {w['module_count_continuous']:.2f} module-equivalents. Rounding each bank upward while solving its hot junction again to preserve the available stream heat gives {w['module_count_integer']:.0f} modules and {w['A_integer_TEG_W']/1000:.2f} kW; simply rounding the counts at unchanged junction temperatures would violate the source balance. The integer result is a specific sizing scenario, not a complete exchanger design.

The stack rejects approximately 79 kW. An assumed 10 K mean rejection approach corresponds to an effective conductance of about 7.9 kW/K; a separately assumed 10 K water warm-up requires about 1.9 kg/s. For circuit pressure losses of 50–200 kPa and pump–motor efficiencies 0.55–0.70 [13], pumping demand is 0.14–0.69 kW. The continuous-bank contribution would therefore be {(pa-690)/1000:.2f}–{(pa-140)/1000:.2f} kW after pumping, whereas the integer-bank sizing scenario gives {(w['A_integer_TEG_W']-690)/1000:.2f}–{(w['A_integer_TEG_W']-140)/1000:.2f} kW. Both exclude exhaust backpressure and a detailed cooling-loop design. Gross accounting percentages and these conditional auxiliary-adjusted gains must not be interpreted as measured net plant performance.'''
    cases=P['property_cases']
    property_text='The PbTe property table spans 500–850 K; temperatures below 500 K therefore require an extrapolation assumption. The production model clamps to the endpoint values. The following are executed sensitivity scenarios, not calibrated uncertainty bounds.\n\n'
    property_text+='The 40/20/10/5 K stream discretisations give '+ '/'.join(f"{v['delivered_W']/1000:.3f}" for v in P['segment_size'])+' kW. This is observed discretisation sensitivity, not proof of mesh-independent physical accuracy.\n\n'
    property_text+='For low-temperature sensitivity, the table is explicitly extended to 300 K before changing its values. Linear extrapolation uses the 500–600 K slope. The illustrative stress scales Seebeck coefficient by 0.8, resistivity by 1.3 and conductivity by 1.2 through 475 K, then returns continuously to the original 500 K entries.\n\n'
    property_text+='| Treatment | Stack delivered power (kW) | PbTe module BVP power at 700/350 K (W) |\n|---|---|---|\n'
    property_text+='\n'.join(f"| {name} | {cases[name]['stack_delivered_W']/1000:.3f} | {cases[name]['module_P_W']:.3f} |" for name in ['clamp','linear','stress'])
    property_text+='\n\nAll cases, including applied properties and solver residuals, are stored in property_treatments_results.json. These assumptions are not independent measurements; missing sub-500 K properties remain an unresolved physical uncertainty.'
    conclusions=f'''1. On the specified finite source, continuous-bank exhaust bottoming adds {pa/1000:.2f} kW before auxiliaries; an energy-conserving integer-bank scenario gives {w['A_integer_TEG_W']/1000:.2f} kW. Benefits are conditional on the cooling, material and interface assumptions.
2. Cold-end insertion is negative at the nominal reference and regime-map points. Correctly paired uncertainty tests find {probability} positive jointly feasible gains for water/mild-air/hot-air cooling, respectively. Finite-sample upper bounds and rejected source-infeasible draws are reported rather than claiming zero physical probability.
3. The model-derived cold-end sensitivity and a loaded-device screening criterion explain the nominal placement ranking, but neither is independently validated by the present internal checks.
4. The best found full-fidelity totals are {best['A'][1]/1000:.2f} kW for A and {best['A+B'][1]/1000:.2f} kW for equipped A+B. Global optimality is not established; the reported front covers the evaluated candidate union.
5. Code, raw draws, per-configuration feasibility records, numerical tests and candidate-reproduction scripts are supplied publicly [14]. Independent physical evidence for the cold-end response remains the most valuable next validation step.'''
    rise=b['Tk_K']-w['BASE_Tk_K']
    screening=f'''At fixed hot-end temperature, pressure and frequency, the accounting gain is ΔW = P_del + W_eng(T_k,B) − W_eng(T_k,BASE). For a positive cold-end rise δT_k, define the model's average sensitivity over that interval as D_bar = [W_eng(T_k,BASE) − W_eng(T_k,B)]/δT_k. The exact accounting sign condition is then P_del/δT_k > D_bar. A local approximation replaces D_bar with −∂W/∂T_k; it is useful for screening, but does not supply an independent prediction of the coupled cold-end rise.

At the water-cooled reference with 800 modules, δT_k={rise:.2f} K, P_del={b['TEG_W']:.2f} W and the engine penalty is {base-b['engine_W']:.2f} W. Thus the delivered harvest per kelvin is {b['TEG_W']/rise:.2f} W/K, below the interval-average engine penalty of {(base-b['engine_W'])/rise:.2f} W/K. Their difference reproduces the {b['gain_W']:.2f} W accounting loss. A separate model-derived secant over 288–330 K at T_h=977 K is {N['cold_secant_W_per_K']:.2f} W/K. It is a finite-interval estimate, not an independently measured local derivative or a universal constant.

Writing Q_h,TEG = K_eff ΔT_TEG and P_del = η_del Q_h,TEG gives the equivalent condition η_del K_eff (ΔT_TEG/δT_k) > D_bar. K_eff is the loaded-device effective conductance, not simply the open-circuit material conductance; ΔT_TEG and the engine's incremental δT_k are different temperatures. Module count, contact drops and exchanger feedback change these quantities together. The evaluated negative gains therefore do not establish a size-independent impossibility theorem. On the accounting basis used here, exhaust bottoming avoids this direct cold-end penalty; its practical benefit still depends on cooling, backpressure and other auxiliaries. On a delivered-electrical basis, the engine term must additionally include drive and generator efficiencies.'''
    introduction='''Stirling engines and thermoelectric generators (TEGs) can recover energy from different parts of a thermal system; TEG applications are reviewed in [5]. Prior work includes thermoelectric recovery on a redesigned Stirling heater in an engine-exhaust system [2], solar CPV/Stirling/TEG integration [3], and TEG-assisted temperature management of a dish-Stirling cavity [4]. These arrangements have different source, sink and heat-transfer boundaries. A gain in one arrangement therefore does not establish that insertion into an engine's rejection path will improve output. Our earlier student project [1] motivated the question; it does not provide validation data for the present simulations.

This study compares exhaust bottoming, cold-end insertion and their combination under an explicit finite-source constraint. BASE and the inserted configuration share the same rejection exchanger; exhaust bottoming is assigned a separate coolant loop whose burden is reported. The objective is to expose the balance between TEG harvest and engine penalty, retain each configuration's own feasibility status, and quantify sensitivity to stated assumptions. The contribution is a reproducible conditional comparison and an auditable implementation, rather than a new optimisation algorithm or a universally valid placement rule. The screening relation is an accounting identity with a local derivative approximation; its predictive usefulness requires independent information about the engine response.'''
    engine_methods='''A five-cell ideal-gas model follows the adiabatic formulation associated with Urieli and Berchowitz [6]. Compression and expansion spaces are adiabatic; heater and cooler cells are isothermal; the regenerator is represented by a log-mean temperature. The implementation uses sinusoidal volume variations with a 120° phase angle. This is a GPU-3-class approximation: the actual GPU-3 has non-sinusoidal rhombic-drive motion [6]. Mean pressure is imposed by a mid-run mass rescaling, not by fitting measured output. RK4 integrates the cell states; the final-cycle periodic residual is retained. Periodic quadrature includes the closing interval of every work and loss integral.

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
| Comparison point | 977/288 K, 4.13 MPa, 41.72 Hz |'''
    device_methods='''The production model uses one-dimensional mean-temperature module equations: V_oc=Nα(T_m)(T_h−T_c), R=2Nρ(T_m)Lr_f/A, K=2Nk(T_m)Ak_f/L, I=V_oc/[R(1+m)], P=I²Rm and Q_h=NαIT_h+K(T_h−T_c)−I²R/2, where m is the load-resistance ratio and T_m=(T_h+T_c)/2. Matched electrical load m=1 is assumed throughout. Each module has 127 couples. Bi₂Te₃ legs are 1.4×1.4×1.2 mm and PbTe legs 2×2×2 mm; r_f=1.15 and k_f=1.05 are phenomenological contact/bypass allowances.

The complete property arrays are supplied in teg.py and the repository's MODEL_INPUTS.md: Bi₂Te₃ at 300, 350, 400, 450, 500 and 550 K; PbTe at 500, 600, 700, 800 and 850 K. They are illustrative material-class inputs. Although their scale is motivated by thermoelectric references [10,11], no page/table or measured specimen has been established for these exact arrays. They must not be read as validated commercial-module data. Properties are interpolated linearly and clamped beyond table endpoints; the sub-500 K PbTe assumption is varied in Section 5.2.

A separate numerical formulation uses a shared temperature profile for symmetric p/n legs, α_p=α/2 and α_n=−α/2, and solves d/dx(k dT/dx)+ρJ²−T[d(α/2)/dT]J dT/dx=0 by finite volumes and Picard iteration. Contact Joule heat is partitioned equally between boundaries; thermal bypass is a passive parallel heat path. Hot and cold fluxes are evaluated separately with second-order boundary gradients. This BVP shares the same assumed property data and is an internal formulation check, not independent physical evidence. System array solves enforce 550 K and 850 K hot-junction caps for Bi₂Te₃ and PbTe respectively and reject unbracketed heat loads.'''
    system_methods='''The source stream enters at T_src=1100 K with heat-capacity rate C_s=150 W/K. Available heater conductance is UA_H=300 W/K. For an engine heat duty Q_h, the stream outlet is T_out=T_src−Q_h/C_s and UA_req=Q_h/LMTD, using temperature differences T_src−T_h and T_out−T_h. Each configuration must satisfy UA_req≤UA_H with a positive outlet approach. The reference and uncertainty calculations fix T_h=981 K; the search treats T_h as a constrained variable. Partial use of available heater conductance is assumed. The supplied coupled-temperature solver is not the driver of these fixed-temperature results.

BASE rejects through a cold exchanger with interface allowance 4 K. Cooling cases are water (ambient 300 K, UA_C=950 W/K), mild air (305 K, 475 W/K) and hot air (315 K, 300 W/K). Configuration B inserts a Bi₂Te₃ array and its added interface drop. Its cold exchanger receives Q_k−P_gross. The 0.95 electrical conditioning factor is applied after generation; conditioner heat is outside this rejection circuit. Coupling iterates to a cold-end update below 0.01 K; failed convergence or a material-cap violation makes B infeasible. N_B is truncated to an integer; values below one recover the exact bypass state. The continuous LHS almost never samples the exact zero boundary, so explicit bypass controls are added to candidate verification. The engine-penalty decomposition is algebraic, not a separately solved passive-block circuit.

Configuration A extracts heat from the post-heater source toward the chosen stack temperature in 20 K slices. Module hot junctions use each slice's log-mean stream temperature minus a 12 K approach, subject to material caps. PbTe is selected for an uncapped hot-junction target of at least 560 K and Bi₂Te₃ otherwise. Each slice is sized to absorb its allocated heat. A separate idealised coolant loop fixes A's cold junction at ambient+10 K. A+B applies this bottoming calculation after the B engine state. Integer bank rounding is re-solved to conserve source heat (Section 5.3).

The main total is W_account=W_indicated,net+P_TEG,delivered. It is a mixed mechanical/electrical accounting measure, not net plant electrical output. Illustrative delivered output applies assumed drive and generator efficiencies of 0.80 and 0.95 to the engine term only. Auxiliary-adjusted examples subtract stated pumping assumptions. Engine efficiency is W_indicated,net/Q_h; the A+B search objective η_ext is W_account/[C_s(T_src−T_stack)], the heat extracted across heater and bottoming.'''
    engine_check=f'''At the published operating point, the revised periodic integration gives {core['power_W']:.0f} W and {100*core['eta']:.2f}% for the sinusoidal adiabatic core. Changing 720 steps/30 cycles to 2,880 steps/60 cycles changes this ideal-core power by {abs(N['core'][-1]['power_W']-core['power_W']):.4f} W. This is local numerical refinement, not a guarantee across the search domain. The 720-step final-cycle state residual is {core['periodic_residual']:.1e}, and the charge is {core['mass_g']:.4f} g. Historical adiabatic results using other motion assumptions are contextual comparisons, not exact-solution targets for this implementation.

The loss ladder gives {engine['W_net']:.0f} W indicated at {100*engine['eta_eng']:.2f}%, compared with **3,958 W indicated and 35%** in Urieli's GPU-3 case study [6]. The like-basis power discrepancy is +{100*(engine['W_net']/3958-1):.1f}%; model efficiency differs by {100*engine['eta_eng']-35:.2f} percentage points. Mechanical-efficiency rescaling is not used to claim agreement on this indicated basis. NASA's high-power report [12] covers different test conditions and discusses several indicated-power determinations; it is not a substitute calibration for this comparison.

Predicted heater duty is {engine['Q_h']/1000:.2f} kW, whereas 3.958/0.35 implies 11.31 kW if the efficiency uses the same heater-input basis. This discrepancy, the sinusoidal approximation and the unresolved regenerator-area convention limit quantitative transfer to hardware. Changing assumed regenerator effectiveness from 0.90 to 0.95 to 0.97 gives {'/'.join(f"{100*N['eps_efficiencies'][str(v)]:.1f}" for v in [.90,.95,.97])}% at unchanged indicated power; overlap with one measured efficiency is sensitivity, not calibration or validation. No multi-condition experimental validation is claimed.'''
    selected=[v for v in N['devices'] if v['mesh']==80 and v['r_factor']>1]
    max_balance=max(abs(v['rel_balance']) for v in selected)
    device_check=f'''Constant-property tests reproduce analytical matched-load power and maximum-efficiency relations. A separate constant-property BVP test checks both hot-side heat and power with contact and bypass factors enabled. At the three tabulated variable-property conditions, the largest absolute BVP energy residual at 80 slices is {max_balance:.2e} relative to hot-side heat. Mesh results at 40/80/160/320 slices are saved in numerical_review_results.json; a converged iteration flag alone is not an error bound.

| Material | Junctions (K) | Mean-temperature power (W) | BVP power, 80 slices (W) | BVP versus mean (%) |
|---|---|---|---|---|
'''+ '\n'.join(f"| {v['material']} | {v['Th']:.0f}/{v['Tc']:.0f} | {v['mean_P_W']:.3f} | {v['P_W']:.3f} | {v['power_difference_percent']:.2f} |" for v in selected)+f'''

The formulations share assumed properties, geometry and symmetric-leg assumptions. Their agreement checks implementation and averaging sensitivity; it does not validate material provenance or module performance experimentally. No stack-wide BVP correction is inferred from three module cases.

**Table 2.** Same-basis engine comparison at 977/288 K, 4.13 MPa and 41.72 Hz.

| Quantity | Indicated power (W) | Thermal efficiency (%) |
|---|---|---|
| Sinusoidal adiabatic core | {core['power_W']:.0f} | {100*core['eta']:.2f} |
| Decoupled loss ladder | {engine['W_net']:.0f} | {100*engine['eta_eng']:.2f} |
| Published experiment [6] | 3,958 | 35.0 |

![Figure 1](step2_ladder.png)
*Figure 1. Engine comparison on an indicated-power basis. No mechanical-efficiency rescaling is used to claim agreement.*'''
    limitations='''1. **Limited physical agreement.** The engine overpredicts the single indicated-power benchmark. Actual rhombic kinematics, finite-rate exchanger behaviour, shuttle loss, gas-spring hysteresis and a coupled pressure field are absent. Numerical convergence does not remove these model-form errors.
2. **No independent cold-end-response validation.** The derivative and insertion penalty come from the same model. A measured response or independently validated higher-fidelity comparison is the strongest next physical test.
3. **Unverified numerical property provenance.** The exact thermoelectric arrays are illustrative, with no identified specimen or page/table traceability. Sub-500 K PbTe extrapolation adds another uncertainty; selected perturbations do not bound it. The inherited regenerator velocity-reference area/convention also needs source reconciliation.
4. **Conditional uncertainty.** Uniform input ranges are assumptions, not measured distributions. Only jointly feasible draws enter gain statistics. The small feasible samples, fixed hot-end setting and unsampled model-form uncertainty preclude a universal probability statement.
5. **Finite search and surrogate error.** Classifier errors and selected candidate coverage limit the search. Re-evaluation confirms the reported points, not unvisited regions or global optimality. Main totals mix indicated engine work and conditioned TEG electricity and are not delivered-electrical optima.
6. **Incomplete installed-system design.** Bottoming uses a separate prescribed-temperature coolant loop and continuous sizing for the main comparison. Pumping estimates are scenarios; exhaust backpressure, detailed exchanger area, module cost, interfaces, ageing and part-load behaviour are unresolved. No measured plant gain is claimed.'''
    for filename in ['manuscript_submission.md','manuscript.md']:
        text=Path(filename).read_text(encoding="utf-8")
        if filename=='manuscript.md':
            text=re.sub(r'(?s)\n---\n\n\*(Working draft v8|Independent computational revision).*$','',text)
        text=text.replace('## 3. Benchmark and numerical verification','## 3. Validation')
        text=text.replace('### 5.1 Harvest–penalty accounting and local screening',
                          '### 5.1 The screening criterion, re-derived')
        text=re.sub(r'(?ms)(^## Abstract\n\n).*?(?=^\*\*Keywords:)',lambda m:m[1]+abstract+'\n\n',text)
        text=section(text,'## 1. Introduction','## 2. Models and methods',introduction)
        text=section(text,'### 2.1 Stirling engine','### 2.2 Thermoelectric device',engine_methods)
        text=section(text,'### 2.2 Thermoelectric device','### 2.3 System coupling and configurations',device_methods)
        text=section(text,'### 2.3 System coupling and configurations','### 2.4 Dataset, surrogates and optimisation',system_methods)
        text=section(text,'### 2.4 Dataset, surrogates and optimisation','### 2.5 Uncertainty, sensitivity and testing',methods)
        text=section(text,'### 2.5 Uncertainty, sensitivity and testing','## 3. Validation',uncertainty)
        text=section(text,'### 3.1 Engine: GPU-3 benchmark','### 3.2 TEG device',engine_check)
        text=section(text,'### 3.2 TEG device','## 4. System results',device_check)
        text=section(text,'### 4.1 Reference point','### 4.2 Regime map and uncertainty for configuration B',ref)
        text=section(text,'### 4.2 Regime map and uncertainty for configuration B','### 4.3 Delivered basis and source-capacity context',uqtext)
        text=section(text,'### 4.3 Delivered basis and source-capacity context','### 4.4 Optimisation',delivered)
        text=section(text,'### 4.4 Optimisation','### 4.5 Sensitivity',optimisation)
        text=section(text,'### 4.5 Sensitivity','## 5. Discussion',sensitivity)
        text=section(text,'### 5.1 The screening criterion, re-derived','### 5.2 Property-data uncertainty in the bottoming model',screening)
        text=section(text,'### 5.2 Property-data uncertainty in the bottoming model','### 5.3 Practical balance for configuration A',property_text)
        text=section(text,'### 5.3 Practical balance for configuration A','### 5.4 Novelty',practical)
        text=section(text,'### 5.4 Novelty','## 6. Limitations',
            "The related exhaust-heater [2], solar hybrid [3] and cavity-temperature-control [4] studies use different thermal arrangements. The present contribution is a reproducible placement comparison with explicit source feasibility, matched BASE/B cooling, separate accounting of the bottoming loop, and declared uncertainty assumptions. The derivative screening relation is an accounting decomposition, not a new physical law. Gradient boosting, NSGA-II and Sobol analysis are established methods used here for candidate selection and sensitivity. This study does not establish exhaustive priority over all prior integration studies or a universally optimal placement. Its transfer beyond the evaluated cases depends on resolving the physical limitations below.")
        text=section(text,'## 7. Conclusions','## Declarations',conclusions)
        text=section(text,'## 6. Limitations','## 7. Conclusions',limitations)
        text=text.replace('**Author contributions (CRediT):** [To be confirmed by both authors.]',
                          '**Author contributions (CRediT):** '+contributions)
        text=text.replace('validated at the GPU-3 benchmark point','benchmarked against the GPU-3 record')
        text=text.replace("the heat source is finite, so the engine's hot-end temperature is solved rather than imposed",
                          "the finite heat source constrains hot-end temperature through heater feasibility")
        text=text.replace('Section 3 validates the engine and device models',
                          'Section 3 assesses the engine benchmark and device checks')
        text=text.replace("A passive-block control (same added thermal resistance, no generation) separates B's penalty from its harvest.",
                          "Evaluating engine output at B's cold-end temperature without adding TEG generation isolates the engine-penalty term algebraically; it is not a separately solved passive-block thermal circuit.")
        text=text.replace('junctions capped at 850 K; continuous bank sizing',
                          'hot junctions capped at 850 K for PbTe and 550 K for Bi₂Te₃; continuous bank sizing')
        text=text.replace('that agrees with the coupled model at every point evaluated',
                          'that separates delivered TEG harvest from the modelled engine penalty')
        text=text.replace('its *own* feasibility constraints; (iii) competing configurations share an identical cooling path',
                          'its *own* feasibility constraints; (iii) BASE and B share an identical rejection exchanger')
        text=text.replace('under identical source and cooling constraints, with hybridisation benefits isolated',
                          'under a common source constraint, with a shared BASE/B rejection exchanger and a separate bottoming coolant loop')
        text=text.replace('The engine is validated at one published benchmark point;',
                          'The engine is compared with one published benchmark point;')
        text=text.replace('**Single-point experimental validation.**', '**Single-point experimental comparison.**')
        text=text.replace("Mohammadnia and co-workers' cold-side integration analysis [3], and the hybrid-cycle modelling of [3]",
                          "Mohammadnia and co-workers' cavity-temperature-control study [4], and the hybrid solar-cycle modelling of [3]")
        text=text.replace('the identical-cooling-path comparison with a passive control',
                          'the shared BASE/B rejection exchanger and explicit engine-penalty accounting')
        text=text.replace('cold-side integration studies report benefits that depend sensitively on the thermal boundary conditions assumed [4,5],  What the literature lacks is a placement assessment in which',
                          'cold-side integration studies examine temperature management under specified thermal boundary conditions [4,5]. This study examines placement with the following modelling choices:')
        text=text.replace('113.1 / 120.8 cm³','114.13 / 120.82 cm³').replace('28.7 / 30.5 / 13.5 / 70.8 / 50.6 cm³','28.68 / 30.52 / 13.18 / 70.28 / 50.55 cm³')
        text=text.replace('per module (127 couples; legs 1.4 × 1.4 × 1.2 mm)',
                          'per module (127 couples; Bi₂Te₃ legs 1.4 × 1.4 × 1.2 mm and PbTe legs 2 × 2 × 2 mm)')
        text=text.replace('at the GPU-3 benchmark frequency (41.72 Hz) and ΔT = 689 K [9]',
                          'at the GPU-3 benchmark frequency (41.72 Hz) and ΔT = 689 K [7,8]')
        text=text.replace('the −5 % stack-level stress figure is carried as the property-data uncertainty on A\'s harvest.',
                          'the observed stack-level stress response is a sensitivity scenario, not a statistical or physical bound on the missing property data.')
        text=text.replace('a ±1 % band with no monotone trend','an observed range across discretisations, not a certified error bound')
        text=text.replace('the stack-level stress spread is −5 % (Section 5.2)',
                          'the selected stack-level stress response is approximately −5% and does not bound the unknown-data error (Section 5.2)')
        text=re.sub(r'(?m)^4\. \*\*PbTe sub-500 K properties\*\*.*$',
                    '4. **PbTe sub-500 K properties** are extrapolated. Section 5.2 reports responses to selected extended-table scenarios, not a physical or statistical error bound.',text)
        text=text.replace('Regressor max errors reach ≈ 1.4 kW (A+B) and classifier accuracy inside the feasibility boundary band is 0.52–0.68',
                          f"Regressor maximum errors reach {R['A+B']['maxerr']/1000:.2f} kW (A+B), and classifier accuracy inside the feasibility boundary band is {R['feas_base']['band_acc']:.2f}–{R['feas_B']['band_acc']:.2f}")
        text=text.replace("Cold-side UA) that states the cold-end conclusion probabilistically", "cold-side UA) that states the cold-end conclusion conditionally")
        text=text.replace('and T_h is solved from that balance rather than imposed',
                          'and T_h is solved for the nominal reference. In the search, T_h is a design variable constrained by UA_req ≤ UA_H; hot-end control is assumed to reduce effective conductance below the available maximum when needed')
        text=text.replace('module counts are continuous during optimisation and integer (229) at the reference design',
                          'continuous bank sizing is used for the main comparison; an energy-conserving integer-bank scenario is reported separately in Section 5.3')
        text=text.replace('Mohammadnia and co-workers\' cold-side integration analysis [4]',
                          "Mohammadnia and co-workers' cold-side integration analysis [3]")
        text=text.replace('The optimisation machinery (surrogates, NSGA-II, Sobol) is standard; its role here is evidentiary — mapping where the conclusions hold — and Section 4.4 reports plainly what it did and did not add over a direct baseline.',
                          'The optimisation machinery is standard; its role is candidate selection and finite-domain exploration, with independent numerical re-evaluation of the reported designs. The feasible sampled pool supplies the reported comparison baseline.')
        text=text.replace('## 3. Validation','## 3. Benchmark and numerical verification')
        text=text.replace('### 5.1 The screening criterion, re-derived',
                          '### 5.1 Harvest–penalty accounting and local screening')
        text=text.replace('Sobol analysis uses 1,024 base Saltelli samples',
                          'Sobol analysis uses SALib [18] with 1,024 base Saltelli samples')
        text=text.replace('Confidence-interval resampling uses seed 2026.',
                          'The plotted 95% bootstrap confidence intervals use 100 resamples and seed 2026.')
        text=text.replace('at fixed T_h=981 K under shared cooling;',
                          "at fixed T_h=981 K; BASE/B share a rejection exchanger and A uses a separate coolant loop;")
        if '[15] K. Deb' not in text:
            text+='''[15] K. Deb, A. Pratap, S. Agarwal, T. Meyarivan, A fast and elitist multiobjective genetic algorithm: NSGA-II, IEEE Trans. Evol. Comput. 6(2) (2002) 182–197. https://doi.org/10.1109/4235.996017
[16] F. Pedregosa et al., Scikit-learn: Machine Learning in Python, J. Mach. Learn. Res. 12 (2011) 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html
[17] J. Blank, K. Deb, pymoo: Multi-Objective Optimization in Python, IEEE Access 8 (2020) 89497–89509. https://doi.org/10.1109/ACCESS.2020.2990567
[18] J. Herman, W. Usher, SALib: An open-source Python library for Sensitivity Analysis, J. Open Source Softw. 2(9) (2017) 97. https://doi.org/10.21105/joss.00097
'''
        text=text.replace('At N=800, rescaling only engine output over drive efficiencies 0.69–0.84 gives',
                          'At N=800, rescaling only engine output over an illustrative assumed drive-efficiency interval 0.69–0.84 gives')
        text=text.replace('For circuit pressure losses of 50–200 kPa and pump–motor efficiencies 0.55–0.70 [13],',
                          'Using the hydraulic-power relation [13], with assumed circuit losses of 50–200 kPa and assumed pump–motor efficiencies 0.55–0.70,')
        text=text.replace('[12] L.G. Thieme, High-power baseline and motoring test results for the GPU-3 Stirling engine, NASA TM-82646, 1981 (drive-efficiency range); low-power baseline: NASA TM-79103, 1979.',
                          '[12] L.G. Thieme, High-Power Baseline and Motoring Test Results for the GPU-3 Stirling Engine, NASA TM-82646, 1981. https://ntrs.nasa.gov/citations/19810023544')
        text=text.replace('CRC Press, 1995 (property tables as compiled therein).',
                          'CRC Press, 1995 (general theory and material context; exact arrays used here are illustrative).')
        if 'Case study—The General Motors GPU-3 engine, pp. 35–39' not in text:
            text=text.replace('[6] I. Urieli, D.M. Berchowitz, Stirling Cycle Engine Analysis, Adam Hilger, 1984.',
                              '[6] I. Urieli, D.M. Berchowitz, Stirling Cycle Engine Analysis, Adam Hilger, 1984. Case study—The General Motors GPU-3 engine, pp. 35–39. https://people.ohio.edu/urieli/stirling/engines/Rhombic-GPU-3.pdf')
        text=re.sub(r'(?m)^(\[\d+\].+)\n(?=\[\d+\])',r'\1\n\n',text)
        reference_links={2:'https://doi.org/10.1016/j.applthermaleng.2020.116210',
                         3:'https://doi.org/10.1016/j.applthermaleng.2020.115799',
                         4:'https://doi.org/10.1016/j.applthermaleng.2019.114568',
                         7:'https://ntrs.nasa.gov/citations/19830022057',
                         8:'https://doi.org/10.1016/j.apenergy.2014.12.033',
                         13:'https://www.energy.gov/sites/default/files/2014/05/f16/pump.pdf'}
        lines=[]
        for line in text.splitlines():
            match=re.match(r'^\[(\d+)\] ',line)
            if match:
                url=reference_links.get(int(match[1]))
                if url and url not in line:line+=' '+url
                if '](' not in line:
                    line=re.sub(r'https?://\S+',lambda m:'[Source]('+m[0]+')',line)
            lines.append(line)
        text='\n'.join(lines)+'\n'
        if filename=='manuscript.md':
            text=re.sub(r'(?s)\n---\n\n\*(Working draft v8|Independent computational revision).*$','',text)
            text+='\n---\n\n*Independent computational revision, 2026-12-04. See AUDIT.md and NOTES.md for scope and reproducibility.*\n'
        Path(filename).write_text(text, encoding="utf-8")
    print('Manuscript numerical sections synchronised with audited output files.')


if __name__=='__main__': main()
