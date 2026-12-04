> HISTORICAL LOG — earlier numbers and readiness claims below are superseded. Use README.md, RESULTS.md, AUDIT.md and FULL_REVIEW.md for the current state.

# Stirling-TEG simulation study - working notes (local only, NO repo yet per Mohamed 2026-12-03)

## Step 1 (2026-12-03): Schmidt ideal model - DONE, verified
- schmidt.py: isothermal Schmidt analysis, sinusoidal volumes, perfect regeneration.
- Verification: efficiency must equal Carnot (1 - Tc/Th) exactly in this model.
  At fine integration grid: eta = 70.5194% vs Carnot 70.5220% -> PASS (0.003 pp).
- LESSON: trapezoid integration of p*dV converges slowly here (coarse grids
  under-report eta by up to ~1.7 pp). Use N >= 230400 or Richardson checks.
  The apparent "dead-volume efficiency gap" was pure numerical error.
- Nominal GPU-3-class point (977 K / 288 K, p_mean 4.13 MPa, 2500 rpm):
  W = 161.9 J/cycle, indicated power 6.75 kW, p swing 3.04-5.62 MPa.
  Schmidt is IDEAL (no losses) -> overpredicts any real engine; expected.
- Next: Step 2 = non-ideal adiabatic model + losses, validated against
  published GPU-3 experimental data (NASA Lewis / Martini manual tables).

## Step 2 (2026-12-03): Adiabatic model + GPU-3 validation ladder - DONE
Geometry: REAL GPU-3 data (Babaelahi & Sayyaadi 2015 / Martini 1983): swept
120.82/114.13, clearance 30.52/28.68, dead 70.28/13.18/50.55 cm3, phase 120 deg.
Point: He, 4.13 MPa, 41.72 Hz, 977/288 K. Experiment: 3958 W, 35.0 %.
- Schmidt (real geometry): 6.76 kW / 70.52 % (= Carnot, exact). A literature
  tabulation says 7.40 kW for "ideal isothermal" - unresolved ~9 %; that table
  is internally inconsistent (lists Tc=228 K) so NOT used as benchmark.
- Adiabatic core (adiabatic.py, Urieli 5-cell, RK4, calibrated mean pressure):
  7677 W / 62.38 % vs Urieli & Berchowitz 8300 W / 62.5 %. Efficiency matches
  to 0.12 pp; charge mass 1.138 g vs published 1.136 g (0.2 %); power sits
  inside the published adiabatic-class spread (Timoumi no-loss: 7109 W).
  Te swings 747-1022 K, Tc 258-353 K (what Schmidt assumes away).
  DECISION: no parameter tuning to force 8300 - would be fitting, not modelling.
- Loss ladder (losses.py, decoupled 2nd-order, eps_regen=0.95):
  friction dissipation 29.2 J/cycle (regenerator dp peak 0.30 MPa dominates)
  -> 6460 W; regen ineffectiveness +84 J heat, conduction +6.9 J
  -> 6460 W / 40.1 % vs experiment 3958 W / 35.0 %.
  eps sensitivity: 0.97 -> 44.0 %, 0.90 -> 33.0 %.
- Remaining gap = named mechanisms for Step 3: finite-rate heat transfer
  (gas != wall temps), coupled pressure drop, shuttle loss, gas-spring
  hysteresis. (Timoumi's best model with these: 4273 W / 38.5 %.)
- Next: Step 3 = TEG model (standalone, validated vs published module data),
  then Step 4 = cascade coupling Stirling cold-end -> TEG -> sink.

## Step 3 (2026-12-03): TEG model - DONE, verified
- teg.py: Bi2Te3 module (127 couples, 1.4x1.4x1.2 mm legs), temperature-
  dependent properties (piecewise published data; ZT 0.94-1.13 over 325-435 K
  mean). Verification vs textbook ZT max-efficiency formula: model sits
  0.15-0.3 pp BELOW formula at matched load - correct physics (matched load
  maximises power, not efficiency). Realisation factors (contact R x1.15,
  thermal bypass x1.05): 14.29 W / 7.67 % at 500/300 K. PbTe table added for
  the hot exhaust stage.

## Step 4 (2026-12-03): Coupled system study - DONE (system.py)
Reference scenario: exhaust 1100 K, C = 45 W/K, sink 300 K, engine Th 977 K.
- BASE (engine alone, Tk 310): 5.95 kW, eta_eng 38.6 %, exhaust out 757 K.
- A (segmented PbTe+Bi2Te3 exhaust bottoming to 430 K): +0.81 kW -> 6.76 kW
  (+13.7 %), 56 modules. Segmentation mattered (single-stage was +0.58).
- B (cold-end in-system TEG, Mohamed's concept): net NEGATIVE with a good
  water cooler at every module count (N=80: -2017 W - TEG back-pressure on
  the cold end crushes the engine; N=800: -266 W - dT collapses). BUT the
  regime map (baseline cooler approach x module count) shows a clean
  crossover: B pays when direct cooling is poor - baseline approach >= ~30 K
  (hot-climate air cooling) with generous area: up to +780 W at 55 K / N=800.
- A+B (water-cooled ref): +9.6 % - B is a drag there; correct design is
  scenario-dependent, which is what the AI layer now optimises.
- HEADLINE PRINCIPLE: a cascade TEG pays only on heat streams with no
  competing use. Exhaust remainder: yes. Engine rejection path: only when
  the rejection temperature drop exists anyway.
- Fast engine setting (360 steps/14 cycles) deviates -1.24 % in W vs full -
  used for sweeps/dataset; headlines at full fidelity.

## Step 5 (2026-12-03): AI layer - DONE; TECHNICAL PIPELINE COMPLETE
- 300-sample LHS dataset on coupled A+B model (fast fidelity), 0 failures.
- GBM surrogates R2 ~0.85 (honest: moderate; design space has cliffs from
  the B coupling and bottoming switch-off). NSGA-II (pymoo) Pareto on
  surrogate; knee/max-power/max-efficiency designs RE-VERIFIED on the true
  full-fidelity model: 10.79 kW/34.8 %, 10.72/39.4 %, 11.10/42.2 % -
  true model matched or beat the surrogate at every pick.
- Optima hug the design-box corner (Th ~1015 K, pm ~6.8 MPa, f ~52 Hz,
  N_B ~800): report as boundary optima with GPU-3 envelope caveat.
- Sobol: p_mean 0.56, N_B 0.23, f 0.09, Th 0.03, T_stack/dT ~0.
- Remaining for the paper: manuscript drafting (next work block),
  authorship decision (Mohamed Awad?) still open, journal choice
  (ATE/ECM subscription route). NO repo per Mohamed's standing instruction.

## V2 REVISION (2026-12-03, after external review) - review-point map
Review's 12 points -> fixes, all in system2.py / gen_data2.py / ai_layer2.py /
uq_crossover.py / teg_checks.py / teg_seg.py; manuscript.md rewritten as v2
(v1 preserved as manuscript_v1.md, RESULTS_v1.md).
1. Heater pinch infeasibility -> HX coupling: UA_req <= UA_H = 300 W/K filter,
   Th SOLVED by bisection (reference Th = 981 K, stream exit 998 K). Source
   re-specified C = 150 W/K (at v1's 45 W/K the engine is feasible only to
   Th ~775 K). All Step 4-5 v1 system numbers SUPERSEDED.
2. Validation honesty -> power gap stated head-on (6.46 vs 3.96 kW = +63 %),
   indicated-vs-brake basis named, dW/dTk = -23.0 W/K reported and used.
3. Fair cooling -> shared cold-side HX (UA_C) + same DT_IF for BASE and B;
   passive control separates penalty from harvest. V1 CROSSOVER WAS AN
   ARTIFACT: under fair cooling B is negative at every N and scenario.
4. Pareto labels -> front rebuilt from TRUE evals only, dominated pruned:
   2 non-dominated A+B designs (12.07 kW max power; 12.02 kW max eta_ext).
   0/120 NSGA-II candidates passed true feasibility - reported as a finding.
5. Hybridisation isolated -> per-config verified optima: BASE 8.46, A 12.71,
   B 7.58, A+B 11.97 kW. A: +4.25 kW; B: -0.88 kW vs optimised BASE.
6. Efficiency basis -> eta_ref fixed denominator (430 K) for all designs;
   eta_ext (actual extracted heat) as the front's second objective.
7. TEG verification -> energy balance exact (1e-14), constant-property
   analytic match exact, segmented-leg integration: mean-T model overpredicts
   P by 2.0-5.3 % (one-directional; carried into UQ as factor [0.95, 0.98]).
8. UQ on B's gain -> paired MC (n=60/scenario): medians -379/-361/-338 W,
   90 % bands within +/-25 W, P(gain>0) = 0 % in all three cooling scenarios.
9. ML evidence -> held-out RMSEs in watts reported (W_engB worst, 721 W);
   Sobol with total-order + CIs: NB 0.43/0.48, p 0.41/0.47, Ts 0.05, f 0.03.
10. Novelty -> Omam 2021 + Mohammadnia & Ziapour 2020 (+ cavity-controller
    paper) verified by search and addressed in Intro/Discussion; the
    "no adverse effect" claim is answered with the missing penalty term.
11. Claims -> criterion form: dP_net = P_TEG - dP_engine - dP_aux > 0, and
    for rejection path: eta_TEG * K_array > |dW/dTk| (23 W/K at reference;
    Bi2Te3 array gives ~4 W/K - short by ~6x). "Unconditional" language gone.
12. Reproducibility/refs -> Thieme fixed to TM-79103 (1979); schematic +
    pinch data + regime map figure (step4_v2.png); code/data availability
    statement prepared (repo still withheld per Mohamed's instruction).
KEY V2 NUMBERS: reference (water): Th 981 solved, BASE 5.81 kW, A 11.33
(+95 %, 213 modules), B best -381 W, A+B 11.00. Criterion and robust
negative for B are the paper's headline now.

## External review round 2 (2026-12-03, late) → manuscript v3
Reviewer correct on all 8 points (verified against our code/numbers). Fixes:
1. Objectives: eta_ref = W/100500 exactly — degenerate pair. §3.6 rewritten: per-config search is single-objective (power); the only two-objective analysis is the A+B front on (W, eta_ext). "Strongly correlated" explanation replaced (trade-off shallow: 0.09 kW for 0.6 pp).
2. Bypass logic: N_B=0 recovers TEG-free config ⇒ max P_B = max P_BASE, max P_{A+B} = max P_A by construction. Table 8 (renumbered) now reports best EQUIPPED designs found (search convergence not claimed): BASE 8.46; A 13.17 (910 K, 6.89 MPa, 34.4 Hz, Ts 400 — T_stack scan confirmed reviewer's suspicion: Ts 400 > 433 by +0.17 kW); B-equipped 7.70 (NB 800; BASE at same point 8.27); A+B-equipped 12.77 (NB 800, Ts 400). Hybridisation: A +4.71, B −0.76, equipping A with B −0.40 kW. 11.97-vs-12.07 discrepancy explained (different designs/fidelities; front picks re-verified FULL fidelity with bottoming v3: 12.25 kW/13.3% and 12.16 kW/13.9%).
3. Bottoming v3: sliced stack (20 K slices, local junctions, per-slice material), hot junctions capped at 850 K (PbTe table limit), endpoint clamping stated. Variants at reference: 5.52 (2-seg) / 5.91 (sliced) / 5.69 kW (sliced+capped, REPORTED). Reference A = 11.50 kW (+98%, 229 modules); A+B 11.19. Cooling-provision claim qualified: identical provision covers BASE-vs-B; A's loop is additional, specified, uncosted.
4. UQ language: "0/60 draws; one-sided 95% binomial upper bound ≈4.9%, conditional on assumed distributions; parameter uncertainty only — model-form uncertainty not represented; identical draws do not guarantee structural-error cancellation." Convergence check (n=120 water, running at writing) to be appended when done.
5. Criterion (2): now an approximate SCREENING criterion with assumptions listed (linearised penalty; K_array = operating-point effective conductance Q_k/dT lumping Peltier/Joule; interface drop + 0.95 factor omitted, both anti-TEG). Validated vs full model: eta*K = 3.9/4.0/4.1 W/K at N=200/400/800 vs threshold 23 → predicts no-pay 3/3 (and whole regime map).
6. Validation: drive-efficiency accounting added — Thieme TM-82646 motoring: drive efficiency 69–84% (new ref [25]); model 6.46 kW indicated → 4.5–5.4 kW brake-equivalent; residual gap 0.5–1.4 kW (narrowed, not closed). Derivative cross-check: adiabatic-only model −24.4 W/K vs loss model −23.0 (6%; labelled consistency, not validation). Brake-basis robustness: eta_mech=0.90 rescale moves B reference net −381 → ≈−338 W (sign unchanged).
7. Source sweep (new Table 5): C_s 75→300 W/K: A gain +2.23 kW (+43%) → +12.49 (+207%); Th solved 902→1017 K. +98% explicitly tied to C_s=150.
8. Evidence: Sobol redone on reduced box (Th≤960 K, 86% predicted-feasible): NB S1 0.40±0.10/ST 0.45; p 0.38±0.09/0.46 — same ranking as full box. Ref [15] title corrected. Code deposit remains "at submission" (repo still withheld per Mohamed).
Tables renumbered (sweep = Table 5; B anatomy = 6; regime map = 7; optima = 8). Figures regenerated: step4_v2.png (bars 11.50/11.19), step5_v3.png (front 12.25/12.16 + reduced-box Sobol).

## External review round 3 (2026-12-04) → manuscript v4
Reviewer correct again on the substantive points. Fixes:
1. Bypass: equalities replaced by the correct inequalities (max P_B >= max P_BASE, max P_{A+B} >= max P_A) in S5.4, abstract and conclusions; claim now "bypass was preferable to every equipped design evaluated" (equality would need a global proof; search convergence unproven). NOTE: Muse's delivery message to Mohamed in round 2 overstated this as exact equality — corrected to him in the round-3 delivery.
2. Pareto front rebuilt from the UNION of candidates at ONE fidelity (full): Table 8 A+B design at full fidelity = 12.88 kW / eta_ext 12.26 % -> front now has THREE non-dominated designs: 12.88/12.26, 12.25/13.3, 12.16/13.9. S5.5 rewritten; Fig. 3a regenerated. Front completeness caveat stated (front of evaluated designs, not a proof).
3. Property treatments quantified (segmented-leg solver, PbTe banks): sub-500 K treatments -> reference harvest: clamp 5.47, linear extrapolation 5.51, pessimistic distortion (alpha -20 %, rho +30 %, k +20 %) 4.53 kW vs 5.69 nominal mean-T. Credible spread ~0.2 kW; pessimistic floor 4.5. The 5.52-5.91 architecture spread relabelled "variation across treatments, not an uncertainty bound".
4. Output basis: Table 4 stays indicated (labelled); delivered-electrical basis added (drive 0.80 x generator 0.95): BASE 4.42, A 10.11 kW, B net -277 W; across drive range 0.69-0.84 B net -232..-294 W (reviewer's own estimate -247..-312, consistent). Cooling allowance quantified: stack rejects 79.2 kW; loop UA ~ 8.7 kW/K (~9x engine cold-side); pumping 0.4-0.8 kW -> A net of pumping +4.9..+5.3 kW. A labelled gross of its cooling provision.
5. Independent validation: NOT obtainable in-silico; language qualified (limitations (i) strengthened: consistency != validation; "validated answer" bounded by S4). Reviewer's brake-basis sign check incorporated into S5.3.
6. Sobol: tightened box Th<=920 K, p<=6.5 MPa = 99 % predicted-feasible; Saltelli structure preserved, all samples retained, residual ~1 % infeasible-share = surrogate extrapolation, influence bounded by share; nested domains (86/94/99/full) same ranking. Indices: NB S1 0.40+-0.11/ST 0.49; p 0.38+-0.10/0.45.
7. Computational audit DONE (audit.py + AUDIT.md): benchmark reproduction exact (7,677 W / 62.38 % / 1.138 g), TEG balance residual ~1e-14, analytic match exact, system balance closes exactly (15,330 = 15,330 W), dataset 220 rows/145 feasible/0 NaNs, property coverage disclosed, fidelity spot-checks pass.
UQ convergence (from round 2): independent-seed replication, water scenario: median -385 W at n=30 (band [-405,-362]) vs primary -379 W at n=60 ([-403,-356]); zero positives in both; sentence added to S5.3.
Manuscript v4 ~7,100 words. Remaining (Mohamed's calls): journal choice (ATE/ECM), docx build, CRediT confirmation, repo/deposit at submission.

## External review round 4 (2026-12-04) → manuscript v5 + evidence package
1. "+/-0.2 kW known" claim REMOVED (agreement between two extrapolations != accuracy). S5.2 now uses the reviewer's formulation: tested treatments produced 5.47-5.51 kW; sensitivity to the selected assumptions quantified; uncertainty from unavailable low-T data UNRESOLVED. "Pessimistic floor" language removed — distortion is illustrative, not a bound.
2. Sobol "bounded by its share" REMOVED and replaced by a quantified perturbation test: 40/4096 predicted-infeasible samples; scaling their outputs x0.5/x1.5 shifts S1 up to ~0.10 and ST up to ~0.17 (comparable to CIs). Dominant pair (NB, p) preserved as a pair under both perturbations (order swaps at x1.5); indices to be read as identifying the dominant pair, not precise shares. Also stated: classifier-predicted feasibility != actual feasibility.
3. "Validated answer" removed from the abstract -> "simulation-based [answer], under stated assumptions"; limitations (i) now states the contribution description consistently + audit establishes reproducibility, not physical accuracy.
4. Cooling: % -of-heat rule replaced by a calculated pumping demand: mdot ~1.9 kg/s (10 K rise); dP 50-200 kPa, pump-motor eta 0.55-0.70 (DOE sourcebook, new ref [26]) -> 0.14-0.69 kW -> A net +5.0..+5.6 kW, conditional on those assumptions, backpressure still excluded. "No conclusion changes between bases" restricted to the reference point (rankings elsewhere not re-derived).
5. Evidence package BUILT and delivered to Mohamed with v5: evidence_package.zip (28 files: manuscript, all model code, datasets, audit.py, AUDIT.md, NOTES.md, figures, README_EVIDENCE.md with rerun map). Availability contradiction fixed: data statement and limitations now both say deposit AT SUBMISSION, package accompanies the submission.
Remaining hard gap (stated, not fixable in-silico): independent experimental/higher-fidelity validation of dW/dTk. Mohamed's calls unchanged: journal choice, docx, CRediT, deposit.

## External review round 5 (2026-12-04) → manuscript v6 + reproduction run
1. Evidence package: reviewer again could not inspect it beside the manuscript. Response: RAN the reproduction the reviewer asked for — reproduce_check.py recomputes Tables 3/4/6/8 + delivered basis from the code in a fresh process: 15/15 PASS, most to 3+ significant figures (REPRODUCTION.md). Package re-zipped with v6 manuscript + reproduce_check.py + REPRODUCTION.md and re-attached to Mohamed with an explicit note; if the zip still does not reach the reviewer, send files individually.
2. Independent validation: unchanged status — acknowledged as THE remaining scientific gap; framing kept conditional. Nothing in-silico closes it.
3. Wording purge (all applied): abstract "bounding its property-averaging error" -> "finding discrepancies ... at the tested conditions"; S5.2 "bounded effect / ±0.2 kW architecture spread" -> "observed spread across the selected treatments ... not a bound"; limitations (iv) "bias is bounded" -> "discrepancy quantified at the tested conditions"; (vi) "model-form uncertainty is bounded only by" -> "addressed only by ... do not establish a quantitative bound"; S4 "unbiased in structure" -> "uses unfitted parameters throughout"; Conclusion 4 "validated against the full coupled model" -> "agrees with the full coupled model's classifications at every point evaluated".
4. Headline basis: abstract now tags +98% as the indicated basis and states the delivered basis inline (4.42 -> 10.11 kW before auxiliary cooling demand); Conclusion 2 carries both bases (+98% indicated; +129% delivered before cooling demand). Tables already basis-labelled.
Manuscript v6. Remaining decisions are Mohamed's: journal choice (ATE/ECM), docx build, CRediT, deposit at submission. No repo.

## External review round 6 (2026-12-04) → manuscript v7 + submission copy
1. Numerical slip fixed: architecture-treatment spread is 5.52-5.91 kW = 0.39 kW (was misstated as ~0.2 kW in S5.2). Reviewer correct.
2. Submission copy built (manuscript_submission.md): figure placeholders replaced by embedded figures, acknowledgements completed (no external funding), revision-history footer removed (history lives in NOTES.md). CRediT still carries "[To be confirmed by both authors]" — that confirmation is the authors' act, not an editorial fix.
3. Independent dW/dTk evidence: literature search found no published GPU-3 power-vs-cooler-temperature curve with extractable numbers (Formosa underlines cooler effectiveness qualitatively; Timoumi varies regenerator gradient). Nothing added — no fabricated anchor. Lead for future work: Araoz et al. 2014 (ATE 73:203-219), an independently implemented GPU-3 model validated to ±4-5 % on brake power, is the natural higher-fidelity comparison if pursued.
Status: text converged per the reviewer ("ready for a full technical audit"); reproduction run by Muse 15/15 (REPRODUCTION.md). Reviewer's two gating items remain: (a) an INDEPENDENT party running the package — outside Muse's power to perform on the reviewer's side; package attached at every delivery; (b) physical validation of dW/dTk — scope decision for Mohamed (experiment / higher-fidelity collaboration / submit as a conditional simulation study to a journal whose bar fits).

## External review round 7 (2026-12-04) → manuscript v8 IN PROGRESS — Phase 1 DONE, independently re-verified
Review: 16-section reviewer-style assessment (received 2026-12-03 23:48 UTC), recommendation "Major Revision Before Submission". Mohamed asked Muse's opinion while working; Muse confirmed the serious items against the code and is implementing in the review's order.
Phase 1 (physics + solvers, reported to Mohamed 2026-12-04 00:04 UTC) — files touched 2026-12-04 00:03 UTC: losses.py (signed Ergun Au + Bu|u|), system.py (conduction as a rate, /f per cycle), teg_seg.py / teg_checks.py (clean BVP segmented-leg solver, no double-N, energy balance, Carnot caps, mesh study, convergence flags), system2.py (fair config-B cooling: Q_k minus extracted TEG power, explicit convergence criteria), teg_array_from_Q bracket/material-limit guards.
Phase 1 numbers, INDEPENDENTLY RE-RUN in a fresh process 2026-12-04 ~11:07 EET (losses.py + system2.py) and matching the 00:04 report exactly:
- GPU-3 ladder (eps_regen 0.95): ideal adiabatic 7,677 W / 62.4% -> with losses 5,165 W / 32.1% (was 6,460 W / 40.1%). Power gap vs experiment (3,958 W) shrinks from +63% to +30%.
- V2 reference (source 1100 K, C = 150 W/K, UA_H = 300 W/K; Th SOLVED = 981 K): BASE 4.56 kW / 29.8% (Q_h 15.30 kW); A +5.52 kW (213 modules) -> 10.08 kW, +120.9% (was +98% — the base shrank, the harvest barely moved); B still negative at every size and cooling scenario (-886 / -524 / -327 W at N = 200/400/800, water; -282 W best case hot-climate air); dW/dTk = -20.2 W/K (was -23.0), screening criterion re-derived and still classifies correctly.
- NOTE: system.py on its own still prints the OLD v1 reference (45 W/K stream, BASE 4.71 kW-class numbers); system2.py is the authoritative v2 reference. Do not quote system.py's run_reference as v8 numbers.
REMAINING (per the 00:08 UTC estimate of 4–5 h, none of it landed yet): code unification + automated tests + requirements; dataset regeneration; AI retraining with full metrics; re-optimisation (multi-seed, genuine objectives, full-fidelity Pareto); UQ + Sobol redo; property treatments + segment-size study; new tables/figures; manuscript v8; final audit + repo push. No file in this folder changed after 00:03 UTC 2026-12-04 — the work stalled overnight after Phase 1 despite the "continuing" message. Resume is pending Mohamed's go-ahead in the main chat; Phase 1 is verified and ready to build on.

## V8 — review round 8 (Major Revision), implemented 2026-12-04

- Physics: signed Ergun (benchmark 6.46 -> 5.16 kW / 32.1%; brake band 3.56-4.34 kW brackets the 3,958 W experiment); conduction as a rate / f; TEG BVP solver rewritten (couple-consistent properties, balance ~1e-3, mesh-independent; old teg_checks part (c) double-N bug removed — it printed eta 1282% and was never used for manuscript numbers); teg_array_from_Q bracketed + material caps; config_B2 HX carries Q_k - P_gross, convergence to 0.01 K with residuals.
- Unification: sliced/capped bottoming moved from reproduce_check.py into system.exhaust_bottoming (the pipeline previously used the legacy two-segment model while the headline came from the sliced one); v1 files archived/legacy-labelled; assertion suite tests_physics.py (also caught a zero-dT division in teg.operate, fixed); requirements pinned.
- Regeneration: dataset3 (300 LHS, per-config feasibility, explicit NB<1 bypass, 17 config-B-infeasible logged); classifiers with full metrics (band accuracy 0.52/0.68 -> conservative 0.9 threshold); verified bests BASE 6.92 / A 12.18 / B 6.67 / A+B 11.87 kW (17/22 candidates truly feasible); front = 6 designs (11.27-11.87 kW, eta_ext 12.13-12.96%); dataset-best baseline reported honestly (surrogate adds +0.30 kW on A+B, matches on A; its product is the front).
- UQ expanded (dp-correlation and TEG contact factors added): B medians -460/-447/-415 W, P(gain>0) = 0.12-0.17 — conclusion restated probabilistically (~85%), superseding the 0/60 language.
- Sobol on the manuscript-stated box: (p, NB) dominant pair (S1 0.53/0.23); order NOT robust under the x0.5 infeasible perturbation — claimed as a pair only.
- Property treatments at stack level: 5.69 clamp / 5.67 linear / 5.39 pessimistic kW; slice study 5.56-5.69 kW; module-level crossing sensitivity +1.1/-17.3% (BVP).
- Reproduction: 18/18 PASS on the unified code. DE direct baseline (de_baseline.py, 360-eval budget) still running at v8 freeze; the dataset-best baseline comparison is reported in S4.4 in its place.


## Independent paired-UQ and reproduction correction (2026-12-04)

1. BASE now passes `eps_regen` and `dp_factor` to every engine evaluation.
   The new paired-parameter regression test failed before this fix and passes after it.
2. The zero-module B call exactly recovers BASE, including perturbed parameters.
3. UQ applies identical engine/cooling draws to both branches and reports source
   feasibility separately; gains are conditional on both states being feasible.
4. Both material hot-junction caps are enforced in bottoming. Integer bank counts
   are re-solved against the fixed stream heat, preventing extra heat/power creation.
5. The dataset retains valid BASE/A results when B is infeasible.
6. Stored optimisation points are independently recomputed by `reproduce_check.py`;
   comparing cached values with their own rounding has been removed. Failures return
   a nonzero exit code. The audit propagates child-test failures and uses the active interpreter.
7. PbTe treatment tables genuinely extend below 500 K before perturbation. The old
   below-500 mask selected no entries, so its alternative treatments were identical.
8. The candidate union includes sampled winners, stack-bound variants, larger arrays
   and bypass controls. Figures and manuscript tables read the generated results.
9. The dependency file is installable; the exact audited environment is recorded.

The earlier 12–17% positive-gain estimate is withdrawn because BASE dropped the paired engine parameters. The current conditional statistics and all attempted draws are stored in uq2_results.json. Both authors confirmed joint participation in the core research and writing activities; CRediT was updated accordingly.


## Comprehensive follow-up: source basis, periodic quadrature and device fluxes

1. Propagate paired engine parameters into BASE; evaluate source feasibility separately for both branches and retain all attempted uncertainty draws.
2. Recover exact BASE for zero inserted modules; require actual B convergence.
3. Enforce material-specific hot-junction caps, conserve source heat when rounding bank counts, and retain the final short stream slice.
4. Integrate the complete periodic cycle. The old endpoint-excluding trapezoid omitted the closing interval in work and loss integrals. Reset the donor-direction seed on each engine call and report periodic-state residuals.
5. Account for contact Joule heat and passive thermal bypass separately in the BVP. Remove overwritten boundary terms and use second-order boundary fluxes. A constant-property test now checks both power and hot-side heat with these factors enabled.
6. Rebuild dataset/search/UQ/Sobol/property/reference evidence and figures. Use each configuration's own classifier and true feasibility. Stored headline candidates are recomputed, not checked against their own rounded cache.
7. Correct the published 3,958 W quantity to indicated power. Withdraw mechanical-efficiency bracketing as validation. Remove unsupported exact property-table attribution and distinguish numerical checks from physical validation.
8. Replace stale active results documentation; preserve old notes as explicitly historical. Synchronise both manuscript copies and the authors' confirmed joint CRediT roles.

See current generated evidence and the source audit.
