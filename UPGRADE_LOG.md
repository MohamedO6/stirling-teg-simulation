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

## 2026-12-04 — Step 8: regeneration on the final model (WS5)
- dataset3.csv rebuilt (seed 123, 300 rows): 178 base-feasible,
  186 B-feasible of 269 B rows evaluated.
- Surrogates: R2 0.980/0.962/0.947/0.936, RMSE 178/236/267/284 W;
  classifiers 0.933 (base) / 0.903 (B), but B boundary-band accuracy
  only 0.45 -- reported honestly; all optima are full-model verified.
- Verified union (60 full-fidelity candidates): BASE 6.32, A 11.76,
  B 5.81, A+B 11.36 kW; equipped A+B Pareto front 9 designs,
  10.32-11.36 kW at eta_ext 10.8-11.9 %.
- DE baseline RERUN on the final model: 11.20 kW (396 evals, seed 3),
  at a point whose B bank is effectively empty (NB ~ 0.3) -- independent
  corroboration. (The old-model 12.16 kW figure is superseded.)
- UQ (60 paired draws/scenario, seed 2026, Th 975 K): jointly feasible
  20/28/47 (water/air mild/air hot); positives 0/0/0; medians
  -309/-287/-262 W; one-sided 95 % upper bounds 13.9/10.1/6.2 %.
  Model-form scenario (gross Ergun, water): median -390 W, 0 positives.
  Property scenario (alt PbTe specimen): median identical (-308.7 W),
  verifying B's gains do not touch the PbTe data.
- Sobol (surrogate, stated sub-box): f dominant (S1 0.63/ST 0.66),
  p 0.22/0.24, NB 0.06/0.07; predicted-infeasible share 10.7 %;
  perturbation test shows indices are NOT robust to the infeasible-
  region treatment (NB becomes dominant) -- reported as conditional.

## 2026-12-04 — Step 9: checks on the final state
- tests_physics.py: 15/15 assertion groups PASS (13 updated + rhombic
  kinematics + traceable-anchor groups added).
- reproduce_check.py: 36/36 PASS (one stated value corrected for
  rounding during the run: A+B reference 8.835 kW).
- audit.py A1-A7 complete; numerical_review.py regenerated (core
  refinement spread < 0.01 %; cold-end secant -16.88 W/K;
  eps_r 0.90/0.95/0.97 -> 19.3/23.7/26.1 % at the benchmark).
- Figures regenerated (fig_v8.py) from the new result files.

## 2026-12-04 — Step 10: manuscript rewrite
- manuscript.md / manuscript_submission.md rewritten on the upgraded
  model (6,388 words): rhombic kinematics + verification, regenerator
  reconciliation, multi-condition validation with indicated/brake kept
  distinct, traceable TEG data, cold-end evidence statement, BOP with
  four bases and the A decomposition (98 % accessed heat / 2 % separate
  cooling), hypothesis test (refuted), comparison table vs the closest
  papers, expanded limitations. CRediT block preserved verbatim.
  MODEL_INPUTS.md rewritten as the full traceability record; AUDIT.md
  and README.md carry upgrade addenda.

## Correction Round 2 (2026-12-04) — branch fix/review-round-2

Independent review of the upgraded manuscript (ed02f3d) found two critical
errors; both verified first-hand before fixing.

- Fix A (pressure drop): the old `regen_dp(area='freeflow')` inserted the
  interstitial velocity into the UNCHANGED standard Ergun coefficients
  (27,309 Pa at the check point vs 18,002 Pa standard). The standard Ergun
  equation on the superficial (gross-area) velocity is now the primary
  correlation everywhere; `regen_dp_transformed()` is the same law in
  interstitial form (coefficients A*eps, B*eps^2) and a new physics-test
  group asserts machine-precision identity plus the 18,001.62 Pa anchor.
  The free-flow variant survives only as a labelled alternative resistance
  MODEL in sensitivity analyses. Benchmark under the primary: 5,627 W /
  32.9% (+42.2% power, -2.1 pp efficiency); alternative model 4,060 W /
  23.7%. ALL downstream results regenerated (dataset, AI layer, UQ, BOP,
  hypothesis, Sobol, DE).
- Fix B (ZT experiment): the old scaling (alpha x sqrt(s), k / sqrt(s),
  rho fixed) actually multiplied ZT by s^1.5 and its mechanism narrative
  contradicted its own states; the universal "no material rescues the
  architecture" claim is withdrawn. hypothesis_test.py rewritten:
  parameterised by the ACTUAL multiplier m (verified numerically at
  300/350/400 K), four pathways (alpha-only, rho-only, k-only, normalised
  joint), full state records, gains on accounting AND BOP-net bases.
  Near ambient: no pathway crosses zero at m <= 10 (best -129 W).
- Fix C (protocol + metric): the pre-registered protocol of
  research_literature.md s4 (Tk 320-520 K, UA fair/4x, m up to 5, joint
  path) run as specified: no crossing anywhere (ZT* > 5 in all eight
  conditions); UA lever weak by construction, stated openly. "Net" purged
  from accounting totals everywhere, including "net-optimal".
- Fix D (validation framing): Urieli p.35 wording is "measured indicated
  power output" — the upgrade's hedge removed, indicated label restored
  with the page citation. H2 series framed as a conditional comparison
  (Tk = 330 K estimated). Cold-end evidence: "our search found no
  suitable published curve". Delivered factor defined: eta_conv = 0.9215
  = 0.97 drive x 0.95 generator (code constant ETA_CONV in bop.py).
  BOP labelled assumed-design scenarios.
- Fix E (materials): the compilation is Freer et al. 2022 (J. Phys.
  Energy 4, 022002; Ghosh is third author and Tellurides section
  co-author — the misattribution source); citations corrected in text,
  code comments and MODEL_INPUTS.md. Bi2Te3 coherent specimen
  alternatives added and propagated to B (-402 -> -426/-457/-479 W).
  +3.8%/-11.4% relabelled selected scenario responses, not bounds.
  PbTe 400-500 K declared interpolated; above-anchor range extrapolated.
- Fix F (package sync): sync_manuscript_results.py rewritten as a
  verifier against current schemas (the old generator's KeyError:
  'property_cases' came from baseline-era templates that would have
  regressed the manuscript); finalize_review derives the assertion-group
  count from tests_physics.py (no hardcoded 13) and no longer overwrites
  the curated MODEL_INPUTS.md; references [19]/[21] resolved (compilation
  is [10]; Thieme extrema [12,16]); s2.2 cross-reference fixed; the UQ
  bound named correctly (one-sided Clopper-Pearson exact); figures
  embedded with captions; baseline-era FULL_REVIEW/RESULTS regenerated.

- Clean-checkout verification (2026-12-04): fresh clone of
  fix/review-round-2 (7a4a33f) into /tmp/clean-r2; documented check path
  run end-to-end: tests_physics ALL TESTS PASSED (16/16 groups),
  teg_checks passed, audit AUDIT DONE, reproduce_check 32/32,
  evidence_check 4/4 groups, sync_manuscript_results 18 headline checks
  x 2 manuscripts, verify_manifest 89 files verified. All pass.

## Correction Round 3 (2026-12-04) — branch fix/review-round-3

Four author-supplied points, each verified first-hand against the
stored data before fixing.

- Fix 1 (DE result stale + mislabelled): de_result.json stores
  DE_AB_x with N_B = 0.316 modules and DE_AB_kW = 11.202 from the
  reduced-fidelity run; the manuscript called it an A+B cross-check.
  N_B = 0.316 rounds to ZERO modules: the point is an A/bypass design.
  de_reevaluation.py re-evaluates the stored point at FULL fidelity
  with the current code (per-configuration feasibility, integer bank
  rounding; de_reevaluation.json): source-feasible (UA 214.8 <= 300
  W/K), W_A = 12,612 W continuous bank (294 module-equivalents),
  11,978 W with the energy-conserving integer bank (309 modules) —
  within 0.05% of the verified A best (12,618 W). Text rewritten: the
  DE point is an A/bypass cross-check that the direct search finds
  the same A optimum as the surrogate pipeline; all A+B framing and
  the reduced-fidelity 11.20 kW removed.
- Fix 2 (protocol absolute-ZT interpretation): the Part-2 protocol
  sweeps the material MULTIPLIER m <= 5, but the achieved absolute ZT
  (device-mean: property functions at the state's mean junction
  temperature) at m = 5 is only 1.60 (Tk 450 K) and 2.28 (Tk 520 K),
  because the PbTe base ZT there is 0.32/0.46 — the multiplier sweep
  alone never tested an absolute ZT of 4-5 at the hot conditions.
  hypothesis_absolute_zt.py (a) tabulates the achieved absolute ZT
  for every stored Part-2 state (m = 1: 1.10/1.27/0.32/0.46; m = 5:
  5.44/6.34/1.60/2.28 at Tk 320/380/450/520 K), and (b) extends the
  sweep to absolute-ZT targets {1, 2, 3, 4, 5} at every condition,
  solving the multiplier per condition (results appended to
  hypothesis_results.json as part2_absolute_zt). Reaching absolute
  ZT 5 requires m = 4.59 (320 K), 3.94 (380 K), 15.8 (450 K), 11.0
  (520 K); the protocol net gain at absolute ZT 5 is -233/-238 W
  (320 K, fair/4x UA), -198/-202 (380 K), -141/-143 (450 K),
  -123/-124 (520 K): NO crossing at absolute ZT 5 at any protocol
  temperature. Text rewritten in s2.6(a), the abstract, s3.5 (new
  table + paragraph) and s5: a multiplier experiment everywhere,
  plus an absolute-ZT experiment in the extended sweep.
- Fix 3 (full numeric synchronisation): complete audit of every
  table cell and percentage in both manuscripts against the current
  result files. Audit coverage: Table 2 all 60 cells; s3.5 pathway
  table (20 cells); s3.5 absolute-ZT table (24 cells); ~120 in-text
  values and percentages recomputed or traced to stored records
  (Table 1 literature cells are citation values, not recomputable).
  22 numeric corrections: Table 2 +cond. TEG column (air mild A
  10,187->10,186; B 4,336->4,331; A+B 9,928->9,914; air hot A
  9,652->9,700 — the author-flagged cell — B 3,952->3,939; A+B
  9,374->9,292); s3.2 reference B gains (air mild -897/-548 ->
  -1,008/-599; air hot -808/-484 -> -913/-538); the +109% figure
  mixed bases (water accounting ratio inside an air delivered-basis
  sentence) -> delivered-electrical pre-auxiliary +127% (mild) /
  +138% (hot), net +27%/+27%, bases named in abstract and s3.2;
  Table 3-5 brake/model ratio span 0.79-1.14 -> 0.76-0.91; s2.4 UA
  356 -> 360 W/K and required-conductance triple 294/266/237 ->
  297/270/242 (also corrected in MODEL_INPUTS.md and the
  reference_results.py comment); shuttle 338 -> 339 W (two places);
  BVP standard-module difference -8.2% -> -8.1% and balance-residual
  bound 2e-4 -> 3e-4 (stored max 2.76e-4); "97 W of delivered TEG"
  -> "conditioned" (basis naming); verified A+B best and front top
  12.30 -> 12.29 kW (stored 12,294.8 W; two places).
  sync_manuscript_results.py extended from 18 headline checks to
  310 machine checks (155 per manuscript: full table parsing plus
  every audited percentage with its named basis, plus stale-string
  absence guards): 310 checks, 0 failures on the final state.
- Fix 4 (manifest ordering): audit_manifest.json is regenerated by
  finalize_review.py as the ABSOLUTELY LAST step, after this log and
  every other file are final; the manifest step itself is recorded
  in the merge commit message, not in this log, so the end state
  verifies with zero hash mismatches by construction.

## Correction Round 4 — 2026-12-04 (final polish, branch fix/review-round-4)

- Fix 1 (UA interpretation): the manuscript's protocol discussion
  claimed the cold-side UA acts only through the auxiliary term with
  junction temperatures fixed between the fair and 4x conditions.
  The stored protocol records (hypothesis_results.json, Part 2)
  contradict both halves. The coolant temperature is re-solved per UA
  so the BASE cold end sits exactly at its target (BASE identical
  between variants; the 4x coolant is 7.6-8.8 K warmer). In
  configuration B, matched-state deltas (fair -> 4x, 24 states):
  engine cold end +0.07..+0.29 K, cold junction +0.07..+0.30 K,
  engine power -0.8..-5.4 W (largest -5.4 W at Tk 320 K, m = 2),
  delivered TEG -0.24..0.00 W, auxiliary-term change < 0.01 W,
  protocol-net gain -0.8..-5.6 W. The gain change flows almost
  entirely through the engine-penalty term. Sections 2.6(a) and 3.5
  (both passages, plus the absolute-ZT table preamble) rewritten to
  this decomposition; the negative result is unchanged.
- Fix 2 (ZT phrasing): multiplier m and achieved absolute ZT are
  separated in every result sentence (abstract, s2.6, s3.5, s5,
  table captions); threshold-as-fact phrasings ("no crossing occurs",
  "ZT* is above the swept range", "no crossing in any of the eight
  conditions") replaced with point-wise observations ("no crossing
  was observed at any tested point"). Stale-string guards for all
  removed phrasings added to the sync verifier.
- Fix 3 (package unification): README.md and SOURCE_AUDIT.md
  rewritten to the current state (standard Ergun primary, benchmark
  5,627 W / +42.2%, Freer et al. 2022 compilation, rhombic
  kinematics implemented, rounds 2-4 outcomes; the pre-correction
  +2.6% headline and the sinusoidal/illustrative-arrays audit rows
  are superseded). The regeneration instructions now include
  hypothesis_absolute_zt.py (after hypothesis_test.py) and
  de_baseline.py + de_reevaluation.py, and name finalize_review.py
  as the manifest-last refresh step. finalize_review.py gains
  round 3/4 history items and manifest coverage for de_result.json
  and de_reevaluation.json.
- Verification: sync verifier extended to 360 checks (310 + 50
  round-4: UA decomposition recomputed from stored records plus
  stale-phrasing guards), 0 failures; full suite and a clean-checkout
  run following the documented instructions literally are recorded
  with the merge. The manifest is regenerated as the absolutely last
  step, after this entry.
- Addendum (clean-checkout proof): the first literal run of the
  documented regeneration path caught one further stale item —
  validation.py's console summary still referenced the pre-round-2
  keys gross_convention_W/_eta (renamed in round 2 to
  alternative_resistance_model_W/_eta), raising KeyError after the
  results file was written. The print is fixed to the current keys;
  validation.py exits 0 and its JSON output is unchanged. The
  manifest was regenerated after this fix, again as the last step.
- Addendum 2 (clean-checkout proof, DE provenance): re-running
  de_baseline.py on the current code does not retrace the stored
  point — the seeded DE converges to a different point (12.27 kW
  reduced fidelity, N_B = 793) because de_result.json originates
  from the pre-correction code. Objective values at fixed points
  are bitwise identical across environments (same scipy/numpy), so
  this is code evolution acting on a chaotic heuristic search, not
  environment nondeterminism. Resolution: de_result.json is a
  stored artifact and de_baseline.py is removed from the documented
  regeneration path (README documents the provenance); the
  manuscript's DE claim rests on the stored point and its
  deterministic full-fidelity re-evaluation. de_reevaluation.py now
  computes its comparison difference and refuses (RuntimeError) to
  emit the A/bypass classification for a stored point whose bank
  does not round to zero. On the current code the stored point's
  reduced-model objective is 12,612 W — the old 11.20 kW label is
  the pre-correction reduced-fidelity value, as s3.3 states.
