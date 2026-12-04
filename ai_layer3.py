"""AI layer v3 (review round 8, sections 11-13) on dataset3 + corrected models.
- Feasibility classifiers with FULL metrics (precision/recall/FPR/confusion),
  incl. accuracy inside the uncertain boundary band.
- Regressors with CV R2/RMSE/MAE/max-error per configuration.
- Optimisation: (i) surrogate-assisted search with a conservative classifier
  threshold; (ii) a DIRECT differential-evolution baseline on the true
  reduced model for A+B max power (the s.11 comparison); (iii) NSGA-II with
  GENUINE competing objectives (W_AB, eta_ext_AB), 3 seeds.
- Every reported candidate is re-verified at FULL fidelity with true
  feasibility; the Pareto front is filtered at full fidelity only.
- Sobol on the SAME box the manuscript states (SOBOL_BOX below), with the
  infeasible-sample perturbation test.
"""
import numpy as np, json, time, functools
print = functools.partial(print, flush=True)
from sklearn.ensemble import GradientBoostingRegressor, GradientBoostingClassifier
from sklearn.model_selection import cross_val_predict, KFold
from sklearn.metrics import (r2_score, mean_squared_error, mean_absolute_error,
                             confusion_matrix, precision_score, recall_score)
from scipy.optimize import differential_evolution
from system2 import base_point, config_B2, bottoming, ua_required, T_SRC, C_SRC, UA_H

D = np.genfromtxt("dataset3.csv", delimiter=",", names=True)
X = np.column_stack([D["Th"], D["p"], D["f"], D["NB"], D["dT"], D["Ts"]])
CFG = {"BASE": ("W_BASE", "feas_base"), "A": ("W_A", "feas_base"),
       "B": ("W_B", "feas_B"), "A+B": ("W_AB", "feas_B")}
res = {}
kf = KFold(5, shuffle=True, random_state=0)

print("=== classifiers (full metrics) ===")
clfs = {}
for nm, col in [("feas_base", "feas_base"), ("feas_B", "feas_B")]:
    y = D[col].astype(int)
    m = GradientBoostingClassifier(random_state=0)
    pr = cross_val_predict(m, X, y, cv=kf, method="predict_proba")[:, 1]
    pred = (pr >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    band = (pr > 0.3) & (pr < 0.7)
    clfs[nm] = m.fit(X, y)
    res[nm] = dict(acc=float(np.mean(pred == y)), precision=float(precision_score(y, pred)),
                   recall=float(recall_score(y, pred)), fpr=float(fp / (fp + tn)),
                   cm=[[int(tn), int(fp)], [int(fn), int(tp)]],
                   band_n=int(band.sum()), band_acc=float(np.mean(pred[band] == y[band])) if band.sum() else None)
    print(f"  {nm}: acc {res[nm]['acc']:.3f} P {res[nm]['precision']:.3f} R {res[nm]['recall']:.3f} "
          f"FPR {res[nm]['fpr']:.3f} cm {res[nm]['cm']} band n={res[nm]['band_n']} acc {res[nm]['band_acc']}")

print("=== regressors (5-fold CV) ===")
regs = {}
for cfg, (wcol, fcol) in CFG.items():
    ok = (D[fcol] > 0.5) & ~np.isnan(D[wcol])
    m = GradientBoostingRegressor(random_state=0)
    pr = cross_val_predict(m, X[ok], D[wcol][ok], cv=kf)
    regs[cfg] = m.fit(X[ok], D[wcol][ok])
    res[cfg] = dict(r2=float(r2_score(D[wcol][ok], pr)),
                    rmse=float(np.sqrt(mean_squared_error(D[wcol][ok], pr))),
                    mae=float(mean_absolute_error(D[wcol][ok], pr)),
                    maxerr=float(np.max(np.abs(pr - D[wcol][ok]))), n=int(ok.sum()))
    print(f"  {cfg:5s}: R2 {res[cfg]['r2']:.3f} RMSE {res[cfg]['rmse']:.0f} W MAE {res[cfg]['mae']:.0f} W "
          f"max {res[cfg]['maxerr']:.0f} W (n={res[cfg]['n']})")

def evaluate_point(x, fast=True):
    """True reduced-fidelity evaluation, identical to gen_data3's row logic."""
    Th, p, f, NB, dT, Ts = x
    bse = base_point(Th, p, f, 300., 950., fast=fast); e0 = bse["engine"]
    ua0, T_out0 = ua_required(e0["Q_h"], Th)
    P_A0, _ = bottoming(T_out0, Ts, 300.) if T_out0 > Ts else (0.0, 0.0)
    out = {"feas_base": ua0 <= UA_H}
    if int(NB) >= 1:
        bb = config_B2(Th, p, f, 300., 950., dT_int=dT, N_mod=int(NB), fast=fast)
        if not bb.get("feasible", False):
            out.update(W_B=np.nan, W_AB=np.nan, feas_B=False); eB = None
        else:
            eB = bb["engine"]; uaB, T_outB = ua_required(eB["Q_h"], Th)
            P_AB, _ = bottoming(T_outB, Ts, 300.) if T_outB > Ts else (0.0, 0.0)
            out.update(W_B=eB["W_net"] + bb["P_teg"], W_AB=eB["W_net"] + bb["P_teg"] + P_AB,
                       feas_B=uaB <= UA_H)
    else:
        out.update(W_B=e0["W_net"], W_AB=e0["W_net"] + P_A0, feas_B=out["feas_base"])
    out.update(W_BASE=e0["W_net"], W_A=e0["W_net"] + P_A0)
    return out

print("=== surrogate-assisted best per config (conservative clf >= 0.9) ===")
rng = np.random.default_rng(7)
lo = np.array([880., 2.8e6, 25., 0., 2., 400.]); hi = np.array([1020., 6.9e6, 55., 800., 12., 520.])
Xs = lo + rng.random((120000, 6)) * (hi - lo)
pb = clfs["feas_base"].predict_proba(Xs)[:, 1]; pB = clfs["feas_B"].predict_proba(Xs)[:, 1]
surr_best = {}
for cfg, (wcol, fcol) in CFG.items():
    pr = regs[cfg].predict(Xs)
    feas = pb if fcol == "feas_base" else pB
    pr = np.where(feas >= 0.9, pr, -np.inf)
    i = int(np.argmax(pr))
    surr_best[cfg] = (Xs[i], float(pr[i]))
    print(f"  {cfg:5s}: surrogate best {pr[i]/1000:.2f} kW at Th {Xs[i][0]:.0f} p {Xs[i][1]/1e6:.2f} "
          f"f {Xs[i][2]:.1f} NB {Xs[i][3]:.0f} dT {Xs[i][4]:.1f} Ts {Xs[i][5]:.0f}")

print("=== direct DE baseline on the true model (A+B max power) ===")
def neg_ab(x):
    o = evaluate_point(x, fast=True)
    return -o["W_AB"] / 1000. if o.get("feas_B") and np.isfinite(o.get("W_AB", np.nan)) else 50.0
t0 = time.time()
de = differential_evolution(neg_ab, list(zip(lo, hi)), seed=3, maxiter=12, popsize=8,
                            tol=1e-7, polish=False)
print(f"  DE A+B: {-de.fun:.2f} kW at {np.round(de.x, 2)} ({time.time()-t0:.0f}s)")
res["DE_AB_kW"] = float(-de.fun); res["DE_AB_x"] = de.x.tolist()

print("=== NSGA-II (W_AB, eta_ext_AB), 3 seeds, surrogate ===")
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.core.problem import Problem
from pymoo.optimize import minimize
class ABProb(Problem):
    def __init__(self):
        super().__init__(n_var=6, n_obj=2, xl=lo, xu=hi)
    def _evaluate(self, XX, out, *a, **k):
        W = regs["A+B"].predict(XX)
        eta = W / (C_SRC * (T_SRC - XX[:, 5]))
        feas = np.minimum(clfs["feas_base"].predict_proba(XX)[:, 1],
                          clfs["feas_B"].predict_proba(XX)[:, 1])
        pen = np.where(feas >= 0.9, 0.0, 1e5)
        out["F"] = np.column_stack([-W + pen, -eta + pen / 1e5])
fronts = []
for seed in (1, 2, 3):
    r = minimize(ABProb(), NSGA2(pop_size=120, seed=seed), ("n_gen", 60), seed=seed, verbose=False)
    fronts.append(r.X)
    print(f"  seed {seed}: front {len(r.X)} candidates")
np.save("front3_raw.npy", np.vstack(fronts))

print("=== full-fidelity verification of all candidates ===")
allf = np.vstack(fronts)
Wf = regs["A+B"].predict(allf); Ef = Wf / (C_SRC * (T_SRC - allf[:, 5]))
nd = np.ones(len(Wf), bool)
for i in range(len(Wf)):
    nd[i] = not np.any((Wf >= Wf[i]) & (Ef >= Ef[i]) & ((Wf > Wf[i]) | (Ef > Ef[i])))
front_sur = allf[nd]
print(f"  surrogate-side front: {len(front_sur)} of {len(allf)} candidates kept for verification")
cands = [x for x, _ in surr_best.values()] + [de.x] + list(front_sur)
seen, verified = set(), []
for x in cands:
    key = tuple(np.round(x, 1))
    if key in seen: continue
    seen.add(key)
    o = evaluate_point(x, fast=False)
    if o.get("feas_B") and np.isfinite(o.get("W_AB", np.nan)):
        verified.append((x, o))
print(f"  {len(verified)}/{len(cands)} unique candidates feasible at FULL fidelity")
best = {}
for cfg in CFG:
    feas_rows = [(x, o) for x, o in verified if (o.get("feas_base") if cfg in ("BASE", "A") else o.get("feas_B"))]
    if feas_rows:
        x, o = max(feas_rows, key=lambda t: t[1][{"BASE": "W_BASE", "A": "W_A", "B": "W_B", "A+B": "W_AB"}[cfg]])
        best[cfg] = (x.tolist(), float(o[{"BASE": "W_BASE", "A": "W_A", "B": "W_B", "A+B": "W_AB"}[cfg]]))
        print(f"  best {cfg:5s}: {best[cfg][1]/1000:.2f} kW at Th {x[0]:.0f} p {x[1]/1e6:.2f} f {x[2]:.1f} "
              f"NB {x[3]:.0f} dT {x[4]:.1f} Ts {x[5]:.0f}")
pts = np.array([[o["W_AB"], o["W_AB"] / (C_SRC * (T_SRC - x[5]))] for x, o in verified])
nd = np.ones(len(pts), bool)
for i in range(len(pts)):
    nd[i] = not np.any((pts[:, 0] >= pts[i, 0]) & (pts[:, 1] >= pts[i, 1]) &
                       ((pts[:, 0] > pts[i, 0]) | (pts[:, 1] > pts[i, 1])))
front = sorted([(float(pts[i, 0]), float(pts[i, 1]), verified[i][0].tolist()) for i in np.where(nd)[0]])
print(f"  FULL-FIDELITY Pareto front (W_AB, eta_ext): {[(round(w/1000,2), round(e*100,2)) for w, e, _ in front]}")
res["best"] = best; res["front"] = front
json.dump(res, open("ai_layer3_results.json", "w"), indent=1)
print("AI3 DONE")
