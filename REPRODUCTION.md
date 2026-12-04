# Reproduction — v8 (corrected models, review round 8)

Run: `python3 reproduce_check.py` — recomputes the manuscript's headline
values from the unified model code in a fresh process and compares them
against the stated v8 values.

**Result: 18/18 PASS** (2026-12-04), including: adiabatic benchmark
7.68 kW / 62.38 %; corrected loss model 5.16 kW / 32.1 %; brake-equivalent
band 3.56–4.34 kW; reference BASE 4.56 / A 10.26 kW (229 modules) /
B800 4.24 / A+B 10.00 kW; B nets −886/−524/−327 W; delivered BASE 3.47 /
A 9.16 kW; verified best A 12.18 kW; verified front maximum 11.87 kW.

Supporting suites: `python3 tests_physics.py` (6 assertion groups, all
pass), `python3 teg_checks.py` (device verification incl. the BVP solver),
`python3 audit.py` (balances, dataset integrity, fidelity −1.48 % fast vs
full at the reference point). Pipeline: gen_data3.py → ai3_fast.py /
sobol3.py / uq2.py → fig_v8.py. Seeds: dataset 123, Sobol 1024-base,
UQ rng 2026, NSGA-II seeds 1–3.
