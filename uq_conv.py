import numpy as np, system, system2
from uq_crossover import ScaledTEG
from system2 import base_point, config_B2, solve_coupled
rng = np.random.default_rng(11)
p, f = 4.13e6, 41.72
T_amb, UA_c = 300.0, 950.0
Tk = T_amb + system2.DT_IF + 10.0
for _ in range(3):
    sol = solve_coupled(p, f, Tk, fast=True)
    b0 = base_point(sol["Th"], p, f, T_amb, UA_c, fast=True)
    if abs(b0["Tk"] - Tk) < 0.1: Tk = b0["Tk"]; break
    Tk = b0["Tk"]
Th = sol["Th"]; gains = []
for d in range(120):
    system.EPS_R = rng.uniform(0.93, 0.97)
    s = rng.uniform(0.95, 1.05); pf = rng.uniform(0.95, 0.98)
    UAx = UA_c * rng.uniform(0.85, 1.15)
    orig = system2.BI2TE3; system2.BI2TE3 = ScaledTEG(orig, s, pf)
    try:
        bse = base_point(Th, p, f, T_amb, UAx, fast=True)
        bb = config_B2(Th, p, f, T_amb, UAx, dT_int=6.0, N_mod=800, fast=True)
        gains.append(bb["W_tot"] - bse["engine"]["W_net"])
    finally:
        system2.BI2TE3 = orig
system.EPS_R = 0.95
g = np.array(gains); np.save("uq_water_gains.npy", g)
for n in (30, 60, 120):
    gg = g[:n]
    print(f"n={n}: median {np.median(gg):+.0f} W, 90% band [{np.percentile(gg,5):+.0f}, {np.percentile(gg,95):+.0f}], positives {int((gg>0).sum())}", flush=True)
print("CONV DONE")
