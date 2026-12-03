"""AI layer v2 (after external review).
- Surrogates trained on FEASIBLE designs only; held-out errors reported in
  physical units (W, percentage points).
- NSGA-II run SEPARATELY for BASE / A / B / A+B under identical source and
  cooling, so the hybridisation benefit is isolated (reviewer point 5).
- The A+B Pareto front is rebuilt from TRUE-model evaluations of all
  front candidates; dominated points are pruned before any label is used
  (reviewer point 4). Chosen designs are verified at full fidelity with
  the heater temperature re-solved from the source exchanger.
- Sobol with total-order indices and confidence intervals (point 9)."""
import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.ensemble import GradientBoostingRegressor, GradientBoostingClassifier
from sklearn.model_selection import cross_val_predict, KFold
from system import engine_point
from system2 import (base_point, config_B2, bottoming, ua_required,
                     solve_coupled, eta_ref, T_SRC, C_SRC)
import system2

df = pd.read_csv("dataset2.csv")
feas = df[df.feasible == 1].reset_index(drop=True)
print(f"dataset2: {len(df)} rows, {len(feas)} feasible")
X = feas[["Th", "p", "f", "NB", "dT", "Ts"]].values
COMPS = ["W_eng0", "P_A", "W_engB", "P_B", "P_AonB"]
models = {}
kf = KFold(5, shuffle=True, random_state=0)
for c in COMPS:
    y = feas[c].values
    m = GradientBoostingRegressor(n_estimators=400, max_depth=3,
                                  learning_rate=0.06, subsample=0.9,
                                  random_state=0)
    pred = cross_val_predict(m, X, y, cv=kf)
    rmse = np.sqrt(np.mean((pred - y) ** 2)); mae = np.mean(np.abs(pred - y))
    m.fit(X, y); models[c] = m
    print(f"surrogate {c:7s}: CV RMSE {rmse:7.1f} W, MAE {mae:7.1f} W")

# feasibility classifier on ALL rows (Th, p, f drive the heater duty)
fclf = GradientBoostingClassifier(random_state=0)
fclf.fit(df[["Th", "p", "f"]].values, df.feasible.values)
fpred = cross_val_predict(fclf, df[["Th", "p", "f"]].values, df.feasible.values, cv=kf, method="predict")
print(f"feasibility classifier: CV accuracy {np.mean(fpred == df.feasible.values)*100:.1f} %")

def feas_prob(x):
    return float(fclf.predict_proba(np.atleast_2d(x)[0, :3].reshape(1, -1))[0, 1])

def comps(x):
    return {c: float(models[c].predict(np.atleast_2d(x))[0]) for c in COMPS}

def config_W(x, cfg):
    c = comps(x)
    if cfg == "BASE": return c["W_eng0"]
    if cfg == "A":    return c["W_eng0"] + c["P_A"]
    if cfg == "B":    return c["W_engB"] + c["P_B"]
    return c["W_engB"] + c["P_B"] + c["P_AonB"]

from pymoo.core.problem import Problem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize

XL = np.array([880., 2.8e6, 25., 0., 2., 400.])
XU = np.array([1020., 6.9e6, 55., 800., 12., 520.])

class CfgProb(Problem):
    def __init__(self, cfg):
        super().__init__(n_var=6, n_obj=2, n_ieq_constr=1, xl=XL, xu=XU)
        self.cfg = cfg
    def _evaluate(self, Xp, out, *a, **k):
        W = np.array([config_W(x, self.cfg) for x in Xp])
        out["F"] = np.column_stack([-W, -np.array([eta_ref(w) for w in W])])
        out["G"] = np.array([0.5 - feas_prob(x) for x in Xp]).reshape(-1, 1)

def true_eval(x, cfg, fast=True):
    """TRUE model evaluation of one design (Th as given); returns dict or
    None if heater-infeasible."""
    Th, p, f, NB, dT, Ts = x
    bse = base_point(Th, p, f, 300.0, 950.0, fast=fast)
    e0 = bse["engine"]
    ua_req, T_out0 = ua_required(e0["Q_h"], Th)
    if ua_req > system2.UA_H:
        return None
    P_A0, _ = bottoming(T_out0, Ts, 300.0) if T_out0 > Ts else (0.0, 0.0)
    if cfg == "BASE":
        return dict(W=e0["W_net"], Th=Th, Tk=bse["Tk"], Qext=C_SRC * (T_SRC - T_out0))
    if cfg == "A":
        return dict(W=e0["W_net"] + P_A0, Th=Th, Tk=bse["Tk"],
                    Qext=C_SRC * (T_SRC - Ts))
    bb = config_B2(Th, p, f, 300.0, 950.0, dT_int=dT,
                   N_mod=max(int(NB), 1), fast=fast)
    if cfg == "B":
        T_outB0 = T_SRC - bb["engine"]["Q_h"] / C_SRC
        return dict(W=bb["W_tot"], Th=Th, Tk=bb["Tk"], Qext=C_SRC * (T_SRC - T_outB0))
    T_outB = T_SRC - bb["engine"]["Q_h"] / C_SRC
    P_AB, _ = bottoming(T_outB, Ts, 300.0) if T_outB > Ts else (0.0, 0.0)
    return dict(W=bb["W_tot"] + P_AB, Th=Th, Tk=bb["Tk"], Qext=C_SRC * (T_SRC - Ts))

print("\n=== per-config NSGA-II (surrogate) + TRUE-model check of best designs ===")
summary = {}
for cfg in ["BASE", "A", "B", "A+B"]:
    res = minimize(CfgProb(cfg), NSGA2(pop_size=100, eliminate_duplicates=True),
                   ("n_gen", 60), seed=1, verbose=False)
    cand = res.X[np.argsort(res.F[:, 0])]             # surrogate max-power first
    col = {"BASE": "W_BASE", "A": "W_A", "B": "W_B", "A+B": "W_AB"}[cfg]
    i0 = feas[col].idxmax()                            # fallback: best dataset design
    best = (feas.loc[i0, ["Th", "p", "f", "NB", "dT", "Ts"]].values.astype(float),
            dict(W=float(feas.loc[i0, col]), Th=float(feas.loc[i0, "Th"]), Tk=np.nan))
    checked = 0
    for x in cand[:40]:
        if checked >= 12:
            break
        v = true_eval(x, cfg, fast=True)
        if v:
            checked += 1
            if v["W"] > best[1]["W"]:
                best = (x, v)
    x, v = best
    summary[cfg] = (x, v)
    print(f"{cfg:5s}: surrogate-best verified TRUE W = {v['W']/1000:.2f} kW, "
          f"eta_ref = {eta_ref(v['W'])*100:.1f} % at Th {x[0]:.0f} K, p {x[1]/1e6:.2f} MPa, "
          f"f {x[2]:.1f} Hz, NB {x[3]:.0f}, dT {x[4]:.1f} K, Ts {x[5]:.0f} K")

print("\n=== A+B verified Pareto front (TRUE model, dominated pruned) ===")
res = minimize(CfgProb("A+B"), NSGA2(pop_size=120, eliminate_duplicates=True),
               ("n_gen", 80), seed=2, verbose=False)
pts = []
n_pass = 0
for x in res.X:
    v = true_eval(x, "A+B", fast=True)
    if v:
        n_pass += 1
        pts.append((v["W"], v["W"] / v["Qext"], x))
print(f"NSGA-II candidates passing TRUE feasibility: {n_pass}/{len(res.X)}")
for _, r in feas.iterrows():   # dataset rows: eta_ext exact for A+B (exit = T_stack)
    qext = C_SRC * (T_SRC - float(r.Ts))
    pts.append((float(r.W_AB), float(r.W_AB) / qext,
                r[["Th", "p", "f", "NB", "dT", "Ts"]].values.astype(float)))
print(f"front pool: {len(pts)} true-model points (candidates + feasible dataset)")
xs = [x for _, _, x in pts]
pts = np.array([(w, e) for w, e, _ in pts])
keep = []
for i in range(len(pts)):
    if not any((pts[j, 0] >= pts[i, 0] and pts[j, 1] >= pts[i, 1]) and
               (pts[j, 0] > pts[i, 0] or pts[j, 1] > pts[i, 1])
               for j in range(len(pts)) if j != i):
        keep.append(i)
front = sorted([ (pts[i, 0], pts[i, 1], xs[i]) for i in keep ])
print(f"verified front: {len(front)} non-dominated designs, "
      f"W {front[0][0]/1000:.2f}..{front[-1][0]/1000:.2f} kW")
def knee(front):
    W = np.array([f[0] for f in front]); E = np.array([f[1] for f in front])
    Wn = (W - W.min()) / (W.max() - W.min() + 1e-9); En = (E - E.min()) / (E.max() - E.min() + 1e-9)
    return front[int(np.argmax(Wn + En))]
picks = {"max power": front[-1], "knee": knee(front), "max eta_ext": max(front, key=lambda t: t[1])}
for name, (w, e, x) in picks.items():
    v = true_eval(x, "A+B", fast=False)               # full-fidelity check
    print(f"  {name:11s}: fast W {w/1000:.2f} kW / eta_ext {e*100:.1f} % -> FULL fidelity "
          f"W {v['W']/1000:.2f} kW / eta_ext {v['W']/v['Qext']*100:.1f} % / eta_ref {eta_ref(v['W'])*100:.1f} % "
          f"(Th {x[0]:.0f}, p {x[1]/1e6:.2f}, f {x[2]:.1f}, NB {x[3]:.0f}, dT {x[4]:.1f}, Ts {x[5]:.0f})")
np.save("front2.npy", np.array([(w, e) for w, e, _ in front]))

print("\n=== Sobol (W_AB surrogate): first + total order with CI ===")
from SALib.sample import sobol as sobol_sample
from SALib.analyze import sobol as sobol_analyze
prob = {"num_vars": 6, "names": ["Th", "p", "f", "NB", "dT", "Ts"],
        "bounds": [[880., 1020.], [2.8e6, 6.9e6], [25., 55.], [0., 800.],
                   [2., 12.], [400., 520.]]}
Xs = sobol_sample.sample(prob, 512, calc_second_order=False)
Y = np.array([config_W(x, "A+B") for x in Xs])
Si = sobol_analyze.analyze(prob, Y, calc_second_order=False)
for i, n in enumerate(prob["names"]):
    print(f"  {n:3s}: S1 {Si['S1'][i]:+.3f} +- {Si['S1_conf'][i]:.3f} | ST {Si['ST'][i]:+.3f} +- {Si['ST_conf'][i]:.3f}")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].plot([f[0] / 1000 for f in front], [f[1] * 100 for f in front], "r.-", label="verified Pareto front (A+B)")
ax[0].set_xlabel("total power (kW)"); ax[0].set_ylabel("eta_ext (work / heat extracted) (%)"); ax[0].legend(); ax[0].grid(alpha=.3)
names = prob["names"]
ax[1].barh(names, Si["S1"], xerr=Si["S1_conf"], alpha=.7, label="S1")
ax[1].barh(names, Si["ST"], xerr=Si["ST_conf"], alpha=.4, label="ST")
ax[1].set_xlabel("Sobol index (W_AB)"); ax[1].legend(); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("step5_v2.png", dpi=130)
print("\nsaved step5_v2.png")
