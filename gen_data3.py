"""Rebuild 300 seeded LHS rows with per-configuration feasibility.

A failed B array never discards a valid BASE/A result. Processes, rather than
threads, isolate the adiabatic solver's module-level flow-direction state.
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import time
import numpy as np
from scipy.stats import qmc
from system2 import eta_ref
from verification import evaluate_design

FIELDS = ['feas_base','feas_B','W_BASE','W_A','W_B','W_AB',
          'W_eng0','P_A','W_engB','P_B','P_AonB','eta_ref','Qh0','QhB']


def evaluate_row(x):
    try:
        r = evaluate_design(x, fast=True)
        r['eta_ref'] = eta_ref(r['W_AB'])
        reason = None if np.isfinite(r['W_AB']) else 'B array/coupling infeasible'
        return [*x, *[float(r[k]) for k in FIELDS]], reason
    except (RuntimeError, ValueError, FloatingPointError) as error:
        return [*x, 0., 0., *([np.nan]*12)], str(error)


def main():
    n = 300
    u = qmc.LatinHypercube(d=6, seed=123).random(n)
    lo = np.array([880.,2.8e6,25.,0.,2.,400.])
    hi = np.array([1020.,6.9e6,55.,800.,12.,520.])
    designs = lo + u*(hi-lo)
    rows, reasons = [None]*n, {}
    start = time.monotonic()
    with ProcessPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(evaluate_row,x):i for i,x in enumerate(designs)}
        for done,future in enumerate(as_completed(futures),1):
            index = futures[future]
            rows[index], reason = future.result()
            if reason:
                reasons[str(index)] = reason
            if done % 50 == 0:
                print(f'{done}/{n} evaluated ({time.monotonic()-start:.0f}s)',flush=True)
    array = np.asarray(rows,dtype=float)
    columns = ['Th','p','f','NB','dT','Ts',*FIELDS]
    np.savetxt('dataset3.csv',array,delimiter=',',header=','.join(columns),comments='')
    summary = dict(seed=123,rows=n,base_evaluated=int(np.isfinite(array[:,8]).sum()),
                   B_evaluated=int(np.isfinite(array[:,10]).sum()),
                   base_feasible=int(array[:,6].sum()),B_feasible=int(array[:,7].sum()),
                   failures=reasons)
    with open('dataset3_audit.json','w') as handle:
        json.dump(summary,handle,indent=2)
    print(json.dumps({k:v for k,v in summary.items() if k!='failures'}),flush=True)


if __name__ == '__main__':
    main()
