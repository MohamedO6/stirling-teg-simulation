# Independent computational audit — 2026-12-04

Base reviewed: `0e8101a5fcdaf7a2e281f38a365a2e1247f835ef`.
Scope: implementation consistency and reproducibility, not experimental validation.

## Corrections made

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

## Executed evidence

- Physical assertion suite: 10 groups passed (`physics_test_log.txt`).
- Headline/candidate reproduction: **34/34**
  comparisons passed (`reproduction_results.json`). Nominal comparisons use printed
  rounding tolerances; stored designs are reevaluated at full fidelity.
- Dataset regenerated: 300 seeded rows; 300 BASE states and
  283 B states evaluated; 188 source-feasible BASE
  designs and 201 source-feasible B designs.
- Full-fidelity candidate union: 56 evaluations;
  7 evaluated non-dominated equipped A+B designs.
- UQ water: 22/60 jointly feasible; 0 positive gains; median -315.3 W; one-sided 95% upper probability 12.7%.
- UQ airmild: 28/60 jointly feasible; 0 positive gains; median -298.5 W; one-sided 95% upper probability 10.1%.
- UQ airhot: 44/60 jointly feasible; 0 positive gains; median -277.6 W; one-sided 95% upper probability 6.6%.

## Limits

The tests do not independently validate cold-end sensitivity, thermoelectric
property provenance, low-temperature extrapolation, or net installed-system
performance. Source-infeasible draws are not assigned a gain sign. Probability
bounds are conditional on the assumed distributions and joint feasibility.
The evaluated front is not proof of global optimality. No journal acceptance
or physical prototype performance is certified by this audit.
