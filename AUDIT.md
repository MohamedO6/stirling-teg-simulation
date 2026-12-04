# Computational audit — v8 (2026-12-04)

- A1 Adiabatic benchmark: 7,677 W / 62.38 %, charge 1.138 g (published
  8,300 W / 62.5 %, 1.136 g) — verification vs an independent implementation.
- A2 TEG device: analytic checks exact; BVP balance ≈ 9e-4 relative at
  M=80, mesh-independent P; all efficiencies below Carnot.
- A3 System balance at reference: stream-to-heater 15,293 W = engine Q_h
  15,293 W (exact).
- A4 Dataset3: 300 rows, 283 valid, feas_base 179, feas_B 201, 17 recorded
  config-B-infeasible, NaN pattern consistent (17 × 12).
- A5 Property coverage: Bi2Te3 300–550 K in range; PbTe 500–850 K with
  sub-500 K leg portions extrapolated (treatments in manuscript S5.2);
  hot junctions capped at table maxima.
- A6 Fidelity: fast (360-step) vs full (720-step) engine power at the
  reference point: −1.48 %.
- A7 Assertion suite tests_physics.py: ALL TESTS PASSED (Ergun symmetry,
  energy identity, TEG balance/Carnot/mesh, zero edges, bracket rejection,
  B coupling split).

The audit establishes computational reproducibility and internal
consistency. It does not establish physical accuracy; the manuscript's
validation section and limitations state what the model has and has not
been checked against.
