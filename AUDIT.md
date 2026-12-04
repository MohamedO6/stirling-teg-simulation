# Computational audit — final comprehensive review, 2026-12-04

Reviewed baseline: `2b772502bba75549873bc4e1ac6ed8a1c8b67a13` (earlier correction branch); original main baseline `0e8101a5fcdaf7a2e281f38a365a2e1247f835ef`.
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

## Executed evidence

- **13/13** physical/regression assertion groups passed.
- **24/24** headline and independently recomputed candidate comparisons passed.
- **4/4** cross-file evidence groups passed (seeded input design, analysis counts/front, raw UQ records/statistics, manuscript assets/declarations).
- Device analytical/energy tests and the audit driver completed with failure propagation.
- Ideal-core refinement: 720 steps/30 cycles versus 2,880 steps/60 cycles differs by 0.0002 W at the comparison point. This does not certify all operating points.
- Dataset rebuilt: 300 inputs; 186 BASE-feasible and 201 B-feasible rows. All valid BASE/A states are retained when B fails.
- Candidate union: 48 full-model evaluations and 3 evaluated non-dominated equipped designs.

## Correctly paired uncertainty

| Cooling | Jointly feasible | Positive gains | Median gain (W) | One-sided 95% upper probability |
|---|---|---|---|---|
| water | 22/60 | 0 | -314.3 | 12.7% |
| airmild | 28/60 | 0 | -297.6 | 10.1% |
| airhot | 44/60 | 0 | -277.0 | 6.6% |

The confidence bounds are conditional on joint feasibility under the assumed distributions.

## Scientific limits

The model does not independently validate cold-end response, exact material data or installed-system performance. The engine uses sinusoidal rather than actual rhombic motion, retains an unresolved regenerator area/velocity convention, and overpredicts the indicated-power comparison. Property arrays are illustrative. Parameter distributions, source/cooling conditions and drive efficiencies are assumptions. Conditional probabilities exclude source-infeasible draws; a zero observed count is not a zero physical probability. The evaluated candidate front does not prove global optimality. No journal acceptance or experimental performance is certified.

See FULL_REVIEW.md for readiness and SOURCE_AUDIT.md for source-specific decisions.

---

## Upgrade addendum (2026-12-04, branch upgrade/scientific-upgrade)

The audit above describes the audited baseline (commit 76d3d75). The
scientific upgrade supersedes the following baseline statements:
sinusoidal kinematics -> documented rhombic drive (kinematics_check.py);
the unreconciled 24.06 cm2 regenerator area -> reconciled geometry with
the free-flow Ergun convention primary and the gross convention as a
bound (losses.py, MODEL_INPUTS.md s.1); illustrative TEG arrays ->
traceable measured data (MODEL_INPUTS.md s.3; sub-500 K PbTe resolved
with measured 300 K anchors); the single-point comparison -> a
multi-condition validation (validation.py: Urieli point +2.6 % power /
-11.3 pp efficiency; H2 speed series within +-13 %; heater-duty gap
shown structural). A balance-of-plant layer (bop.py) reports indicated /
conditioned / delivered / net bases. The dataset, surrogates, NSGA-II,
UQ, Sobol and DE baseline were regenerated on the upgraded model
(uq2.py, uq_scenarios.py, sobol3.py, de_baseline.py); a pre-registered
ZT-threshold hypothesis for config B was tested and refuted
(hypothesis_test.py). Checks on the final state: tests_physics.py 15/15
assertion groups, reproduce_check.py 36/36, audit.py A1-A7 complete.
Still unvalidated (unchanged in kind): the coupled cold-end response
(no published coolant sweep or validated dW/dT_cooler exists — see
MODEL_INPUTS.md s.5), installed-system performance, and any journal
outcome. See UPGRADE_LOG.md for the step-by-step record.
