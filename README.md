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
python gen_data3.py
python ai3_fast.py
python sobol3.py
python uq2.py
python treatments2.py
python reference_results.py
python sync_manuscript_results.py
python fig_v8.py
python tests_physics.py
python reproduce_check.py
```

The search reports best **found** equipped designs and an evaluated Pareto front,
not global optima. Explicit bypass controls are checked separately. `ai_layer3.py`
is a compatibility entry point; `de_baseline.py` is an optional separate baseline.
Older numbered scripts and datasets are historical and are not the active pipeline.

## Interpretation

The corrected nominal engine benchmark is about 5.16 kW indicated at 32.1%.
The brake-equivalent band brackets one published shaft-power measurement; this
does not independently validate heater duty or the coupled placement response.
Reference bottoming power uses continuous module-equivalent sizing. A separately
reported integer-bank design enforces the same finite-stream heat balance.
Cooling, material extrapolation, unmodelled backpressure and finite candidate
coverage remain explicit limitations; numerical tests do not establish physical accuracy.
