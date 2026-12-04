# Comprehensive manuscript and repository review — 2026-12-04 (updated for the scientific upgrade and Correction Round 2)

**Recommendation: technically reviewable as a conditional numerical study; the two critical defects identified in independent review of the upgrade (pressure-drop velocity basis; ZT-experiment parameterisation) are corrected and all dependent results regenerated.** The package has an explicit, reproducible evidence chain. That does not establish physical accuracy or sufficient novelty for a particular journal. Q1 is a journal ranking, not a certification achieved by passing a test count.

## What was reviewed

The active engine/loss/device/coupling implementations; source and sink accounting; feasibility and bypass handling; the 300-design dataset; classifiers, regressors, seeded search and evaluated front; all 180 attempted UQ draws and conditional statistics; Sobol extrapolation scenarios; material treatments and discretisation; figures; numerical claims; declarations and author contributions; dependencies, regeneration instructions and evidence integrity. Source checks cover the load-bearing benchmark and contextual references, with access limits recorded in SOURCE_AUDIT.md. Historical scripts remain for provenance and are not endorsed as current results.

## What the evidence establishes

- **16/16** physical/regression assertion groups passed.
- **32/32** headline and independently recomputed candidate comparisons passed.
- **4/4** cross-file evidence groups passed (seeded input design, analysis counts/front, raw UQ records/statistics, manuscript assets/declarations).
- Device analytical/energy tests and the audit driver completed with failure propagation.
- Ideal-core refinement: 720 steps/30 cycles versus 2,880 steps/60 cycles differs by 0.0001 W at the comparison point. This does not certify all operating points.
- Dataset rebuilt: 300 inputs; 176 BASE-feasible and 185 B-feasible rows. All valid BASE/A states are retained when B fails.
- Candidate union: 56 full-model evaluations and 7 evaluated non-dominated equipped designs.

The reported engine comparison is 5.627 kW indicated versus 3.958 kW indicated: **+42.2%**, not agreement obtained by applying a drive factor. The numerical periodic-integration error has been corrected. The remaining discrepancy is scientific/model-form error, not a rounding issue.

The reported exhaust benefit is conditional on a large specified heat source and a separate cold-junction-controlled loop. Continuous module equivalents are not a buildable design. Integer bank counts are now thermally re-solved. Gross accounting gains are distinguished from delivered electrical power and illustrative auxiliary-adjusted gains.

The corrected paired UQ contains no positive jointly feasible gains in these samples. Its finite-sample upper bounds and excluded states are explicit. The input distributions are assumed, and no inference of zero probability or universal impossibility is justified. The derivative criterion is an accounting decomposition with a local approximation, not an independently validated physical law.

## Remaining reviewer vulnerabilities, in priority order

1. **Engine physical agreement.** Kinematics (rhombic) and the pressure-drop basis (standard Ergun, superficial velocity, with a velocity-basis invariance test) are now resolved as implementation questions; the remaining gap is physical: the model still does not reproduce the GPU-3 power and efficiency together, and its heater duty differs structurally from the value inferred from the cited efficiency. A different empirical resistance model moves the benchmark substantially and is reported as a model-form sensitivity, not hidden.
2. **Cold-end response.** Still without independent validation: our search found no suitable published coolant-sweep curve for this engine. The insertion verdict is a model result and is stated as such. Internal BVP agreement shares the same property data and cannot replace this check.
3. **Novelty.** The algorithms are standard and the screening relation is an accounting identity. The corrected ZT study supports a delimited numerical result (pathways and the pre-registered high-rejection-temperature protocol), not a universal impossibility claim; the paper's Q1 argument must rest on the placement comparison and its uncertainty treatment, stated at that scope.
4. **Installed-system accounting.** The BOP layer is an assumed-design scenario (stated allowances for pumps, fans, draft and interfaces), not a sized installation; exhaust backpressure is an allowance, and optimised designs are reported on the accounting basis, not as net-optimal plant designs.
5. **Robustness and search scope.** UQ remains conditional and fixed-point; model-form classes are reported as discrete scenarios. Sobol rankings shift when classifier-infeasible predictions are perturbed. Selected candidate verification establishes those designs, not a globally optimal or robust Pareto frontier. Journal-specific formatting and declarations require a chosen target journal.

## Readiness decision

No further cosmetic version is needed to make the current scope legible. The corrected Markdown paper and evidence can be shared for technical review. For a demanding Q1 thermal/energy journal, the remaining priorities above are substantive research work. The present review does not call the study experimentally validated, reviewer-proof, or guaranteed publishable. No PDF/DOCX build or journal submission was performed in this task.

## Corrections made in the audit series

1. Propagate paired engine parameters into BASE; evaluate source feasibility separately for both branches and retain all attempted uncertainty draws.
2. Recover exact BASE for zero inserted modules; require actual B convergence.
3. Enforce material-specific hot-junction caps, conserve source heat when rounding bank counts, and retain the final short stream slice.
4. Integrate the complete periodic cycle. The old endpoint-excluding trapezoid omitted the closing interval in work and loss integrals. Reset the donor-direction seed on each engine call and report periodic-state residuals.
5. Account for contact Joule heat and passive thermal bypass separately in the BVP. Remove overwritten boundary terms and use second-order boundary fluxes. A constant-property test now checks both power and hot-side heat with these factors enabled.
6. Rebuild dataset/search/UQ/Sobol/property/reference evidence and figures. Use each configuration's own classifier and true feasibility. Stored headline candidates are recomputed, not checked against their own rounded cache.
7. Correct the published 3,958 W quantity to indicated power. Withdraw mechanical-efficiency bracketing as validation. Remove unsupported exact property-table attribution and distinguish numerical checks from physical validation.
8. Replace stale active results documentation; preserve old notes as explicitly historical. Synchronise both manuscript copies and the authors' confirmed joint CRediT roles.
9. (Upgrade) Replace sinusoidal kinematics with the documented GPU-3 rhombic drive; reconcile the regenerator geometry; rebuild TEG tables from traceable measured data; add multi-condition validation and a balance-of-plant layer; regenerate all downstream results.
10. (Correction Round 2) Pressure drop: the standard Ergun equation on the superficial (gross-area) velocity is the primary correlation everywhere; the interstitial-velocity re-expression uses the transformed coefficients (A*eps, B*eps^2) and is asserted identical in the test suite; the previous free-flow variant is a different resistance model, retained only as a labelled sensitivity.
11. (Correction Round 2) ZT experiment: the earlier scaling (alpha x sqrt(s), k / sqrt(s)) realised an actual ZT multiplier of s^1.5, not s, and its mechanism narrative was contradicted by its own states. The experiment is rewritten with the actual multiplier and separate alpha/rho/k/joint pathways, full state records, and conclusions scoped to the tested families; the universal "no material rescues the architecture" claim is withdrawn.
12. (Correction Round 2) The pre-registered high-rejection-temperature protocol of research_literature.md s.4 is executed as specified (Tk 320-520 K, ZT 0.5-5, fair and 4x UA) alongside the near-ambient study; every reported gain names its basis (accounting / protocol-net / BOP-net), and "net" is no longer applied to the mixed accounting total.
13. (Correction Round 2) Property compilation correctly attributed to Freer et al. (2022); Bi2Te3 coherent-specimen alternatives propagated to config B; the delivered factor is defined as the combined drive x generator conversion factor (0.97 x 0.95 = 0.9215); the probability bound is named correctly (one-sided Clopper-Pearson exact); the evidence manifest and audit documents are regenerated for the final state.
14. (Correction Round 3) The stored differential-evolution point is re-evaluated at full fidelity (de_reevaluation.py): its bank rounds to zero B modules, so it is an A/bypass cross-check (12.61 kW continuous bank, 11.98 kW integer bank), not an A+B result; the reduced-fidelity 11.20 kW figure is removed. The protocol is supplemented by an absolute-ZT sweep (hypothesis_absolute_zt.py): achieved absolute ZT is tabulated for every protocol state (multiplier 5 realises only 1.60/2.28 at Tk 450/520 K), and multipliers are extended per condition to reach absolute ZT targets {1, 2, 3, 4, 5} (15.8 at 450 K, 11.0 at 520 K). A full numeric audit synchronises every table cell and percentage in both manuscripts against the result files, with each percentage's basis named; the sync verifier is extended accordingly.
15. (Correction Round 4) The protocol UA mechanism is corrected from the stored records: the coolant temperature is re-solved per UA so the BASE cold end sits at its target, configuration B's cold end and junction temperatures shift by up to ~0.3 K and its engine power by up to ~5 W between UA variants, and the gain change (-0.8 to -5.6 W) flows through the engine-penalty term, not the auxiliary term (< 0.01 W); the earlier auxiliary-only / fixed-junction-state description is withdrawn. ZT claims are separated into multiplier and absolute-ZT statements throughout and phrased as observations at tested points. README and the source audit are rewritten to the current state, the regeneration instructions include the round-3 scripts, and de_result.json / de_reevaluation.json are added to manifest coverage.

## Author contributions

Both authors confirmed joint work on conceptualisation, methodology, software, validation, formal analysis, investigation and both drafting and revision. The CRediT statement records that shared contribution without adding unsupported funding acquisition or supervision roles.
