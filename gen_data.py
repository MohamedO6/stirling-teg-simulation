"""LEGACY -- v1 dataset generator (system v1). Superseded in review round 8; kept for the record, not used by the v8 pipeline."""
"""LHS dataset generation for the AI layer (Step 5). System python, numpy only.
Variables: Th, p_mean, f, N_B (cold-end TEG modules), dT_int, T_stack.
Outputs: W_tot, eta_sys, W_eng, P_A, P_B for the A+B architecture."""
import numpy as np, time, sys
import system as S

rng = np.random.default_rng(42)
N = 300
bounds = dict(Th=(880., 1020.), pm=(2.8e6, 6.9e6), f=(25., 55.),
              NB=(0., 800.), dT=(2., 12.), Ts=(400., 520.))

def lhs(n, lo, hi):
    u = (np.arange(n) + rng.random(n)) / n
    rng.shuffle(u)
    return lo + u * (hi - lo)

X = np.column_stack([lhs(N, *bounds[k]) for k in ("Th", "pm", "f", "NB", "dT", "Ts")])
rows = []
t0 = time.time()
for i, (Th, pm, f, NB, dT, Ts) in enumerate(X):
    try:
        if NB >= 20:
            b = S.config_B(Th, pm, f, 300.0, dT_int=dT, N_mod=int(NB), fast=True)
            eng, W_run, P_B = b["engine"], b["W_tot"], b["P_teg"]
        else:
            eng = S.engine_point(Th, 310.0, pm, f, fast=True)
            W_run, P_B = eng["W_net"], 0.0
        T_e1 = 1100.0 - eng["Q_h"] / 45.0
        P_A = 0.0
        if T_e1 > Ts + 20:
            P_A, _, _ = S.exhaust_bottoming(T_e1, 45.0, Ts)
        W_tot = W_run + P_A
        eta = W_tot / (45.0 * (1100.0 - Ts))
        rows.append([Th, pm, f, NB, dT, Ts, W_tot, eta, eng["W_net"], P_A, P_B])
    except Exception as e:
        rows.append([Th, pm, f, NB, dT, Ts] + [np.nan] * 5)
        print(f"  sample {i}: FAILED {e}", flush=True)
    if (i + 1) % 25 == 0:
        print(f"{i+1}/{N} done, {time.time()-t0:.0f}s", flush=True)
arr = np.array(rows)
np.savetxt("dataset.csv", arr, delimiter=",",
           header="Th,pm,f,NB,dT,Ts,W_tot,eta_sys,W_eng,P_A,P_B", comments="")
ok = np.isfinite(arr[:, 6]).sum()
print(f"DONE: {ok}/{N} valid samples in {time.time()-t0:.0f}s")
