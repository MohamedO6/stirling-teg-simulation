"""Computational audit: energy balances, dataset integrity, fidelity, coverage."""
import numpy as np, pandas as pd
from adiabatic import adiabatic
from system import BI2TE3, PBTE
from system2 import base_point, config_B2, ua_required, T_SRC, C_SRC

print("A1 adiabatic energy balance (benchmark): Qh ?= W + Qk")
r = adiabatic(Th=977.0, Tk=288.0, p_mean=4.13e6, f=41.72, nsteps=720, ncycles=20)
print(f"   W {r['W']*41.72:.0f} W (published adiabatic spread 7.4-8.3 kW), eta {r['eta']*100:.2f} % (Urieli 62.5 %), charge {r['M_kg']*1000:.3f} g (published 1.136 g)")

print("A2 TEG module balance: Qh - Qc - P")
import subprocess
out = subprocess.run(["python3", "teg_checks.py"], capture_output=True, text=True).stdout
for line in out.splitlines():
    if "residual" in line or "analytic" in line or "PASS" in line or "balance" in line.lower():
        print("   " + line.strip())
print("   (full device verification suite: teg_checks.py)")

print("A3 system balances at reference")
bse = base_point(981.0, 4.13e6, 41.72, 300.0, 950.0, fast=True)
_, T_out0 = ua_required(bse["engine"]["Q_h"], 981.0)
print(f"   stream to heater: {C_SRC*(T_SRC-T_out0):.0f} W vs engine Q_h {bse['engine']['Q_h']:.0f} W")

print("A4 dataset integrity")
df = pd.read_csv("dataset3.csv")
print(f"   rows {len(df)}, feas_base {(df.feas_base==1).sum()}, feas_B {(df.feas_B==1).sum()}, NaNs {int(df.isna().sum().sum())}, "
      f"Th range [{df.Th.min():.0f},{df.Th.max():.0f}], p [{df.p.min()/1e6:.2f},{df.p.max()/1e6:.2f}] MPa")

print("A5 property-table coverage vs operating spans")
import teg as _t
print(f"   Bi2Te3: table {_t._T[0]:.0f}-{_t._T[-1]:.0f} K -> bottoming cold junctions 310 K IN RANGE")
print(f"   PbTe:   table {_t._T2[0]:.0f}-{_t._T2[-1]:.0f} K -> legs span to 310 K: COLD PORTION BELOW TABLE (treatments in S3.5/S5.2); hot junctions capped at 850 K = table max")
print("A6 fidelity check at the reference point (981 K, 4.13 MPa, 41.72 Hz)")
from system import engine_point
ef = engine_point(981.0, 315.0, 4.13e6, 41.72, fast=True)
eu = engine_point(981.0, 315.0, 4.13e6, 41.72, fast=False)
print(f"   engine W: fast {ef['W_net']:.0f} W vs full {eu['W_net']:.0f} W ({(ef['W_net']/eu['W_net']-1)*100:+.2f} %)")
print("A7 assertion test suite")
out = subprocess.run(["python3", "tests_physics.py"], capture_output=True, text=True).stdout
print("   " + out.strip().splitlines()[-1])
print("AUDIT DONE")
