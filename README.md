# When does a thermoelectric cascade pay? — Stirling–TEG waste-heat recovery simulation study

Simulation study (no physical rebuild) of cascading a thermoelectric generator (TEG) with a
Stirling engine for waste-heat recovery, rebuilt from the authors' earlier school prototype
project into a feasibility-coupled, uncertainty-quantified model study.

**Authors:** Mohamed Tamer Mohamed (Zewail City) and Mohamed Awad Nabieh (E-JUST).

## Version 8 (2026-12-04) — major revision after code-level review

Physics corrections (signed Ergun regenerator friction, rate-form conduction,
BVP-verified TEG solver, per-configuration feasibility, unified sliced
bottoming) moved the benchmark to 5.16 kW / 32.1 % (brake-equivalent band
3.56-4.34 kW brackets the 3,958 W experiment) and the reference point to
BASE 4.56 kW, A +5.69 kW -> 10.26 kW (+125 %), B negative at the median
under expanded UQ (P(gain>0) = 0.12-0.17). Verified optima: A 12.18 kW,
A+B 11.87 kW; six-design Pareto front. Reproduction: 18/18 PASS
(reproduce_check.py); assertion suite tests_physics.py all-pass.
Details: NOTES.md (v8 record), manuscript.md (v8 draft).

## Headline results (all conditional on the stated model and assumptions)

- Engine: Schmidt + five-cell non-ideal adiabatic model of the GPU-3, with an unfitted
  decoupled loss ladder. Adiabatic benchmark reproduced to 0.12 pp efficiency; the loss
  model overpredicts benchmark power by 63% (indicated-vs-brake basis and named unmodelled
  mechanisms — reported in full in the manuscript, Section 4).
- On an 1100 K exhaust stream (Cs = 150 W/K, heater UA = 300 W/K): exhaust-bottoming TEG
  adds +5.69 kW at the reference point; the in-system cold-end placement is a net liability
  at every array size and cooling scenario tested (0/60 positive paired uncertainty draws
  per scenario); bypass was preferable to every equipped design evaluated.
- Screening criterion for rejection-path placement: a TEG pays only if
  eta_TEG * K_array > |dW/dT_k| — missed by a factor of ~6 for Bi2Te3 at near-ambient
  rejection temperatures, and in agreement with the coupled model's classifications at
  every point evaluated.
- Verified Pareto front (full fidelity, union of candidates): three non-dominated A+B
  designs, max power 12.88 kW.

## Rerun map

- `python3 teg_checks.py` — TEG device verification (balances exact, analytic match)
- `python3 audit.py` — computational audit (benchmark, balances, dataset, coverage); see AUDIT.md
- `python3 reproduce_check.py` — recomputes Tables 3/4/6/8 + delivered basis: 15/15 PASS; see REPRODUCTION.md
- `python3 system2.py`, `python3 uq_crossover.py` — system model, regime map, uncertainty propagation
- `.venv` with scikit-learn/pymoo/SALib: `gen_data2.py` (dataset), `ai_layer2.py` (surrogates, search, front, Sobol)
- Figures: `fig_v2.py` (Fig. 2), `fig5_v3.py` (Fig. 3)

## Files

- `manuscript.md` — working draft (v7); `manuscript_submission.md` — submission copy with figures embedded
- `NOTES.md` — full development and revision record; `RESULTS.md` — step-by-step results log
- Model code: `schmidt.py`, `adiabatic.py`, `losses.py`, `teg.py`, `teg_seg.py`, `system.py`, `system2.py`
- Data: `dataset2.csv` (220-design LHS set, 145 feasible), `dataset.csv`, `pareto.csv`

## Known limitations (stated in the manuscript)

Simulation only; engine validated at a single published benchmark point; the cold-end
sensitivity dW/dT_k (~-23 W/K) has no independent experimental anchor yet; PbTe property
data below 500 K are unavailable, so the bottoming harvest carries an unresolved
property-extrapolation uncertainty (tested treatments: 5.47-5.51 kW vs 5.69 kW nominal).
