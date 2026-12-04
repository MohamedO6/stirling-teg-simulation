# Stirling–TEG placement: reproducible conditional simulation study

**Authors:** Mohamed Tamer Mohamed and Mohamed Awad Nabieh.

The paper compares exhaust bottoming, cold-end insertion and their combination
on a finite heat source. It is a simulation study with a single engine benchmark;
independent experimental validation of the cold-end response remains unavailable.

## Current evidence

- `manuscript_submission.md`: submission manuscript, linked to the three PNG figures.
- `reference_results.json`: nominal totals and regime map, generated from the models.
- `dataset3.csv`, `dataset3_audit.json`: all 300 seeded designs and per-configuration status.
- `ai_layer3_results.json`, `verified_candidates.json`: full-fidelity evaluated candidates.
- `uq2_results.json`: every attempted uncertainty draw, both feasibility flags and
  conditional gain statistics. A rejected source-infeasible draw is not a gain/loss.
- `de_result.json`, `de_reevaluation.json`: the stored differential-evolution
  point and its full-fidelity re-evaluation (an A/bypass cross-check; its bank
  rounds to zero B modules).
- `property_treatments_results.json`, `sobol3_results.json`: executed sensitivity scenarios.
- `numerical_review_results.json`: engine refinement, periodic closure and device mesh records.
- `FULL_REVIEW.md`, `SOURCE_AUDIT.md`: scientific readiness and source/claim audit.
- `AUDIT.md`, `REPRODUCTION.md`: scope, checks and remaining limitations.

Earlier 15/15 and 18/18 reports did not test paired parameter propagation or
independently recompute the stored optimisation points. The current scripts do.
The previous 12–17% positive-gain estimate is withdrawn: BASE silently dropped
parameters passed by the paired uncertainty driver. See `NOTES.md` for history.

## Install and reproduce

Use Python 3.10+ in an isolated environment:

```sh
python -m venv .venv
# Activate the environment using the command for your operating system.
python -m pip install -r requirements.txt
python tests_physics.py
python teg_checks.py
python audit.py
python reproduce_check.py
```

`requirements.txt` gives supported ranges; `requirements-audit-lock.txt` records
the exact Windows/Python 3.13 environment used for the independent audit.
Reproduction checks return a nonzero exit status if a comparison fails.

## Regenerate the reported evidence

Run from the repository root. Dataset and candidate evaluation use separate
processes so the engine solver's flow-direction state is not shared by threads.

```sh
python validation.py
python reference_results.py
python bop.py
python hypothesis_test.py
python hypothesis_absolute_zt.py   # appends part2_absolute_zt to hypothesis_results.json
python uq_scenarios.py
python gen_data3.py
python ai3_fast.py
python sobol3.py
python uq2.py
python treatments2.py
python numerical_review.py
python de_baseline.py              # reduced-fidelity DE run; writes de_result.json
python de_reevaluation.py          # full-fidelity re-evaluation; writes de_reevaluation.json
python sync_manuscript_results.py   # verifier: checks manuscript numbers against results files
python fig_v8.py
python tests_physics.py
python reproduce_check.py
python evidence_check.py
```

To refresh audit documents/hashes, first make sure `UPGRADE_LOG.md` is final
(the manifest hashes it), capture the physics, reproduction and evidence output
in `physics_test_log.txt`, `reproduction_test_log.txt` and
`evidence_test_log.txt`, then run `python finalize_review.py`
(`write_audit_report.py` is a compatibility shim for it) — it regenerates
AUDIT.md, REPRODUCTION.md, RESULTS.md, FULL_REVIEW.md and README_EVIDENCE.md
and writes `audit_manifest.json` LAST — and confirm with
`python verify_manifest.py`.
Existing hashes describe the committed evidence; regeneration intentionally changes them.

The search reports best **found** equipped designs and an evaluated Pareto front,
not global optima. Explicit bypass controls are checked separately. `ai_layer3.py`
is a compatibility entry point. `de_baseline.py` is the reduced-fidelity
differential-evolution run whose stored point `de_reevaluation.py` re-evaluates
at full fidelity.
Older numbered scripts and datasets are historical and are not the active pipeline.

Historical files include `dataset.csv`, `dataset2.csv`, `pareto.csv`,
`gen_data.py`, `gen_data2.py`, `ai_layer.py`, `ai_layer2.py`,
`fig_step4.py`, `fig_v2.py`, `fig5_v3.py`, `uq_conv.py`, `uq_conv2.py`
and `uq_crossover.py`. Their cached numbers/assumptions are superseded;
they are retained for provenance and were not rerun as current evidence.
`schmidt.py` is a separate ideal-cycle diagnostic. `system.py` supplies model
primitives; its command-line entry now uses the current reference generator.

## Interpretation

The primary engine comparison (standard Ergun correlation on the superficial
velocity, rhombic-drive kinematics) is 5.63 kW indicated at 32.9%, versus
3.958 kW **measured indicated power** at 35% in the published case study:
power +42%, efficiency -2.1 points, with the heater-duty gap shown to be
structural (the ideal core's isothermal-cell heat throughput). A genuinely
different regenerator resistance model (interstitial velocity in unchanged
Ergun coefficients) gives 4.06 kW at 23.7% and is reported as a model-form
sensitivity, never as the headline. Reference bottoming power uses continuous
module-equivalent sizing; a separately reported integer-bank design enforces
the same finite-stream heat balance. Cooling, property-data interpolation
(PbTe 400-500 K), unmodelled backpressure and finite candidate coverage
remain explicit limitations; numerical tests do not establish physical
accuracy.

## Upgrade and correction rounds (2026-12-04)

The scientific upgrade (branch `upgrade/scientific-upgrade`, see
UPGRADE_LOG.md) replaces the sinusoidal kinematics with the documented
GPU-3 rhombic drive, reconciles the regenerator geometry, rebuilds the
TEG property tables from traceable measured data, adds a multi-condition
GPU-3 validation and a balance-of-plant layer (indicated / conditioned /
delivered / net), and regenerates every downstream result. Three
correction rounds followed review:

- **Round 2** makes the standard Ergun correlation on the superficial
  velocity the primary everywhere — headline comparison 5.63 kW
  indicated at 32.9% versus the 3.958 kW / 35% case-study point
  (+42.2% power, -2.1 points efficiency). The 4.06 kW / 23.7% figure
  (+2.6%) belonged to a genuinely different resistance model
  (interstitial velocity in unchanged Ergun coefficients) and is now
  reported only as a model-form sensitivity. The ZT experiment is
  rewritten by actual multiplier with separate alpha/rho/k/joint
  pathways, the pre-registered high-Tk protocol is executed as
  specified, and the property compilation is attributed to
  Freer et al. (2022).
- **Round 3** re-evaluates the stored DE point at full fidelity (an
  A/bypass cross-check at 12.61 kW, not an A+B result), adds the
  absolute-ZT sweep (multiplier 5 realises only 1.60/2.28 absolute at
  Tk 450/520 K; absolute ZT 5 requires multipliers 15.8/11.0 there),
  and synchronises every manuscript number against the result files.
- **Round 4** corrects the protocol UA mechanism from the stored
  records (the gain change flows through the engine-penalty term, not
  the auxiliaries), separates multiplier from absolute-ZT claims
  throughout with point-wise phrasing, and unifies this documentation
  and the evidence manifest (which now also covers the DE result
  files).

The interpretation paragraph above describes the current state.
