"""Generate surrogate training data + synthetic bench observations.

Simulator: Mohamed's Stirling+TEG coupled model (system2.base_point /
config_B2) from ~/workspace/stirling-teg-repo. Parameter ranges are the
paper's own UQ draws (uq_scenarios.py). Bench observations are SYNTHETIC:
simulator at a chosen ground-truth theta* plus Gaussian noise. No physical
measurements exist for this system (simulation study, no rebuild).
"""
import os, sys, csv
import numpy as np
from multiprocessing import Pool

sys.path.insert(0, os.path.expanduser("~/workspace/stirling-teg-repo"))

BOUNDS = dict(Th=(900., 1000.), eps=(0.90, 0.98), dpf=(0.80, 1.25),
              rf=(1.05, 1.30), kf=(1.00, 1.15), uaf=(0.90, 1.10))
KEYS = list(BOUNDS)
THETA_STAR = dict(eps=0.93, dpf=1.12, rf=1.22, kf=1.08, uaf=0.96)


def run_point(x):
    from system2 import base_point, config_B2
    from teg import TEGModule
    Th, eps, dpf, rf, kf, uaf = x
    try:
        b = base_point(Th, 4.13e6, 41.72, 300., 950. * uaf, fast=True,
                       eps_regen=eps, dp_factor=dpf)
        c = config_B2(Th, 4.13e6, 41.72, 300., 950. * uaf, N_mod=800,
                      fast=True, module=TEGModule(r_factor=rf, k_factor=kf),
                      eps_regen=eps, dp_factor=dpf)
        if not (c.get("feasible") and c.get("converged")):
            return None
        return [b["W_tot"], c["W_tot"], c["P_teg"], b["engine"]["Q_h"]]
    except Exception as e:
        print("fail", x, type(e).__name__, e, flush=True)
        return None


def lhs(n, rng):
    cols = []
    for k in KEYS:
        lo, hi = BOUNDS[k]
        u = (rng.permutation(n) + rng.random(n)) / n
        cols.append(lo + u * (hi - lo))
    return np.column_stack(cols)


if __name__ == "__main__":
    rng = np.random.default_rng(20261218)
    X = lhs(256, rng)
    with Pool(4) as pool:
        Y = pool.map(run_point, [tuple(r) for r in X])
    keep = [i for i, y in enumerate(Y) if y is not None]
    print(f"surrogate design: {len(keep)}/256 feasible")
    with open(os.path.expanduser(
            "~/workspace/pymc-notebook-stirling/surrogate_design.csv"),
            "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(KEYS + ["W_base", "W_B", "P_teg", "Q_h"])
        for i in keep:
            w.writerow(list(X[i]) + list(Y[i]))

    # Synthetic bench observations at theta*, varying Th only.
    Th_obs = np.linspace(905, 995, 14)
    Xobs = np.column_stack([Th_obs] + [np.full(14, THETA_STAR[k])
                                       for k in KEYS[1:]])
    with Pool(4) as pool:
        Yobs = pool.map(run_point, [tuple(r) for r in Xobs])
    Yobs = np.array(Yobs)
    noise_rng = np.random.default_rng(7)
    sigma_rel = 0.012
    Y_noisy = Yobs * (1 + noise_rng.normal(0, sigma_rel, Yobs.shape))
    np.savez(os.path.expanduser(
        "~/workspace/pymc-notebook-stirling/synthetic_bench.npz"),
        Th=Th_obs, Y_true=Yobs, Y_obs=Y_noisy, sigma_rel=sigma_rel,
        theta_star=np.array([THETA_STAR[k] for k in KEYS[1:]]))
    print("bench W_base true:", np.round(Yobs[:, 0]).astype(int))
    print("bench W_B true:   ", np.round(Yobs[:, 1]).astype(int))
    print("gain true (W):    ", np.round(Yobs[:, 1] - Yobs[:, 0]).astype(int))
