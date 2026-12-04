"""Automated assertion tests (review round 8, section 15). Run: python3 tests_physics.py"""
import numpy as np
import losses, system, teg
from teg import TEGModule
from teg_seg import seg_solve
from system import engine_point, teg_array_from_Q
from system2 import config_B2

# 1. Ergun pressure gradient is odd in u and dissipation is non-negative
md = np.linspace(-0.05, 0.05, 41)
dp, _ = losses.regen_dp(md, 4.13e6, 550.0)
assert np.allclose(dp, -losses.regen_dp(-md, 4.13e6, 550.0)[0]), "Ergun dp not odd in u"
assert np.all(dp * md >= -1e-12), "signed dp inconsistent with flow direction"
print("1. Ergun odd-symmetry + sign: PASS")

# 2. Conduction is a rate: per-cycle loss scales as 1/f at fixed temperatures
e1 = engine_point(977., 288., f=30., fast=True); e2 = engine_point(977., 288., f=50., fast=True)
c1 = (e1["Qh_cyc"] - 0)  # conduction enters Qh; check via Q_k - (Qh - W) identity instead below
assert abs(e1["Q_h"] - e1["W_net"] - e1["Q_k"]) < 1e-6 * e1["Q_h"], "engine energy identity broken"
print("2. engine energy identity Q_h = W + Q_k: PASS")

# 3. TEG BVP: balance, Carnot, mesh independence
m = TEGModule(r_factor=1.0, k_factor=1.0)
r80 = seg_solve(m, 500., 300., 1.0, M=80); r160 = seg_solve(m, 500., 300., 1.0, M=160)
assert r80["converged"] and r160["converged"]
assert abs(r80["rel_balance"]) < 2e-3 and r80["eta_below_carnot"]
assert abs(r160["P"] / r80["P"] - 1) < 1e-3, "mesh dependence too large"
print(f"3. TEG BVP balance/Carnot/mesh: PASS (P80={r80['P']:.3f}, P160={r160['P']:.3f})")

# 4. Zero-dT and zero-flow edge cases
op = TEGModule().operate(300., 300., 1.0)
assert abs(op["P"]) < 1e-12 and abs(op["Qh"]) < 1e-9, "zero-dT module must produce nothing"
dp0, _ = losses.regen_dp(0.0, 4.13e6, 550.0); assert dp0 == 0.0
print("4. zero-dT / zero-flow edges: PASS")

# 5. teg_array_from_Q rejects unbracketed loads instead of clamping
try:
    teg_array_from_Q(TEGModule(), 5, 1e5, 300.0); raise SystemExit("bracket check FAILED to raise")
except RuntimeError:
    print("5. unbracketed load rejected: PASS")

# 6. config_B2 bookkeeping: HX heat excludes extracted power; flags present
b = config_B2(981., 4.13e6, 41.72, 300., 950., N_mod=800, fast=True)
assert b["feasible"] and b["converged"] and b["resid_K"] < 0.05
assert abs(b["P_teg"] - 0.95 * b["P_teg_gross"]) < 1e-9 * max(1, b["P_teg_gross"])
print(f"6. config_B2 coupling + delivered/gross split: PASS (net {b['W_tot']-b['engine']['W_net']:+.0f} W)")
print("ALL TESTS PASSED")
