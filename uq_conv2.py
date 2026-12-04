import numpy as np, system
from system2 import base_point, config_B2, solve_coupled
import system2

class ScaledTEG:
    def __init__(s, base, s_scale, pfac): s.b, s.s, s.pf = base, s_scale, pfac
    def operate(s, Th, Tc, n):
        op = s.b.operate(Th, Tc, n)
        return dict(P=op["P"]*s.s**2*s.pf, Qh=op["Qh"], Qc=op["Qh"]-op["P"]*s.s**2*s.pf, eta=op["eta"])
    def size_for_Q(s, Th, Tc, Q): return s.b.size_for_Q(Th, Tc, Q)

rng = np.random.default_rng(11)
p, f, T_amb, UA_c = 4.13e6, 41.72, 300.0, 950.0
Tk = T_amb + system2.DT_IF + 10.0
for _ in range(3):
    sol = solve_coupled(p, f, Tk, fast=True)
    b0 = base_point(sol["Th"], p, f, T_amb, UA_c, fast=True)
    if abs(b0["Tk"] - Tk) < 0.1: Tk = b0["Tk"]; break
    Tk = b0["Tk"]
Th = sol["Th"]; gains = []
for d in range(90):
    system.EPS_R = rng.uniform(0.93, 0.97)
    sc = rng.uniform(0.95, 1.05); pf = rng.uniform(0.95, 0.98)
    UAx = UA_c * rng.uniform(0.85, 1.15)
    orig = system2.BI2TE3; system2.BI2TE3 = ScaledTEG(orig, sc, pf)
    try:
        bse = base_point(Th, p, f, T_amb, UAx, fast=True)
        bb = config_B2(Th, p, f, T_amb, UAx, dT_int=6.0, N_mod=800, fast=True)
        gains.append(bb["W_tot"] - bse["engine"]["W_net"])
    finally:
        system2.BI2TE3 = orig
    if (d + 1) % 30 == 0:
        g = np.array(gains)
        print(f"n={d+1}: median {np.median(g):+.0f} W, 90% band [{np.percentile(g,5):+.0f}, {np.percentile(g,95):+.0f}], positives {int((g>0).sum())}", flush=True)
system.EPS_R = 0.95
np.save("uq_water_gains.npy", np.array(gains))
print("CONV DONE")
