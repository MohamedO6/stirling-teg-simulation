"""Round-8 (s.13) Sobol on dataset3, over EXACTLY the box stated in the
manuscript (SOBOL_BOX). Reports S1/ST with CIs, the predicted-infeasible
share of Saltelli samples, and the output-perturbation test for them."""
import numpy as np, json
from sklearn.ensemble import GradientBoostingRegressor, GradientBoostingClassifier
from SALib.sample import saltelli
from SALib.analyze import sobol

D = np.genfromtxt("dataset3.csv", delimiter=",", names=True)
X = np.column_stack([D["Th"], D["p"], D["f"], D["NB"], D["dT"], D["Ts"]])
ok = (D["feas_B"] > 0.5) & ~np.isnan(D["W_AB"])
reg = GradientBoostingRegressor(random_state=0).fit(X[ok], D["W_AB"][ok])
clf = GradientBoostingClassifier(random_state=0).fit(X, (D["feas_B"] > 0.5).astype(int))
BOX = {"num_vars": 6, "names": ["Th", "p", "f", "NB", "dT", "Ts"],
       "bounds": [[880., 920.], [2.8e6, 6.5e6], [25., 55.], [0., 800.], [2., 12.], [400., 520.]]}
Xs = saltelli.sample(BOX, 1024, calc_second_order=False)
Y = reg.predict(Xs)
pf = clf.predict_proba(Xs)[:, 1]
infeas = pf < 0.5
print(f"Saltelli samples: {len(Xs)}, predicted-infeasible share {infeas.mean()*100:.1f} %")
out = {}
for label, Yv in [("as-modelled", Y)] + [(f"infeasible x{f}", np.where(infeas, Y * f, Y)) for f in (0.5, 1.5)]:
    S = sobol.analyze(BOX, Yv, calc_second_order=False, seed=2026, num_resamples=100, conf_level=.95)
    out[label] = {n: (float(S["S1"][i]), float(S["ST"][i])) for i, n in enumerate(BOX["names"])}
    print(label, {n: f"S1 {v[0]:.2f} ST {v[1]:.2f}" for n, v in out[label].items()})
S = sobol.analyze(BOX, Y, calc_second_order=False, seed=2026, num_resamples=100, conf_level=.95)
out["S1_conf"] = {n: float(S["S1_conf"][i]) for i, n in enumerate(BOX["names"])}
out["ST_conf"] = {n: float(S["ST_conf"][i]) for i, n in enumerate(BOX["names"])}
out["infeasible_share"] = float(infeas.mean())
json.dump(out, open("sobol3_results.json", "w"), indent=1)
print("SOBOL3 DONE")
