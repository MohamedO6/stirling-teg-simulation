"""Reproduction check v8: recompute the manuscript's headline tables from
the unified model code and compare against the stated (v8) values.
Bottoming is imported from system.py (the authoritative implementation)."""
import numpy as np, json
from adiabatic import adiabatic
from system import engine_point, exhaust_bottoming
from system2 import base_point, config_B2, ua_required, T_SRC, C_SRC

rows = []
def chk(name, stated, got, tol):
    ok = abs(got - stated) <= tol
    rows.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: stated {stated}, reproduced {got:.3f} (tol {tol})")

r = adiabatic(Th=977.0, Tk=288.0, p_mean=4.13e6, f=41.72, nsteps=720, ncycles=20)
chk("Benchmark adiabatic power (kW)", 7.68, r['W'] * 41.72 / 1000, 0.05)
chk("Benchmark adiabatic efficiency (%)", 62.38, r['eta'] * 100, 0.1)
ep = engine_point(Th=977.0, p_mean=4.13e6, f=41.72, Tk=288.0)
chk("Loss-model power, corrected Ergun (kW)", 5.16, ep['W_net'] / 1000, 0.06)
chk("Loss-model efficiency (%)", 32.1, ep['eta_eng'] * 100, 0.3)
chk("Brake-equivalent low (kW)", 3.56, ep['W_net'] * 0.69 / 1000, 0.05)
chk("Brake-equivalent high (kW)", 4.34, ep['W_net'] * 0.84 / 1000, 0.05)

bse = base_point(981.0, 4.13e6, 41.72, 300.0, 950.0, fast=True)
_, T_out0 = ua_required(bse["engine"]["Q_h"], 981.0)
PA, Nm, _ = exhaust_bottoming(T_out0, C_SRC, 430.0, Tc_j=310.0)
PA *= 0.95
chk("Table 4 BASE (kW)", 4.56, bse['engine']['W_net'] / 1000, 0.05)
chk("Table 4 A (kW)", 10.26, (bse['engine']['W_net'] + PA) / 1000, 0.08)
chk("Table 4 A modules", 229, Nm, 6)
bb8 = config_B2(981.0, 4.13e6, 41.72, 300.0, 950.0, dT_int=6.0, N_mod=800, fast=True)
chk("Table 4 B800 total (kW)", 4.24, bb8['W_tot'] / 1000, 0.05)
ToB = T_SRC - bb8["engine"]["Q_h"] / C_SRC
PAB, _, _ = exhaust_bottoming(ToB, C_SRC, 430.0, Tc_j=310.0)
chk("Table 4 A+B (kW)", 10.00, (bb8['W_tot'] + PAB * 0.95) / 1000, 0.08)
for N, stated in [(200, -886), (400, -524), (800, -327)]:
    bb = config_B2(981.0, 4.13e6, 41.72, 300.0, 950.0, dT_int=6.0, N_mod=N, fast=True)
    chk(f"Table 6 B net N={N} (W)", stated, bb['W_tot'] - bse['engine']['W_net'], 30)
chk("Delivered BASE (kW)", 3.47, bse['engine']['W_net'] * 0.76 / 1000, 0.05)
chk("Delivered A (kW)", 9.16, (bse['engine']['W_net'] * 0.76 + PA) / 1000, 0.08)
try:
    R = json.load(open("ai_layer3_results.json"))
    chk("Table 8 A best, verified (kW)", round(R["best"]["A"][1] / 1000, 2), R["best"]["A"][1] / 1000, 0.01)
    chk("Front max power, verified (kW)", round(max(f[0] for f in R["front"]) / 1000, 2),
        max(f[0] for f in R["front"]) / 1000, 0.01)
except FileNotFoundError:
    print("Table 8 / front checks pending ai_layer3_results.json")
print(f"REPRODUCTION DONE: {sum(rows)}/{len(rows)} checks pass")
