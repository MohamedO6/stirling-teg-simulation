"""LEGACY -- v1/v2 UQ script (superseded by uq2.py). Superseded in review round 8; kept for the record, not used by the v8 pipeline."""
"""Uncertainty on the config-B net gain (reviewer point 8).
Paired Monte Carlo: each draw perturbs regenerator effectiveness, TEG
Seebeck scale (with the -2..-5 % leg-integration bias found in teg_seg.py),
and cold-side conductance; the SAME draw is applied to BASE and to B, so
shared uncertainties cancel in the difference as they should.
Scenarios: the three cooling cases; N_B = 800 (B's best case); Th from the
scenario's coupled solve at nominal parameters."""
import numpy as np
import system, system2
from system import engine_point
from system2 import base_point, config_B2, solve_coupled, COOLING

rng = np.random.default_rng(7)
N_DRAWS = 60
p, f = 4.13e6, 41.72

class ScaledTEG:
    """Wraps a TEGModule: Seebeck scale s (P ~ s^2 via Voc), plus a direct
    power factor for the leg-integration bias."""
    def __init__(self, mod, s, pf):
        self.mod, self.s, self.pf = mod, s, pf
    def operate(self, Th, Tc, lr=1.0):
        op = self.mod.operate(Th, Tc, lr)
        op = dict(op)
        op["Qh"] = op["Qh"] * self.s          # Peltier term ~ alpha
        op["P"] = op["P"] * self.s ** 2 * self.pf
        return op

for name, (T_amb, UA_c) in COOLING.items():
    Tk = T_amb + system2.DT_IF + 10.0
    for _ in range(3):
        sol = solve_coupled(p, f, Tk, fast=True)
        b0 = base_point(sol["Th"], p, f, T_amb, UA_c, fast=True)
        if abs(b0["Tk"] - Tk) < 0.1:
            Tk = b0["Tk"]; break
        Tk = b0["Tk"]
    Th = sol["Th"]
    gains = []
    for d in range(N_DRAWS):
        system.EPS_R = rng.uniform(0.93, 0.97)
        s = rng.uniform(0.95, 1.05)
        pf = rng.uniform(0.95, 0.98)           # segmented-leg bias on P
        UAx = UA_c * rng.uniform(0.85, 1.15)
        orig = system2.BI2TE3
        system2.BI2TE3 = ScaledTEG(orig, s, pf)
        try:
            bse = base_point(Th, p, f, T_amb, UAx, fast=True)
            bb = config_B2(Th, p, f, T_amb, UAx, dT_int=6.0, N_mod=800, fast=True)
            gains.append(bb["W_tot"] - bse["engine"]["W_net"])
        finally:
            system2.BI2TE3 = orig
    system.EPS_R = 0.95
    g = np.array(gains)
    print(f"{name:28s} Th {Th:.0f} K: B net gain median {np.median(g):+.0f} W, "
          f"90% band [{np.percentile(g,5):+.0f}, {np.percentile(g,95):+.0f}] W, "
          f"P(gain > 0) = {np.mean(g > 0)*100:.0f} %  (n={N_DRAWS})", flush=True)
print("UQ DONE")
