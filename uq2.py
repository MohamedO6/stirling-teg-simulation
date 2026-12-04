"""Round-8 (s.13) UQ: paired Monte Carlo for config B at the reference point
on the CORRECTED model. Draws: regenerator effectiveness, pressure-drop
correlation factor, TEG contact/bypass factors (module rebuilt per draw),
cold-side UA. n = 60 paired draws per scenario; convergence at n = 30/60."""
import numpy as np
from teg import TEGModule
from system2 import base_point, config_B2

rng = np.random.default_rng(2026)
TH, P, F = 981.0, 4.13e6, 41.72
SCEN = {"water": (300., 950.), "airmild": (305., 475.), "airhot": (315., 300.)}
N_D = 60
draws = dict(eps=rng.uniform(0.90, 0.98, N_D), dpf=rng.uniform(0.80, 1.25, N_D),
             rf=rng.uniform(1.05, 1.30, N_D), kf=rng.uniform(1.00, 1.15, N_D),
             uaf=rng.uniform(0.90, 1.10, N_D))
for name, (Tamb, UAc) in SCEN.items():
    gains = []
    for i in range(N_D):
        ekw = dict(eps_regen=draws["eps"][i], dp_factor=draws["dpf"][i])
        b0 = base_point(TH, P, F, Tamb, UAc * draws["uaf"][i], fast=True, **ekw)
        mod = TEGModule(r_factor=draws["rf"][i], k_factor=draws["kf"][i])
        bb = config_B2(TH, P, F, Tamb, UAc * draws["uaf"][i], N_mod=800, fast=True,
                       module=mod, **ekw)
        gains.append(bb["W_tot"] - b0["engine"]["W_net"] if bb.get("feasible") else np.nan)
    g = np.array(gains, dtype=float)
    ok = g[~np.isnan(g)]
    for n in (30, 60):
        s = ok[:n]
        print(f"{name:9s} n={n}: median {np.median(s):+.0f} W, IQR "
              f"[{np.percentile(s,25):+.0f}, {np.percentile(s,75):+.0f}], "
              f"P(gain>0) = {np.mean(s > 0):.2f}, infeasible {N_D-len(ok)}", flush=True)
    np.save(f"uq2_{name}.npy", g)
print("UQ2 DONE")
