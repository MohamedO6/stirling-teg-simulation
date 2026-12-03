# Evidence package — Stirling–TEG simulation study (manuscript v5)

Contents: manuscript, model code, datasets, audit, figures.

## Rerun map
- Device verification (energy balance exact, analytic match): `python3 teg_checks.py`
- Segmented-leg property checks: `python3 teg_seg.py`
- Computational audit (benchmark reproduction, balances, dataset integrity, coverage, fidelity): `python3 audit.py` → summary in AUDIT.md
- Reference scenario + regime map + UQ (system2): `python3 system2.py`, `python3 uq_crossover.py`
- Dataset regeneration (220 LHS designs, ~10 min): `.venv/bin/python gen_data2.py` → dataset2.csv
- Surrogates, per-config search, front, Sobol (needs .venv: sklearn/pymoo/SALib): `.venv/bin/python ai_layer2.py`
- Figures: `python3 fig_v2.py` (Fig. 2), `python3 fig5_v3.py` (Fig. 3)

## Key verified values (all reproducible from the above)
- GPU-3 benchmark: adiabatic 7,677 W / 62.38 % (Urieli 8,300 W / 62.5 %); loss ladder 6,460 W / 40.1 % vs experiment 3,958 W / 35.0 %.
- Reference (C_s 150 W/K, UA_H 300 W/K, water): BASE 5.81 kW; A +5.69 → 11.50 kW; B(800) 5.43 kW; A+B 11.19 kW.
- Pareto front (full fidelity, union of candidates): 12.88 kW/12.26 %, 12.25/13.3 %, 12.16/13.9 %.
- UQ: 0/60 positive draws per scenario; replication median stable to ~6 W.
