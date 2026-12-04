"""Round-8 (s.7): bottoming segment-size independence + PbTe sub-500 K
property treatments rerun on the corrected BVP solver."""
import numpy as np
import teg
from teg import TEGModule
from teg_seg import seg_solve
from system import exhaust_bottoming

print("=== bottoming segment-size independence (reference stream 998 K -> 430 K) ===")
for dTs in (40., 20., 10., 5.):
    P, n, _ = exhaust_bottoming(998.0, 150.0, 430.0, Tc_j=310.0, dTs=dTs)
    print(f"  slice {dTs:4.0f} K: P = {P*0.95/1000:.3f} kW delivered, {n} modules")

print("=== PbTe treatments at a sub-500 K crossing point (700/350 K, 2 mm legs) ===")
tt, aa, rr, kk = teg.MATERIALS["pbte"]
orig = (tt.copy(), aa.copy(), rr.copy(), kk.copy())
mod = TEGModule(material="pbte", leg_area=2e-3 * 2e-3, leg_len=2e-3)
def run(label):
    r = seg_solve(mod, 700., 350., 1.0, M=80)
    op = mod.operate(700., 350., 1.0)
    print(f"  {label:26s}: BVP P = {r['P']:.3f} W | mean-T P = {op['P']:.3f} W")
run("clamp (production)")
# linear extrapolation below 500 K from the 500-550 K slope
for arrs, name in [((aa, rr, kk), "props")]:
    pass
ext = []
for arr in (aa, rr, kk):
    slope = (arr[1] - arr[0]) / (tt[1] - tt[0])
    ext.append(np.where(tt < 500., arr[0] + slope * (tt - 500.), arr))
teg.MATERIALS["pbte"] = (tt, ext[0], ext[1], ext[2])
run("linear extrapolation")
# pessimistic distortion below 500 K
pes = [np.where(tt < 500., arr * f, arr) for arr, f in zip((aa, rr, kk), (0.8, 1.3, 1.2))]
teg.MATERIALS["pbte"] = (tt, pes[0], pes[1], pes[2])
run("pessimistic distortion")
teg.MATERIALS["pbte"] = orig
print("tables restored")
