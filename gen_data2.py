"""Dataset v2: LHS over (Th, p, f, N_B, dT_int, T_stack) under the v2 system
model (heater feasibility filter UA_req <= UA_H; fair water cooling).
Each sample evaluates BOTH engine states: base-cooled (for BASE / A) and
with config B inserted (for B / A+B), storing all power components so the
four configurations can be composed and optimised separately."""
import numpy as np, time, sys
from scipy.stats import qmc
from system import engine_point
from system2 import (base_point, config_B2, bottoming, ua_required,
                     T_SRC, C_SRC, UA_H, eta_ref)

T_AMB, UA_C = 300.0, 950.0           # water cooling (main study)
N = 220
sampler = qmc.LatinHypercube(d=6, seed=42)
u = sampler.random(N)
lo = np.array([880., 2.8e6, 25., 0., 2., 400.])
hi = np.array([1020., 6.9e6, 55., 800., 12., 520.])
X = lo + u * (hi - lo)

rows = []
t0 = time.time()
for i, (Th, p, f, NB, dT, Ts) in enumerate(X):
    try:
        bse = base_point(Th, p, f, T_AMB, UA_C, fast=True)
        e0 = bse["engine"]
        ua_req, T_out0 = ua_required(e0["Q_h"], Th)
        feas = ua_req <= UA_H
        P_A0, _ = bottoming(T_out0, Ts, T_AMB) if T_out0 > Ts else (0.0, 0.0)
        if NB >= 20:
            bb = config_B2(Th, p, f, T_AMB, UA_C, dT_int=dT, N_mod=int(NB), fast=True)
            eB, P_B = bb["engine"], bb["P_teg"]
            T_outB = T_SRC - eB["Q_h"] / C_SRC
            P_AB, _ = bottoming(T_outB, Ts, T_AMB) if T_outB > Ts else (0.0, 0.0)
        else:
            eB, P_B, P_AB = e0, 0.0, P_A0
        W_BASE = e0["W_net"]; W_A = W_BASE + P_A0
        W_B = eB["W_net"] + P_B; W_AB = eB["W_net"] + P_B + P_AB
        rows.append([Th, p, f, NB, dT, Ts, feas, W_BASE, W_A, W_B, W_AB,
                     e0["W_net"], P_A0, eB["W_net"], P_B, P_AB, eta_ref(W_AB)])
    except Exception as ex:
        rows.append([Th, p, f, NB, dT, Ts, False] + [np.nan] * 10)
        print(f"sample {i}: FAILED {ex}", flush=True)
    if (i + 1) % 20 == 0:
        print(f"{i+1}/{N} done, {time.time()-t0:.0f}s", flush=True)

cols = ["Th", "p", "f", "NB", "dT", "Ts", "feasible", "W_BASE", "W_A", "W_B",
        "W_AB", "W_eng0", "P_A", "W_engB", "P_B", "P_AonB", "eta_ref"]
arr = np.array(rows, dtype=float)
np.savetxt("dataset2.csv", arr, delimiter=",", header=",".join(cols), comments="")
ok = arr[~np.isnan(arr[:, 7])]
print(f"DONE: {len(ok)}/{N} valid, {int(ok[:,6].sum())} feasible, in {time.time()-t0:.0f}s")
