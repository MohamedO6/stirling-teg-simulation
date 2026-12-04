"""Direct-optimisation baseline (s.11): differential evolution on the TRUE
reduced model for A+B max power, bounded budget (10 gen x 6 pop x 6 vars =
360 evaluations), seed fixed. Writes de_result.json."""
import numpy as np, json, time, functools
print = functools.partial(print, flush=True)
from scipy.optimize import differential_evolution
from system2 import base_point, config_B2, bottoming, ua_required, UA_H

def evaluate_point(x, fast=True):
    Th, p, f, NB, dT, Ts = x
    bse = base_point(Th, p, f, 300., 950., fast=fast); e0 = bse["engine"]
    ua0, T_out0 = ua_required(e0["Q_h"], Th)
    P_A0, _ = bottoming(T_out0, Ts, 300.) if T_out0 > Ts else (0.0, 0.0)
    out = {"feas_base": ua0 <= UA_H}
    if int(NB) >= 1:
        bb = config_B2(Th, p, f, 300., 950., dT_int=dT, N_mod=int(NB), fast=fast)
        if not bb.get("feasible", False):
            out.update(W_AB=np.nan, feas_B=False)
        else:
            eB = bb["engine"]; uaB, T_outB = ua_required(eB["Q_h"], Th)
            P_AB, _ = bottoming(T_outB, Ts, 300.) if T_outB > Ts else (0.0, 0.0)
            out.update(W_AB=eB["W_net"] + bb["P_teg"] + P_AB, feas_B=uaB <= UA_H)
    else:
        out.update(W_AB=e0["W_net"] + P_A0, feas_B=out["feas_base"])
    return out

lo = np.array([880., 2.8e6, 25., 0., 2., 400.]); hi = np.array([1020., 6.9e6, 55., 800., 12., 520.])
def neg_ab(x):
    o = evaluate_point(x, fast=True)
    return -o["W_AB"] / 1000. if o.get("feas_B") and np.isfinite(o.get("W_AB", np.nan)) else 50.0
t0 = time.time()
de = differential_evolution(neg_ab, list(zip(lo, hi)), seed=3, maxiter=10, popsize=6, tol=1e-7, polish=False)
print(f"DE A+B baseline: {-de.fun:.2f} kW at {np.round(de.x, 2)} ({time.time()-t0:.0f}s, {de.nfev} evals)")
json.dump({"DE_AB_kW": float(-de.fun), "DE_AB_x": de.x.tolist(), "nfev": int(de.nfev)},
          open("de_result.json", "w"), indent=1)
print("DE DONE")
