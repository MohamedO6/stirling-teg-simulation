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
python uq_scenarios.py
python gen_data3.py
python ai3_fast.py
python sobol3.py
python uq2.py
python treatments2.py
python numerical_review.py
python sync_manuscript_results.py   # verifier: checks manuscript numbers against results files
python fig_v8.py
python tests_physics.py
python reproduce_check.py
python evidence_check.py
```

To refresh audit documents/hashes, capture the physics and reproduction output
in `physics_test_log.txt` and `reproduction_test_log.txt`, then run
`python write_audit_report.py` and `python verify_manifest.py`.
Existing hashes describe the committed evidence; regeneration intentionally changes them.

The search reports best **found** equipped designs and an evaluated Pareto front,
not global optima. Explicit bypass controls are checked separately. `ai_layer3.py`
is a compatibility entry point; `de_baseline.py` is an optional separate baseline.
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

## Upgrade (2026-12-04)

The scientific upgrade (branch `upgrade/scientific-upgrade`, see
UPGRADE_LOG.md) replaces the sinusoidal kinematics with the documented
GPU-3 rhombic drive, reconciles the regenerator geometry and Ergun
velocity convention, rebuilds the TEG property tables from traceable
measured data, adds a multi-condition GPU-3 validation and a
balance-of-plant layer (indicated / conditioned / delivered / net), and
regenerates every downstream result. Upgraded headline comparison:
4.06 kW indicated at 23.7% versus the same 3.958 kW / 35% case-study
point (+2.6% power, -11.3 points efficiency; the gross-area Ergun
convention gives 5.63 kW / 32.9%). The interpretation paragraph above
describes the superseded audited baseline.
