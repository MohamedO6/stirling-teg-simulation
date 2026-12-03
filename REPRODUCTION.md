# Reproduction report — manuscript v6 (2026-12-04)
Script: reproduce_check.py (in this package). Method: every headline value in
Tables 3, 4, 6, 8 and the delivered-basis statement was recomputed from the
model code in a fresh process and compared with the manuscript's stated value.

Result: 15/15 checks PASS.
- Benchmark adiabatic: 7.677 kW / 62.378 % (stated 7.68 / 62.38)
- Loss ladder: 6.460 kW / 40.148 % (stated 6.46 / 40.1)
- Table 4: BASE 5.813, A 11.502 kW (229.1 modules), B800 5.432, A+B 11.189 kW
- Table 6 B nets: -1034.2 / -610.3 / -380.6 W (stated -1034 / -610 / -381)
- Delivered basis: BASE 4.418, A 10.107 kW (stated 4.42 / 10.11)
- Table 8 A best: 13.173 kW (stated 13.17)
Pareto front designs were re-verified at full fidelity during revision
(12.88 / 12.25 / 12.16 kW); Figures 2-3 regenerate from fig_v2.py / fig5_v3.py.
Device-level checks: teg_checks.py (balances exact, analytic match exact).
This reproduction establishes implementation consistency and reproducibility.
It does not establish physical accuracy (see manuscript limitations (i)).
