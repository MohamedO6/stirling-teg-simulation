"""LEGACY -- v1 AI layer (system v1). Superseded in review round 8; kept for the record, not used by the v8 pipeline."""
"""
Step 5 - AI layer: surrogate model of the coupled A+B system, NSGA-II
multi-objective optimisation (max power vs max system efficiency), Sobol
sensitivity, and - critically - verification of the optimiser's chosen
designs against the TRUE full-fidelity physics model.
Run with the venv python (sklearn / pymoo / SALib).
"""
import numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import cross_val_score
import system as S

NAMES = ["Th", "pm", "f", "NB", "dT", "Ts"]
XL = np.array([880., 2.8e6, 25., 0., 2., 400.])
XU = np.array([1020., 6.9e6, 55., 800., 12., 520.])

df = pd.read_csv("dataset.csv").dropna()
print(f"dataset: {len(df)} valid samples")
X = df[NAMES].values
mW = GradientBoostingRegressor(n_estimators=400, max_depth=3, learning_rate=0.06, subsample=0.9, random_state=0)
mE = GradientBoostingRegressor(n_estimators=400, max_depth=3, learning_rate=0.06, subsample=0.9, random_state=0)
for name, mdl, y in [("W_tot", mW, df["W_tot"].values), ("eta_sys", mE, df["eta_sys"].values)]:
    r2 = cross_val_score(mdl, X, y, cv=5, scoring="r2")
    mdl.fit(X, y)
    print(f"surrogate {name}: 5-fold CV R^2 = {r2.mean():.4f} +- {r2.std():.4f}")

# ---------------- NSGA-II on the surrogate ----------------
from pymoo.core.problem import Problem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize

class SurrogateProblem(Problem):
    def __init__(self):
        super().__init__(n_var=6, n_obj=2, xl=XL, xu=XU)
    def _evaluate(self, Xq, out, *a, **k):
        out["F"] = np.column_stack([-mW.predict(Xq), -mE.predict(Xq)])

res = minimize(SurrogateProblem(), NSGA2(pop_size=120), ("n_gen", 80), seed=1, verbose=False)
PX, PF = res.X, -res.F          # PF: (W_tot, eta) both maximised
order = np.argsort(PF[:, 0]); PX, PF = PX[order], PF[order]
print(f"\nPareto front: {len(PF)} designs, W {PF[:,0].min()/1000:.2f}..{PF[:,0].max()/1000:.2f} kW, "
      f"eta {PF[:,1].min()*100:.1f}..{PF[:,1].max()*100:.1f} %")
np.savetxt("pareto.csv", np.column_stack([PX, PF]), delimiter=",",
           header="Th,pm,f,NB,dT,Ts,W_tot,eta_sys", comments="")

# ---------------- verify chosen designs on the TRUE model ----------------
def true_eval(x, fast=False):
    Th, pm, f, NB, dT, Ts = x
    if NB >= 20:
        b = S.config_B(Th, pm, f, 300.0, dT_int=dT, N_mod=int(round(NB)), fast=fast)
        eng, W_run = b["engine"], b["W_tot"]
    else:
        eng = S.engine_point(Th, 310.0, pm, f, fast=fast)
        W_run = eng["W_net"]
    T_e1 = 1100.0 - eng["Q_h"] / 45.0
    P_A = S.exhaust_bottoming(T_e1, 45.0, Ts)[0] if T_e1 > Ts + 20 else 0.0
    W_tot = W_run + P_A
    return W_tot, W_tot / (45.0 * (1100.0 - Ts))

Fn = (PF - PF.min(0)) / (PF.max(0) - PF.min(0))
knee_i = int(np.argmin(np.linalg.norm(1 - Fn, axis=1)))
picks = {"max power": int(np.argmax(PF[:, 0])), "knee": knee_i, "max efficiency": int(np.argmax(PF[:, 1]))}
print("\nVerification of optimiser-chosen designs (surrogate -> TRUE full-fidelity model):")
for label, i in picks.items():
    x = PX[i]
    Wt, et = true_eval(x, fast=False)
    print(f"  {label:14s}: Th {x[0]:.0f} K, pm {x[1]/1e6:.2f} MPa, f {x[2]:.1f} Hz, N_B {x[3]:.0f}, "
          f"dT {x[4]:.1f} K, Tstack {x[5]:.0f} K")
    print(f"                  surrogate W {PF[i,0]/1000:.2f} kW / eta {PF[i,1]*100:.1f} %  ->  "
          f"TRUE W {Wt/1000:.2f} kW / eta {et*100:.1f} %")

# ---------------- Sobol sensitivity on the surrogate ----------------
from SALib.sample import saltelli
from SALib.analyze import sobol
prob = {"num_vars": 6, "names": NAMES, "bounds": list(zip(XL, XU))}
Xs = saltelli.sample(prob, 512, calc_second_order=False)
Si = sobol.analyze(prob, mW.predict(Xs), calc_second_order=False)
print("\nSobol first-order indices (for total power):")
for n, s in sorted(zip(NAMES, Si["S1"]), key=lambda t: -t[1]):
    print(f"  {n:4s}: {s:.3f}")

# ---------------- figures ----------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(6.4, 4.6), dpi=150)
ax.plot(PF[:, 1] * 100, PF[:, 0] / 1000, "o-", ms=4, color="#1a5276", label="Pareto front (surrogate)")
for label, i in picks.items():
    Wt, et = true_eval(PX[i], fast=True)
    ax.plot(et * 100, Wt / 1000, "*", ms=15, color="#c0392b")
    ax.annotate(f"{label}\n(verified)", (et * 100, Wt / 1000), textcoords="offset points",
                xytext=(6, 6), fontsize=8, color="#c0392b")
ax.plot(22.4, 6.76, "s", ms=9, color="#7f8c8d", label="Step-4 reference design")
ax.set_xlabel("System efficiency on available exhaust heat (%)")
ax.set_ylabel("Total power (kW)")
ax.set_title("Step 5 - AI-optimised Stirling+TEG cascade (NSGA-II)")
ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("step5_pareto.png")

fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=150)
srt = np.argsort(Si["S1"])
ax.barh([NAMES[i] for i in srt], [Si["S1"][i] for i in srt], color="#2e86c1")
ax.set_xlabel("Sobol first-order index (share of output variance)")
ax.set_title("What actually controls total power?")
fig.tight_layout(); fig.savefig("step5_sobol.png")
print("\nsaved step5_pareto.png, step5_sobol.png")
