"""Reproduction check v8: recompute the manuscript's headline tables from
the unified model code and compare against the stated (v8) values.
Bottoming is imported from system.py (the authoritative implementation)."""
import numpy as np, json
from pathlib import Path
import sys
from verification import evaluate_design
from adiabatic import adiabatic
from system import engine_point, exhaust_bottoming
from system2 import base_point, config_B2, ua_required, T_SRC, C_SRC

rows = []
records = []
def chk(name, stated, got, tol):
    ok = bool(abs(got - stated) <= tol)
    rows.append(ok)
    records.append(dict(name=name,stated=float(stated),recomputed=float(got),tolerance=float(tol),passed=ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: stated {stated}, reproduced {got:.3f} (tol {tol})")

r = adiabatic(Th=977.0, Tk=288.0, p_mean=4.13e6, f=41.72, nsteps=720, ncycles=20)
chk("Benchmark adiabatic power (kW)", 7.68, r['W'] * 41.72 / 1000, 0.0051)
chk("Benchmark adiabatic efficiency (%)", 62.38, r['eta'] * 100, 0.0051)
ep = engine_point(Th=977.0, p_mean=4.13e6, f=41.72, Tk=288.0)
chk("Loss-model power, corrected Ergun (kW)", 5.16, ep['W_net'] / 1000, 0.0051)
chk("Loss-model efficiency (%)", 32.1, ep['eta_eng'] * 100, 0.051)
chk("Brake-equivalent low (kW)", 3.56, ep['W_net'] * 0.69 / 1000, 0.0051)
chk("Brake-equivalent high (kW)", 4.34, ep['W_net'] * 0.84 / 1000, 0.0051)

bse = base_point(981.0, 4.13e6, 41.72, 300.0, 950.0, fast=True)
_, T_out0 = ua_required(bse["engine"]["Q_h"], 981.0)
PA, Nm, _ = exhaust_bottoming(T_out0, C_SRC, 430.0, Tc_j=310.0)
PA *= 0.95
chk("Reference BASE (kW)", 4.56, bse['engine']['W_net'] / 1000, 0.0051)
chk("Reference A (kW)", 10.25, (bse['engine']['W_net'] + PA) / 1000, 0.0051)
chk("Reference continuous module-equivalents, rounded", 230, Nm, 0.51)
bb8 = config_B2(981.0, 4.13e6, 41.72, 300.0, 950.0, dT_int=6.0, N_mod=800, fast=True)
chk("Reference B800 total (kW)", 4.23, bb8['W_tot'] / 1000, 0.0051)
ToB = T_SRC - bb8["engine"]["Q_h"] / C_SRC
PAB, _, _ = exhaust_bottoming(ToB, C_SRC, 430.0, Tc_j=310.0)
chk("Reference A+B (kW)", 9.99, (bb8['W_tot'] + PAB * 0.95) / 1000, 0.0051)
for N, stated in [(200, -886), (400, -524), (800, -327)]:
    bb = config_B2(981.0, 4.13e6, 41.72, 300.0, 950.0, dT_int=6.0, N_mod=N, fast=True)
    chk(f"Reference B net N={N} (W)", stated, bb['W_tot'] - bse['engine']['W_net'], 0.501)
chk("Delivered BASE (kW)", 3.47, bse['engine']['W_net'] * 0.76 / 1000, 0.0051)
chk("Delivered A (kW)", 9.16, (bse['engine']['W_net'] * 0.76 + PA) / 1000, 0.0051)
R = json.loads(Path('ai_layer3_results.json').read_text(encoding="utf-8"))
fields = {'BASE':'W_BASE','A':'W_A','B':'W_B','A+B':'W_AB'}
for name,(point,stored) in R['best'].items():
    actual = evaluate_design(point,fast=False)
    flag = 'feas_base' if name in ('BASE','A') else 'feas_B'
    if not actual.get(flag):
        raise AssertionError(f'stored {name} design is infeasible')
    chk(f'Full-model stored best {name} (kW)',stored/1000,actual[fields[name]]/1000,1e-5)
for index,(power,efficiency,point) in enumerate(R['front'],1):
    actual = evaluate_design(point,fast=False)
    if not actual.get('feas_B'):
        raise AssertionError(f'front candidate {index} is infeasible')
    chk(f'Full-model front {index} power (kW)',power/1000,actual['W_AB']/1000,1e-5)
    chk(f'Full-model front {index} efficiency (%)',efficiency*100,actual['eta_ext_AB']*100,1e-5)
print(f"REPRODUCTION DONE: {sum(rows)}/{len(rows)} checks pass")
Path('reproduction_results.json').write_text(json.dumps(dict(passed=sum(rows),total=len(rows),checks=records),indent=2)+'\n', encoding="utf-8")
sys.exit(0 if all(rows) else 1)
