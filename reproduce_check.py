"""Independent reproduction check: recompute the manuscript's headline tables
from the model code and compare against the stated values."""
import numpy as np
from adiabatic import adiabatic
from system import engine_point, BI2TE3, PBTE
from system2 import base_point, config_B2, ua_required, T_SRC, C_SRC

def bottoming_v3(T_in_s, T_stack, Tc_j=310.0, approach=12.0, dTs=20.0, cap_hot=850.0):
    P, N, T = 0.0, 0.0, T_in_s
    while T > T_stack + 0.5:
        t2 = max(T - dTs, T_stack)
        T_lm = (T - t2) / np.log(T / t2)
        Tj = T_lm - approach
        mod = PBTE if Tj >= 560.0 else BI2TE3
        op = mod.operate(min(Tj, cap_hot), Tc_j, 1.0)
        n = C_SRC * (T - t2) / op["Qh"]
        P += n * op["P"]; N += n; T = t2
    return P * 0.95, N

rows = []
def chk(name, stated, got, tol):
    ok = abs(got - stated) <= tol
    rows.append((name, stated, got, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: stated {stated}, reproduced {got:.3f} (tol {tol})")

r = adiabatic(Th=977.0, Tk=288.0, p_mean=4.13e6, f=41.72, nsteps=720, ncycles=20)
chk("Benchmark adiabatic power (kW)", 7.68, r['W']*41.72/1000, 0.05)
chk("Benchmark adiabatic efficiency (%)", 62.38, r['eta']*100, 0.1)
ep = engine_point(Th=977.0, p_mean=4.13e6, f=41.72, Tk=288.0)
chk("Loss-ladder power (kW)", 6.46, ep['W_net']/1000, 0.08)
chk("Loss-ladder efficiency (%)", 40.1, ep['eta_eng']*100, 0.3)

bse = base_point(981.0, 4.13e6, 41.72, 300.0, 950.0, fast=True)
_, T_out0 = ua_required(bse["engine"]["Q_h"], 981.0)
PA, Nm = bottoming_v3(T_out0, 430.0)
chk("Table 4 BASE (kW)", 5.81, bse['engine']['W_net']/1000, 0.06)
chk("Table 4 A (kW)", 11.50, (bse['engine']['W_net']+PA)/1000, 0.08)
chk("Table 4 A modules", 229, Nm, 6)
bb8 = config_B2(981.0, 4.13e6, 41.72, 300.0, 950.0, dT_int=6.0, N_mod=800, fast=True)
chk("Table 4 B800 (kW)", 5.43, bb8['W_tot']/1000, 0.06)
ToB = T_SRC - bb8["engine"]["Q_h"] / C_SRC
PAB, _ = bottoming_v3(ToB, 430.0)
chk("Table 4 A+B (kW)", 11.19, (bb8['W_tot']+PAB)/1000, 0.08)
for N, stated in [(200, -1034), (400, -610), (800, -381)]:
    bb = config_B2(981.0, 4.13e6, 41.72, 300.0, 950.0, dT_int=6.0, N_mod=N, fast=True)
    chk(f"Table 6 B net N={N} (W)", stated, bb['W_tot']-bse['engine']['W_net'], 25)
chk("Delivered BASE (kW)", 4.42, bse['engine']['W_net']*0.76/1000, 0.05)
chk("Delivered A (kW)", 10.11, (bse['engine']['W_net']*0.76+PA)/1000, 0.08)
bA = base_point(910.0, 6.89e6, 34.4, 300.0, 950.0, fast=True)
_, ToA = ua_required(bA["engine"]["Q_h"], 910.0)
PAA, _ = bottoming_v3(ToA, 400.0)
chk("Table 8 A best (kW)", 13.17, (bA['engine']['W_net']+PAA)/1000, 0.1)
print("REPRODUCTION DONE:", sum(r[3] for r in rows), "/", len(rows), "checks pass")
