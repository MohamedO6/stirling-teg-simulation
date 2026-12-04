"""
Rhombic-drive kinematics verification for the GPU-3 (upgraded model).
Compares the implemented volume waveforms against published values:
  - expansion swept volume 120.82 cm3 (Martini CR-168088 Table 3-1;
    Prieto & Garcia 2020 dataset)
  - compression swept volume: published values disagree (113.14 cm3 in a
    GPU-3 journal tabulation; 114.13 cm3 Babaelahi & Sayyaadi / pre-upgrade
    code; 118.58 cm3 Prieto & Garcia) -- the spread is reported, not hidden
  - nominal phase angle 120 deg (Martini; Urieli & Berchowitz)
  - total dead volume 193.15 cm3 measured (Martini Table 3-2); the model's
    component allocation (193.21 cm3) follows Urieli/Babaelahi
  - working-fluid charge ~1.136 g He at 4.13 MPa mean (Babaelahi tabulation)
Run: python kinematics_check.py
"""
import numpy as np
from adiabatic import adiabatic, GPU3, HE, H2, RHOMBIC

A = RHOMBIC["bore"] ** 2 * np.pi / 4
r, L, e = RHOMBIC["crank_r"], RHOMBIC["rod_L"], RHOMBIC["ecc"]
th = np.linspace(0, 2 * np.pi, 7201)
S = np.sqrt(L ** 2 - (e - r * np.cos(th)) ** 2)
yd = r * np.sin(th) + S
stroke_d = yd.max() - yd.min()
sep = 2 * S
stroke_c = A * (sep.max() - sep.min()) * 1e6
print(f"Displacer-yoke stroke      : {stroke_d*1000:.2f} mm (published 31.49/31.48)")
print(f"Expansion swept volume     : {A*stroke_d*1e6:.2f} cm3 (published 120.82)")
print(f"Compression swept volume   : {stroke_c:.2f} cm3 (published spread 113.14-118.58)")

from adiabatic import rhombic_volumes
thf = np.linspace(0, 2 * np.pi, 7201)[:-1]
Ve, Vc, _, _ = rhombic_volumes(thf, GPU3)
def _fund(v):
    return np.angle(np.fft.rfft(v - v.mean())[1], deg=True)
ph = (_fund(Ve) - _fund(Vc)) % 360     # fundamental-harmonic phase
print(f"Fundamental volume phase   : {ph:.1f} deg (nominal 120)")
print(f"Ve range {Ve.min()*1e6:.1f}..{Ve.max()*1e6:.1f} cm3; "
      f"Vc range {Vc.min()*1e6:.1f}..{Vc.max()*1e6:.1f} cm3")
dead = (GPU3["Ve_cl"] + GPU3["Vh"] + GPU3["Vr"] + GPU3["Vk"] + GPU3["Vc_cl"]) * 1e6
print(f"Model dead volume total    : {dead:.2f} cm3 (Martini measured 193.15)")
for kin in ("rhombic", "sine"):
    rr = adiabatic(kinematics=kin)
    print(f"{kin:8s} core: W {rr['W']*41.72:.0f} W, eta {rr['eta']*100:.2f} %, "
          f"charge {rr['M_kg']*1000:.3f} g at 4.13 MPa (published ~1.136 g)")
assert abs(A * stroke_d * 1e6 - 120.82) < 0.1
assert abs(dead - 193.15) < 0.5
print("kinematics_check: PASS")
