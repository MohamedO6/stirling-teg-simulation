# Computational audit — Stirling–TEG study (2026-12-04, review round 3, point 7)
Script: audit.py (rerunnable). Results:
- A1 Benchmark reproduction: adiabatic W 7,677 W (published spread 7.4–8.3 kW), eta 62.38 % (Urieli 62.5 %), charge mass 1.138 g (published 1.136 g). PASS
- A2 TEG device suite (teg_checks.py): energy balance residual ~1e-14 W; constant-property device matches analytic Voc^2/4R exactly (16.4308 W both). PASS
- A3 System balance at reference: stream heat to heater 15,330 W = engine Q_h 15,330 W (exact). PASS
- A4 Dataset integrity: 220 rows, 145 feasible, 0 NaNs, design ranges as specified. PASS
- A5 Property coverage: Bi2Te3 table 300–550 K covers its junctions; PbTe table 500–850 K — bottoming legs span to 310 K (cold portion below table; treatments quantified in manuscript S3.5/S5.2) and hot junctions are capped at the 850 K table maximum. DISCLOSED, sensitivity quantified.
- A6 Fidelity: Table 8 A-design engine at full fidelity vs reduced-fidelity bias statement (−1.24 % in power) — see audit.py output log.
- Front union (round 3, point 2): all three front designs re-verified at FULL fidelity with bottoming v3: 12.88 kW/12.26 %, 12.25/13.3 %, 12.16/13.9 % — mutually non-dominated.
