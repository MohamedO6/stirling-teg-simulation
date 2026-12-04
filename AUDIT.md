# Computational audit — final comprehensive review, 2026-12-04 (incl. Correction Round 2)

Reviewed state: `dbf9cb8fa9c1dd5367abcab6bffb3c5e978ee4b0` (branch fix/review-round-2, merged to main); upgrade baseline `ed02f3d2e959731658bf29180ccbdbec13a63ac3`; audited baseline `76d3d75`.
Scope: implementation consistency, source/claim checks and numerical reproducibility.

## Corrections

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

## Executed evidence

- **16/16** physical/regression assertion groups passed.
- **32/32** headline and independently recomputed candidate comparisons passed.
- **4/4** cross-file evidence groups passed (seeded input design, analysis counts/front, raw UQ records/statistics, manuscript assets/declarations).
- Device analytical/energy tests and the audit driver completed with failure propagation.
- Ideal-core refinement: 720 steps/30 cycles versus 2,880 steps/60 cycles differs by 0.0001 W at the comparison point. This does not certify all operating points.
- Dataset rebuilt: 300 inputs; 176 BASE-feasible and 185 B-feasible rows. All valid BASE/A states are retained when B fails.
- Candidate union: 56 full-model evaluations and 7 evaluated non-dominated equipped designs.

## Correctly paired uncertainty

| Cooling | Jointly feasible | Positive gains | Median gain (W) | One-sided 95% upper probability |
|---|---|---|---|---|
| water | 20/60 | 0 | -389.9 | 13.9% |
| airmild | 27/60 | 0 | -360.5 | 10.5% |
| airhot | 43/60 | 0 | -328.8 | 6.7% |

The confidence bounds are conditional on joint feasibility under the assumed distributions.

## Scientific limits

The model does not independently validate the coupled cold-end response or installed-system performance; our search found no suitable published coolant-sweep curve for the GPU-3. The engine implements documented rhombic kinematics and the standard Ergun correlation on the superficial velocity; a genuinely different resistance model (interstitial velocity in unchanged coefficients) predicts materially different benchmark power and is carried as a model-form sensitivity. TEG property tables are traceable to measured compilation rows and published fits, with the PbTe 400-500 K interval interpolated between anchors and the range above the top anchor extrapolated; Bi2Te3 specimen spread is probed by coherent alternatives, not bounded exhaustively. Parameter distributions, source/cooling conditions, BOP allowances and the combined conversion factor are stated assumptions; the BOP is an assumed-design scenario, not a sized installation. Conditional probabilities exclude source-infeasible draws; a zero observed count is not a zero physical probability. The evaluated candidate front does not prove global optimality. No journal acceptance or experimental performance is certified.

See FULL_REVIEW.md for readiness and SOURCE_AUDIT.md for source-specific decisions.
