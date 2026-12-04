"""Dataset v3 (review round 8, sections 8 and 10): LHS over
(Th, p, f, N_B, dT_int, T_stack) under the CORRECTED models.
- Heater feasibility is evaluated PER CONFIGURATION: feas_base from the
  base-cooled engine state, feas_B from the B-inserted engine state.
- Config B infeasibility (array cannot absorb Q_k below the material cap)
  is recorded, never silently composed.
- Bypass is explicit: N_B < 1 module means NO cold-end TEG (the old
  generator's hidden N_B < 20 rule is removed); the optimiser uses the
  same definition.
- Every failed/infeasible sample is logged with its reason.
"""
import numpy as np, time
from scipy.stats import qmc
from system2 import (base_point, config_B2, bottoming, ua_required,
                     T_SRC, C_SRC, UA_H, eta_ref)

T_AMB, UA_C = 300.0, 950.0           # water cooling (main study)
N = 300
sampler = qmc.LatinHypercube(d=6, seed=123)
u = sampler.random(N)
lo = np.array([880., 2.8e6, 25., 0., 2., 400.])
hi = np.array([1020., 6.9e6, 55., 800., 12., 520.])
X = lo + u * (hi - lo)

rows, fails = [], {}
t0 = time.time()
for i, (Th, p, f, NB, dT, Ts) in enumerate(X):
    try:
        bse = base_point(Th, p, f, T_AMB, UA_C, fast=True)
        e0 = bse["engine"]
        ua0, T_out0 = ua_required(e0["Q_h"], Th)
        feas_base = ua0 <= UA_H
        P_A0, _ = bottoming(T_out0, Ts, T_AMB) if T_out0 > Ts else (0.0, 0.0)
        nmod = int(NB)
        if nmod >= 1:
            bb = config_B2(Th, p, f, T_AMB, UA_C, dT_int=dT, N_mod=nmod, fast=True)
            if not bb.get("feasible", False):
                raise RuntimeError("configB_infeasible")
            eB, P_B = bb["engine"], bb["P_teg"]
            uaB, T_outB = ua_required(eB["Q_h"], Th)
            feas_B = uaB <= UA_H
            P_AB, _ = bottoming(T_outB, Ts, T_AMB) if T_outB > Ts else (0.0, 0.0)
        else:                                   # explicit bypass
            eB, P_B, P_AB, feas_B = e0, 0.0, P_A0, feas_base
        W_BASE = e0["W_net"]; W_A = W_BASE + P_A0
        W_B = eB["W_net"] + P_B; W_AB = eB["W_net"] + P_B + P_AB
        Qext_AB = C_SRC * (T_SRC - (T_SRC - eB["Q_h"] / C_SRC))
        rows.append([Th, p, f, NB, dT, Ts, feas_base, feas_B, W_BASE, W_A, W_B, W_AB,
                     e0["W_net"], P_A0, eB["W_net"], P_B, P_AB, eta_ref(W_AB),
                     e0["Q_h"], eB["Q_h"]])
    except Exception as ex:
        key = str(ex).split(":")[0][:40]
        fails[key] = fails.get(key, 0) + 1
        rows.append([Th, p, f, NB, dT, Ts, False, False] + [np.nan] * 12)
    if (i + 1) % 50 == 0:
        print(f"{i+1}/{N} done, {time.time()-t0:.0f}s", flush=True)

cols = ["Th", "p", "f", "NB", "dT", "Ts", "feas_base", "feas_B", "W_BASE", "W_A", "W_B",
        "W_AB", "W_eng0", "P_A", "W_engB", "P_B", "P_AonB", "eta_ref", "Qh0", "QhB"]
arr = np.array(rows, dtype=float)
np.savetxt("dataset3.csv", arr, delimiter=",", header=",".join(cols), comments="")
ok = arr[~np.isnan(arr[:, 8])]
print(f"DONE: {len(ok)}/{N} valid, feas_base {int(ok[:,6].sum())}, feas_B {int(ok[:,7].sum())}, "
      f"failures {fails}, in {time.time()-t0:.0f}s")
