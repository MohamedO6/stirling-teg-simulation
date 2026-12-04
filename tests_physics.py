"""Automated assertion tests (review round 8, section 15). Run: python3 tests_physics.py"""
import numpy as np
import losses, system, teg
from teg import TEGModule
from teg_seg import seg_solve
from system import engine_point, teg_array_from_Q
from system2 import base_point, config_B2, DT_IF

# 1. Ergun pressure gradient is odd in u and dissipation is non-negative
md = np.linspace(-0.05, 0.05, 41)
dp, _ = losses.regen_dp(md, 4.13e6, 550.0)
assert np.allclose(dp, -losses.regen_dp(-md, 4.13e6, 550.0)[0]), "Ergun dp not odd in u"
assert np.all(dp * md >= -1e-12), "signed dp inconsistent with flow direction"
print("1. Ergun odd-symmetry + sign: PASS")

# 2. Conduction and shuttle loss are rates: per-cycle parts scale as 1/f
e1 = engine_point(977., 288., f=30., fast=True); e2 = engine_point(977., 288., f=50., fast=True)
expected_conduction_change = (0.4178*(977.-288.)
    + losses.shuttle_rate(977., 288.))*(1/30.-1/50.)
assert np.isclose(e1['Qh_cyc']-e2['Qh_cyc'], expected_conduction_change, rtol=1e-9)
assert abs(e1["Q_h"] - e1["W_net"] - e1["Q_k"]) < 1e-6 * e1["Q_h"], "engine energy identity broken"
print("2. engine energy identity and rate-form conduction/shuttle: PASS")

# 3. TEG BVP: balance, Carnot, mesh independence
m = TEGModule(r_factor=1.0, k_factor=1.0)
r80 = seg_solve(m, 500., 300., 1.0, M=80); r160 = seg_solve(m, 500., 300., 1.0, M=160)
assert r80["converged"] and r160["converged"]
assert abs(r80["rel_balance"]) < 2e-3 and r80["eta_below_carnot"]
assert abs(r160["P"] / r80["P"] - 1) < 1e-3, "mesh dependence too large"
print(f"3. TEG BVP balance/Carnot/mesh: PASS (P80={r80['P']:.3f}, P160={r160['P']:.3f})")

# 4. Zero-dT and zero-flow edge cases
op = TEGModule().operate(300., 300., 1.0)
assert abs(op["P"]) < 1e-12 and abs(op["Qh"]) < 1e-9, "zero-dT module must produce nothing"
dp0, _ = losses.regen_dp(0.0, 4.13e6, 550.0); assert dp0 == 0.0
print("4. zero-dT / zero-flow edges: PASS")

# 5. teg_array_from_Q rejects unbracketed loads instead of clamping
try:
    teg_array_from_Q(TEGModule(), 5, 1e5, 300.0); raise SystemExit("bracket check FAILED to raise")
except RuntimeError:
    print("5. unbracketed load rejected: PASS")

# 6. config_B2 bookkeeping: HX heat excludes extracted power; flags present
b = config_B2(975., 4.13e6, 41.72, 300., 950., N_mod=800, fast=True)
assert b["feasible"] and b["converged"] and b["resid_K"] < 0.05
assert abs(b["P_teg"] - 0.95 * b["P_teg_gross"]) < 1e-9 * max(1, b["P_teg_gross"])
absorbed = 800 * system.BI2TE3.operate(b['Th_j'],b['Tc_j'])['Qh']
assert abs(absorbed-b['engine']['Q_k'])/b['engine']['Q_k'] < 1e-4
print(f"6. config_B2 coupling + delivered/gross split: PASS (TEG delivered {b['P_teg']:+.0f} W)")
# 7. A paired comparison must apply the same engine parameters to BASE and B.
params = dict(eps_regen=0.91, dp_factor=1.20)
baseline = base_point(975., 4.13e6, 41.72, 300., 950., fast=True, **params)
assert abs(baseline['Tk']-300.-DT_IF-baseline['engine']['Q_k']/950.) < 0.05
direct = engine_point(975., baseline['Tk'], 4.13e6, 41.72, fast=True, **params)
for key in ('W_net', 'Q_h', 'Q_k'):
    assert np.isclose(baseline['engine'][key], direct[key], rtol=1e-10), (
        f'BASE dropped paired uncertainty parameters for {key}')
print('7. paired BASE parameter propagation: PASS')

# 8. Removing the inserted array must recover the identical baseline state.
bypass = config_B2(975., 4.13e6, 41.72, 300., 950., N_mod=0, fast=True, **params)
assert bypass['feasible'] and bypass['converged']
assert bypass['P_teg'] == bypass['P_teg_gross'] == 0.0
assert bypass['Tk'] == baseline['Tk'] and bypass['W_tot'] == baseline['W_tot']
print('8. exact zero-module bypass: PASS')

# 9. The actual cold exchanger rejects hot-side heat less raw TEG generation.
expected_heat = b['engine']['Q_k'] - b['P_teg_gross']
actual_heat = 950. * (b['Tc_j'] - 300. - DT_IF)
assert np.isclose(actual_heat, expected_heat, rtol=1e-10, atol=1e-7)
print('9. cold-exchanger energy closure: PASS')
# 10. Rounding the bank count must preserve the finite stream's heat duty.
from system import exhaust_bottoming, BI2TE3, PBTE
for practical in (False, True):
    _, count, detail = exhaust_bottoming(998.,150.,430.,Tc_j=310.,integer_modules=practical)
    for material, t1, t2, number, power in detail:
        module = PBTE if material == 'pbte' else BI2TE3
        _, hot = teg_array_from_Q(module, number, 150.*(t1-t2), 310.)
        state = module.operate(hot,310.)
        assert np.isclose(number*state['Qh'],150.*(t1-t2),rtol=1e-4)
        assert np.isclose(number*state['P'],power,rtol=1e-4)
    if practical:
        assert count == round(count)
print('10. sliced-bank source balance and integer sizing: PASS')
# 11. Include the closing interval of the periodic integration grid.
from adiabatic import cycle_integral
angles=np.linspace(0.,2*np.pi,24,endpoint=False)
assert np.isclose(cycle_integral(np.ones(24),angles),2*np.pi,rtol=1e-14)
assert abs(cycle_integral(np.sin(angles)+np.cos(angles),angles)) < 1e-14
print('11. closed-cycle quadrature: PASS')

# 12. Constant-property BVP must reproduce analytic hot/cold heat, including
# separately accounted contact Joule heat and passive parallel bypass.
import teg_seg
original_props,original_segment_props=teg.props,teg_seg.props
constant=original_props(400.)
try:
    teg.props=teg_seg.props=lambda temperature,material='bi2te3':constant
    module=TEGModule(r_factor=1.15,k_factor=1.05)
    analytic=module.operate(500.,300.)
    resolved=seg_solve(module,500.,300.,M=40)
    assert resolved['converged']
    assert np.isclose(resolved['P'],analytic['P'],rtol=1e-9)
    assert np.isclose(resolved['Qh'],analytic['Qh'],rtol=1e-9)
    assert abs(resolved['rel_balance']) < 1e-9
finally:
    teg.props,teg_seg.props=original_props,original_segment_props
print('12. BVP contact/bypass analytic heat balance: PASS')
# 13. A sub-0.5 K last slice must not silently disappear while efficiency
# still counts its heat in the extracted-source denominator.
_,_,slices=exhaust_bottoming(850.2,150.,430.,Tc_j=310.)
assert abs(slices[-1][2]-430.) < 1e-10
assert np.isclose(sum(150.*(v[1]-v[2]) for v in slices),150.*(850.2-430.))
print('13. complete finite-stream heat extraction: PASS')
# 14. Rhombic kinematics reproduce the published GPU-3 swept volumes/phase
from adiabatic import rhombic_volumes, GPU3
_th = np.linspace(0., 2*np.pi, 7201)[:-1]
_Ve, _Vc, _, _ = rhombic_volumes(_th, GPU3)
assert abs((_Ve.max()-_Ve.min())*1e6 - 120.82) < 0.1, "Ve swept volume off"
_f = lambda v: np.angle(np.fft.rfft(v - v.mean())[1], deg=True)
assert abs(((_f(_Ve)-_f(_Vc)) % 360) - 118.3) < 1.0, "volume phase off"
print("14. rhombic swept volume + phase vs published: PASS")

# 15. Traceable TEG anchors: couple Seebeck at 300 K from measured data
a_bi, _, _ = teg.props(300., "bi2te3")
assert abs(a_bi*1e6 - 376.) < 6., "Bi2Te3 alpha(300 K) off its measured anchors"
a_pb, r_pb, _ = teg.props(300., "pbte")
assert abs(a_pb*1e6 - 145.) < 1., "PbTe alpha(300 K) must equal 62-(-83) uV/K"
assert abs(r_pb*1e6 - 0.5*(3.52+2.91)) < 0.05, "PbTe rho(300 K) off anchors"
print("15. TEG measured-anchor reproduction: PASS")
# 16. Velocity-basis invariance (Correction Round 2): the standard Ergun law
# re-expressed in interstitial velocity (coefficients A*eps, B*eps^2) must
# return the primary superficial-velocity result to machine precision; the
# primary must also reproduce the independently checked value at the
# reference state (mdot 0.01 kg/s, 4.13 MPa, 550 K -> 18,001.62 Pa), and the
# 'freeflow' variant (interstitial velocity, unchanged coefficients) must
# differ -- it is a different resistance model, not a re-expression.
mdv = np.linspace(-0.05, 0.05, 41)
dp_g, _ = losses.regen_dp(mdv, 4.13e6, 550.0, area="gross")
dp_t, _ = losses.regen_dp_transformed(mdv, 4.13e6, 550.0)
assert np.allclose(dp_g, dp_t, rtol=0, atol=1e-6 * np.max(np.abs(dp_g))), \
    "transformed interstitial form != superficial form"
dp_chk, _ = losses.regen_dp(0.01, 4.13e6, 550.0, area="gross")
assert abs(float(dp_chk) - 18001.62) < 0.05, f"check-point dp {float(dp_chk):.2f}"
dp_alt, _ = losses.regen_dp(0.01, 4.13e6, 550.0, area="freeflow")
assert float(dp_alt) > 1.4 * float(dp_chk), "freeflow variant should be more resistive"
print("16. Ergun velocity-basis invariance + check-point value: PASS")

print("ALL TESTS PASSED (extended)")
