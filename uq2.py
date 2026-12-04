"""Paired parameter uncertainty at the fixed 975 K reference temperature.

Identical engine/cooling parameters are applied to both configurations.
Gain statistics require BOTH states to be source-feasible and B to converge.
All attempted draws and feasibility counts are retained in uq2_results.json.
"""
import json
from pathlib import Path
import numpy as np
from scipy.stats import beta
from teg import TEGModule
from system2 import base_point, config_B2, ua_required, UA_H


def summarise(gains):
    finite = np.asarray(gains)[np.isfinite(gains)]
    n, positive = len(finite), int(np.sum(finite > 0))
    if not n:
        return dict(n=0, positive=0, median_W=None, probability_positive=None,
                    upper_95_probability_positive=None, iqr_W=None, band90_W=None)
    return dict(n=n, positive=positive, median_W=float(np.median(finite)),
                probability_positive=positive/n,
                upper_95_probability_positive=(1. if positive == n else
                    float(beta.ppf(.95, positive+1, n-positive))),
                iqr_W=np.percentile(finite, [25, 75]).tolist(),
                band90_W=np.percentile(finite, [5, 95]).tolist())


def main():
    rng = np.random.default_rng(2026)
    n_draws = 60
    draws = dict(eps=rng.uniform(.90, .98, n_draws),
                 dpf=rng.uniform(.80, 1.25, n_draws),
                 rf=rng.uniform(1.05, 1.30, n_draws),
                 kf=rng.uniform(1., 1.15, n_draws),
                 uaf=rng.uniform(.90, 1.10, n_draws))
    results = dict(seed=2026, attempted_per_scenario=n_draws,
                   Th_K=975., pressure_Pa=4.13e6, frequency_Hz=41.72,
                   scope='fixed operating point; gains conditional on joint true feasibility',
                   draws={k:v.tolist() for k,v in draws.items()}, scenarios={})
    for name, (ambient, cooler) in {'water':(300.,950.), 'airmild':(305.,475.),
                                  'airhot':(315.,300.)}.items():
        gains = np.full(n_draws, np.nan)
        records = []
        for i in range(n_draws):
            params = dict(eps_regen=draws['eps'][i], dp_factor=draws['dpf'][i])
            ua = cooler*draws['uaf'][i]
            baseline = base_point(975.,4.13e6,41.72,ambient,ua,fast=True,**params)
            b = config_B2(975.,4.13e6,41.72,ambient,ua,N_mod=800,fast=True,
                module=TEGModule(r_factor=draws['rf'][i], k_factor=draws['kf'][i]),**params)
            ua0 = float(ua_required(baseline['engine']['Q_h'],975.)[0])
            base_feasible = bool(np.isfinite(ua0) and ua0 <= UA_H)
            converged = bool(b.get('feasible') and b.get('converged'))
            uab = float(ua_required(b['engine']['Q_h'],975.)[0]) if converged else None
            b_feasible = bool(converged and np.isfinite(uab) and uab <= UA_H)
            record = dict(index=i, base_feasible=base_feasible, B_feasible=b_feasible,
                          UA_base_W_K=ua0 if np.isfinite(ua0) else None,
                          UA_B_W_K=uab if uab is not None and np.isfinite(uab) else None,
                          B_converged=converged)
            if base_feasible and b_feasible:
                gains[i] = b['W_tot']-baseline['W_tot']
                record['gain_W'] = float(gains[i])
            records.append(record)
        summary = summarise(gains)
        result = dict(summary, attempted=n_draws,
                      base_feasible=sum(r['base_feasible'] for r in records),
                      B_feasible=sum(r['B_feasible'] for r in records),
                      first_30_attempts=summarise(gains[:30]), records=records)
        results['scenarios'][name] = result
        np.save(f'uq2_{name}.npy', gains)
        Path('uq2_results.json').write_text(json.dumps(results,indent=2)+'\n', encoding="utf-8")
        print(f"{name}: {summary['n']}/{n_draws} jointly feasible, "
              f"median {summary['median_W']:.1f} W, positives {summary['positive']}, "
              f"upper95 {summary['upper_95_probability_positive']:.3f}", flush=True)
    print('UQ2 DONE',flush=True)


if __name__ == '__main__':
    main()
