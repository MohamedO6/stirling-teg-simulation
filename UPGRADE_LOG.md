# Scientific upgrade log

Upgrade branch `upgrade/scientific-upgrade`, starting from audited baseline
commit `76d3d75` (main). One dated entry per completed step.

## 2026-12-04

- **Step 0 — Baseline read and branch created.** Read AUDIT.md, FULL_REVIEW.md,
  SOURCE_AUDIT.md, MODEL_INPUTS.md, manuscript_submission.md and the active
  code chain (adiabatic.py, losses.py, teg.py, teg_seg.py, system.py,
  system2.py, verification.py, gen_data3.py, ai3_fast.py, refine_candidates.py,
  uq2.py, sobol3.py, tests_physics.py, audit.py, reproduce_check.py,
  reference_results.py, de_baseline.py, fig_v8.py). Branch
  `upgrade/scientific-upgrade` created off 76d3d75. Literature/data hunting
  fanned out to three parallel subagents (GPU-3 data + rhombic geometry;
  TEG material data + cold-end evidence; closest-papers comparison +
  hypothesis). Code work proceeds in parallel.

## 2026-12-04 — Step 4: multi-condition validation (validation.py)
- Urieli point (primary, free-flow Ergun): 4,060 W indicated / 23.7 %
  vs 3,958 W / 35 %: power +2.6 %, efficiency -11.3 pp. Gross convention:
  5,627 W / 32.9 %. Heater duty 17.12 vs 11.31 kW implied; expansion
  work alone (300.8 J/cycle = 12.55 kW) exceeds the implied duty, so no
  regenerator effectiveness can reconcile it -- the duty gap is a
  core-model (isothermal-cell) effect, not a loss-ladder effect.
- H2 speed series (Martini Table 3-4, indicated, 2.76 MPa, Tk = 330 K
  estimate +-15 K): model errors +4/+12/+9/0/-5/-13 % over
  1000-3500 rpm -- trend captured. Table 3-5 heater series
  (977/922/866 K, brake): brake/model-indicated ratios 0.79-1.14,
  exceeding 1 at the highest speeds (model underpredicts there; no
  indicated<->brake conversion performed).
- Table 3-3 He brake points: listed without model runs -- the scan's
  gas-temperature rows are not reliably extractable (two independent
  extractions disagree); publishing model runs on them would be
  fabricated precision. GPU-3 subagent file integrated
  (research_gpu3.md): Thieme TM-79103/TM-82646 text extrema are context
  only; NO controlled coolant-temperature sweep exists in any NASA
  source (independent confirmation of the cold-end evidence gap);
  compression-space gas temperature rose 91->119 degC with pressure at
  fixed coolant inlet (TM-79103) -- the effective cold end moves with
  operating point. Also: Urieli's text calls 3,958 W only "measured
  power output"; the "indicated" label follows the case-study context
  (cold-end-balance basis) and is flagged in the manuscript. Urieli's
  own adiabatic result (199 J/cycle, 62.5 %) cross-checks our core
  (189 J rhombic / 186 J sine).

## 2026-12-04 — Step 5: traceable TEG property data (teg.py rebuilt)
- Bi2Te3: per-leg alpha(T), rho(T) from Heliyon 8 (2022) e10025 Table 2
  polynomials, cross-checked against Ghosh et al. J. Phys. Energy 4
  (2022) 022002 Table 1 measured rows (alpha_couple(300 K) = 375 vs
  376 uV/K derived from the compilation); total k from the compilation's
  measured total-k rows (p 1.03@323 K -> 1.09@500 K; n 1.14@398 K).
  Heliyon's own k polynomials rejected (n-type conflicts with measured
  totals; p-type as printed is a misprint). ZT 0.97-1.29 (300-500 K).
- PbTe: measured anchors at 300 K and 750/723 K (Ghosh Table 1,
  PbTe:Na / PbTe:I); rho = 1/sigma; total k = kappa_L + L sigma T,
  L = 2.0e-8 declared; interpolation between measured endpoints
  (400-500 K has no printed measured point anywhere found -- disclosed);
  linear extrapolation above 723-750 K declared. Sub-500 K PbTe RESOLVED
  with measured anchors. ZT 0.13@300 K, 0.65@600 K, 1.03@700 K.
- r_f = 1.15 retained with its basis (rho_c ~ 9-15 uOhm cm2 at the leg
  lengths used; measured range 1e-7..1e-5 Ohm cm2; device-level 1.095).
  k_f = 1.05: Bi2Te3 only; PbTe-stage sensitivity 1.05/1.15/1.30 added
  to the work plan. BVP checks rerun on the new data (balances < 2e-4,
  mesh-converged; BVP vs mean-T: Bi2Te3 500/300 -4.3 %, PbTe 800/500
  +0.8 %).

## 2026-12-04 — Step 6: balance of plant (bop.py) + coupled reference
- The audited Th = 981 K reference is INFEASIBLE on the upgraded model
  under UA_H = 300 W/K (needs 356 W/K; heater duty rose to ~16.1 kW).
  Reference redefined as the coupled solution Th = 975 K (UA_required
  294/266/237 W/K across scenarios -- all feasible). Matched reference
  (water): BASE 3,547 W indicated at Tk 317.2 K; A +5,494 W conditioned
  TEG (276 module-equivalents; integer bank 291 modules, +4,710 W);
  B(800) net -323 W on the accounting basis (penalty -442 W, harvest
  +121 W delivered); A+B below A alone. Cold-end secant on the upgraded
  model: -16.9 W/K (288-330 K at 977 K), vs -20.2 audited.
- Four bases with explicit boundaries (indicated / +conditioned TEG /
  delivered at eta_gen 0.92 / net after auxiliaries). Water auxiliaries
  are small (BASE 19 W; A 287 W incl. 150 W exhaust draft at 300 Pa).
  Air scenarios: fan costing is decisive -- A's bottoming bank must
  reject ~79 kW near ambient; with a pinch-consistent 8 K air rise the
  A-loop fan draws ~4.4 kW, cutting A's net advantage in air from
  +169 % (pre-auxiliary) to ~+43 % (net). No ranking changes on any
  basis; B is negative on every basis in every scenario.
- A-benefit decomposition (water): of A's 5,494 W delivered, 5,392 W is
  conversion of source heat BASE discards below its heater outlet and
  only 102 W (1.9 %) is a separate-cooling advantage (counterfactual:
  A cold junctions raised to the BASE cold-end temperature).

## 2026-12-04 — Step 7: hypothesis test (WS6) + property treatments
- Pre-registered hypothesis: B crosses to net-positive at a ZT
  multiplier s* ~ 4 (first-order ZT/4 accounting). RESULT: REFUTED by
  the full coupled model. Gains improve monotonically with s but
  saturate at -81..-88 W; no crossing at s <= 10 in any cooling
  scenario (water -88, air mild -85, air hot -81 W at s = 10).
  Mechanism: scaling ZT via alpha up / k down cuts the bank's thermal
  conductance, so absorbing the full rejected stream forces a larger
  junction delta-T and a larger cold-end rise; the residual deficit at
  s = 10 is the size of the fixed 6 K interface penalty alone
  (~6 K x 16.9 W/K ~ 100 W). The series-insertion bottleneck is
  ARCHITECTURAL, not material: no material advance within this
  architecture rescues cold-end insertion. A partial-bypass (parallel)
  architecture is identified as future work, not modelled here.
- Property treatments on the traceable tables: slice study 5-40 K
  spans 5.52-5.61 kW delivered (+-1.5 %); PbTe-stage k_f 1.05/1.15/1.30
  -> stack 5,608/5,324/4,966 W (-5 %/-11 %); n-leg specimen swap
  (Ghosh ref 104 for ref 105) -> stack 5,822 W (+3.8 %). Property-data
  uncertainty on A's stack: roughly +-4..-11 %, no verdict changes.
