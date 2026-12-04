"""Reviewer point 7: TEG verification suite.
(a) energy balance Qh - Qc = P (Qc from its own formula);
(b) constant-property device vs analytic expressions at matched load and at
    the max-efficiency load ratio;
(c) segmented-leg integration (Thomson-effect discretisation, 40 slices,
    local properties) vs the mean-temperature model -> approximation error."""
import numpy as np
import teg
from teg import TEGModule, props, eta_max_formula

print("=== (a) energy balance, standard module (r=1.15, k=1.05) ===")
m = TEGModule()
for Th, Tc in [(500., 300.), (450., 310.), (550., 320.)]:
    op = m.operate(Th, Tc, 1.0)
    a, R, K = m.rk(0.5 * (Th + Tc))
    Qc = m.N * a * op["I"] * Tc + K * (Th - Tc) + 0.5 * op["I"] ** 2 * R
    assert abs(op['Qh']-Qc-op['P']) < 1e-9
    print(f"  {Th:.0f}/{Tc:.0f} K: P={op['P']:.3f} W, Qh-Qc-P = {op['Qh']-Qc-op['P']:.2e} W")

print("=== (b) constant-property analytic check (ideal device) ===")
a0, r0, k0 = props(400.0, "bi2te3")
orig = teg.props
teg.props = lambda T, material="bi2te3": (a0, r0, k0)
mi = TEGModule(r_factor=1.0, k_factor=1.0)
Th, Tc = 500., 300.
op = mi.operate(Th, Tc, 1.0)
P_an = op["Voc"] ** 2 / (4 * op["R"])
ZT = (mi.N * a0) ** 2 * 400.0 / (op["R"] * op["K"])
m_opt = np.sqrt(1 + ZT)
op2 = mi.operate(Th, Tc, m_opt)
eta_an = eta_max_formula(Th, Tc, ZT)
assert np.isclose(op['P'],P_an,rtol=1e-12)
assert np.isclose(op2['eta'],eta_an,rtol=1e-12)
print(f"  matched load: model P={op['P']:.4f} W vs analytic Voc^2/4R={P_an:.4f} W")
print(f"  ZTbar={ZT:.3f}; max-eff load m*={m_opt:.3f}: model eta={op2['eta']*100:.3f} % "
      f"vs formula {eta_an*100:.3f} % (diff {abs(op2['eta']-eta_an)*100:.4f} pp)")
teg.props = orig

print("=== (c) segmented-leg BVP vs mean-temperature model (round-8 rewrite) ===")
print("    (replaces the old marching scheme, which double-counted N and")
print("     printed eta > 1000 %; solver: teg_seg.seg_solve, mesh M=80)")
from teg_seg import seg_solve
for mat, Th, Tc in [("bi2te3", 500., 300.), ("bi2te3", 450., 310.), ("pbte", 800., 500.)]:
    mod = TEGModule(material=mat, leg_area=2e-3 * 2e-3, leg_len=2e-3) if mat == "pbte" else TEGModule()
    op = mod.operate(Th, Tc, 1.0)
    r = seg_solve(mod, Th, Tc, 1.0, M=80)
    assert r["eta_below_carnot"], "efficiency above Carnot!"
    assert r["converged"], "segmented solver did not converge"
    assert abs(r['rel_balance']) < 2e-3, 'segmented energy residual too large'
    print(f"  {mat} {Th:.0f}/{Tc:.0f} K: mean-T P={op['P']:.3f} W eta={op['eta']*100:.2f} % | "
          f"BVP P={r['P']:.3f} W eta={r['eta']*100:.2f} % | dP {(r['P']/op['P']-1)*100:+.2f} %, "
          f"balance {r['rel_balance']:+.1e}, conv={r['converged']}")
