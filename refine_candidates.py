"""Full-fidelity union check, including the monotone stack-temperature bound.

Stored surrogate candidates, sampled winners and their Ts=400/NB=800
variants are all checked before labels are assigned. BASE/A candidates are
retained even when their B counterpart is infeasible. Equipped results and
bypass controls are kept distinct; no global-optimality claim is made.
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import numpy as np
from verification import evaluate_design


def check_candidate(x):
    return x, evaluate_design(x, fast=False)


def json_safe(value):
    if isinstance(value,dict): return {k:json_safe(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)): return [json_safe(v) for v in value]
    if isinstance(value,(float,np.floating)) and not np.isfinite(value): return None
    return value


def main():
    result = json.loads(Path('ai_layer3_results.json').read_text(encoding="utf-8"))
    points = [v[0] for v in result['best'].values()]
    points += [v[2] for v in result['front']]
    data = np.genfromtxt('dataset3.csv',delimiter=',',names=True)
    for field,feasible in [('W_BASE','feas_base'),('W_A','feas_base'),
                           ('W_B','feas_B'),('W_AB','feas_B')]:
        rows = data[(data[feasible] > .5) & np.isfinite(data[field])]
        for r in rows[np.argsort(rows[field])[-3:]]:
            points.append([float(r[k]) for k in ['Th','p','f','NB','dT','Ts']])
    candidates = {}
    for point in points:
        variants = [list(point)]
        at_bound = list(point); at_bound[5] = 400.
        large_array = list(at_bound); large_array[3] = 800.
        bypass = list(at_bound); bypass[3] = 0.
        variants += [at_bound,large_array,bypass]
        for x in variants:
            x[3] = float(int(x[3]))
            candidates[tuple(round(v,8) for v in x)] = x
    verified = []
    with ProcessPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(check_candidate,x) for x in candidates.values()]
        for n,future in enumerate(as_completed(futures),1):
            x,state = future.result()
            verified.append((x,state))
            if n % 25 == 0:
                print(f'union verification {n}/{len(futures)}',flush=True)
    # Stable tie-breaking when BASE/A ignore array/interface coordinates.
    # Completion order of worker processes must not choose the reported point.
    verified.sort(key=lambda item:tuple(item[0]))
    best = {}
    for cfg,field,flag in [('BASE','W_BASE','feas_base'),('A','W_A','feas_base'),
                           ('B','W_B','feas_B'),('A+B','W_AB','feas_B')]:
        allowed = [(x,s) for x,s in verified if s.get(flag) and np.isfinite(s[field])
                   and (cfg in ('BASE','A') or x[3] >= 1)]
        x,state = max(allowed,key=lambda v:v[1][field])
        best[cfg] = [x,float(state[field])]
    ab = [(float(s['W_AB']),float(s['eta_ext_AB']),x) for x,s in verified
          if x[3] >= 1 and s.get('feas_B') and np.isfinite(s['W_AB'])]
    front = [v for v in ab if not any(w[0]>=v[0] and w[1]>=v[1]
             and (w[0]>v[0] or w[1]>v[1]) for w in ab)]
    front.sort(key=lambda v:(v[0],v[1],v[2]))
    result.update(best=best,front=front,
                  verification=dict(candidates=len(candidates),
                    base_feasible=sum(bool(s.get('feas_base')) for _,s in verified),
                    B_feasible=sum(bool(s.get('feas_B')) for _,s in verified),
                    fidelity='full: 720 steps, 30 cycles',
                    scope='candidate union plus stack bound and array/bypass controls; best found only'))
    Path('ai_layer3_results.json').write_text(json.dumps(result,indent=2)+'\n', encoding="utf-8")
    Path('verified_candidates.json').write_text(json.dumps(json_safe(verified),indent=2,allow_nan=False)+'\n', encoding="utf-8")
    print('verified best kW:',{k:round(v[1]/1000,3) for k,v in best.items()},flush=True)
    print('verified Pareto designs:',len(front),flush=True)


if __name__ == '__main__':
    main()
