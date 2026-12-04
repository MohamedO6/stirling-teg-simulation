"""
Step 2 - Ideal adiabatic Stirling model (Urieli & Berchowitz formulation).

Five cells: compression space (c, adiabatic), cooler (k, isothermal Tk),
regenerator (r, fixed log-mean Tr), heater (h, isothermal Th),
expansion space (e, adiabatic). Uniform pressure (no flow friction in the
core model). Donor-cell interface temperatures. RK4 in crank angle,
iterated to cyclic steady state; total mass calibrated so the cycle-mean
pressure equals the target mean pressure.

KINEMATICS (upgraded 2026-12-04): volume variations follow the GPU-3
RHOMBIC DRIVE, not sinusoids. Geometry (Martini, NASA CR-168088, Table 3-1;
Prieto & Garcia dataset; Cheng & Yu 2010): bore 69.9 mm, crank radius
r = 13.8 mm, connecting-rod length L = 46.0 mm, eccentricity e = 20.8 mm.
The two counter-rotating gear pins sit at (+/-e, r sin/cos terms); the yoke
heights are y = r sin(th) +/- S(th) with S(th) = sqrt(L^2 - (e - r cos th)^2).
The displacer rides the y_d = r sin(th) + S(th) yoke; the compression space
is set by the yoke separation 2 S(th). Verification against published
values (kinematics_check.py): displacer swept volume 120.82 cm3 (published
120.82), compression swept volume 116.29 cm3 (published spread
113.14-118.58 across Babaelahi & Sayyaadi / Prieto & Garcia / Martini-based
compilations), fundamental volume phase 118.3 deg (published phase angle
120 deg). The sinusoidal variant remains available (kinematics="sine")
for quantifying the kinematic model-form difference.

Numerical verification: cyclic-state residual and mesh/cycle refinement are
recorded by numerical_review.py. GPU-3 comparison: 3958 W indicated, 35 %
(Urieli's case study). The loss ladder reduces the discrepancy; it does not
establish experimental validation.
"""
import numpy as np

trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz


def cycle_integral(values, theta):
    """Periodic trapezoid on a uniform grid excluding the duplicate endpoint.

    Summing one value per interval includes the closing interval. A plain
    trapezoid on theta[:-endpoint] omits it and creates an O(1/n) work bias.
    """
    return np.sum(values) * (theta[1] - theta[0])

# GPU-3 geometry (Babaelahi & Sayyaadi 2015; Martini 1983), m^3
GPU3 = dict(Vse=120.82e-6, Vsc=114.13e-6, Ve_cl=30.52e-6, Vc_cl=28.68e-6,
            Vh=70.28e-6, Vk=13.18e-6, Vr=50.55e-6, phase_deg=120.0)
HE = dict(R=2077.0, gamma=1.66)          # helium
HE["cp"] = HE["gamma"] * HE["R"] / (HE["gamma"] - 1.0)
H2 = dict(R=4120.0, gamma=1.41)          # hydrogen (Martini Tables 3-4/3-5 runs)
H2["cp"] = H2["gamma"] * H2["R"] / (H2["gamma"] - 1.0)

# GPU-3 rhombic-drive geometry (Martini CR-168088 Table 3-1; Prieto & Garcia)
RHOMBIC = dict(bore=69.9e-3, crank_r=13.8e-3, rod_L=46.0e-3, ecc=20.8e-3)


def _S(th, rb):
    return np.sqrt(rb["rod_L"] ** 2 - (rb["ecc"] - rb["crank_r"] * np.cos(th)) ** 2)


def rhombic_volumes(th, g, rb=RHOMBIC):
    """Return (Ve, Vc, dVe, dVc) at crank angle th (scalar or array).

    Ve = Ve_cl + A*(y_d,max - y_d(th)); Vc = Vc_cl + A*(2 S(th) - 2 S_min).
    Extrema are evaluated on a fine grid once per call set (cheap and exact
    to grid resolution 2*pi/7200).
    """
    A = np.pi / 4 * rb["bore"] ** 2
    S = _S(th, rb)
    yd = rb["crank_r"] * np.sin(th) + S
    dS = -(rb["ecc"] - rb["crank_r"] * np.cos(th)) * (rb["crank_r"] * np.sin(th)) / S
    dyd = rb["crank_r"] * np.cos(th) + dS
    if not hasattr(rhombic_volumes, "_extrema"):
        grid = np.linspace(0, 2 * np.pi, 7201)
        Sg = _S(grid, rb); ydg = rb["crank_r"] * np.sin(grid) + Sg
        rhombic_volumes._extrema = (ydg.max(), Sg.min())
    yd_max, S_min = rhombic_volumes._extrema
    Ve = g["Ve_cl"] + A * (yd_max - yd)
    Vc = g["Vc_cl"] + A * (2 * S - 2 * S_min)
    return Ve, Vc, -A * dyd, 2 * A * dS


def sine_volumes(th, g):
    Ve = g["Ve_cl"] + 0.5 * g["Vse"] * (1 + np.cos(th))
    Vc = g["Vc_cl"] + 0.5 * g["Vsc"] * (1 + np.cos(th - g["alpha"]))
    dVe = -0.5 * g["Vse"] * np.sin(th)
    dVc = -0.5 * g["Vsc"] * np.sin(th - g["alpha"])
    return Ve, Vc, dVe, dVc


def _derivs(th, y, g, gas, Th, Tk, Tr):
    p, mc, mk, mr, mh, me = y
    R, gam = gas["R"], gas["gamma"]
    if g.get("kinematics", "rhombic") == "rhombic":
        Ve, Vc, dVe, dVc = rhombic_volumes(th, g)
    else:
        Ve, Vc, dVe, dVc = sine_volumes(th, g)
    Tc = p * Vc / (mc * R)
    Te = p * Ve / (me * R)
    ac, bc = p * dVc / R, Vc / (gam * R)
    ae, be = p * dVe / R, Ve / (gam * R)
    bk, br, bh = g["Vk"] / (R * Tk), g["Vr"] / (R * Tr), g["Vh"] / (R * Th)
    # donor-temperature fixed point (signs of dmc, dme pick interface temps)
    Tck, The = (Tk if dmc_prev[0] > 0 else Tc), (Th if dme_prev[0] > 0 else Te)
    for _ in range(6):
        dp = -(ac / Tck + ae / The) / (bc / Tck + be / The + bk + br + bh)
        dmc = (ac + bc * dp) / Tck
        dme = (ae + be * dp) / The
        nTck = Tk if dmc > 0 else Tc
        nThe = Th if dme > 0 else Te
        if nTck == Tck and nThe == The:
            break
        Tck, The = nTck, nThe
    dmc_prev[0], dme_prev[0] = dmc, dme
    dmk, dmr, dmh = bk * dp, br * dp, bh * dp
    gck = -dmc
    gkr = gck - dmk
    grh = gkr - dmr
    ghe = grh - dmh
    return np.array([dp, dmc, dmk, dmr, dmh, dme]), (Tc, Te, gck, gkr, grh, ghe, Ve, Vc)


dmc_prev = [1.0]
dme_prev = [1.0]


def adiabatic(geom=GPU3, gas=HE, Th=977.0, Tk=288.0, p_mean=4.13e6,
              f=41.72, nsteps=720, ncycles=30, kinematics="rhombic"):
    dmc_prev[0] = dme_prev[0] = 1.0
    g = dict(geom); g["alpha"] = np.deg2rad(g["phase_deg"])
    g["kinematics"] = kinematics
    Tr = (Th - Tk) / np.log(Th / Tk)
    # initial masses from Schmidt-like distribution at theta = 0
    if kinematics == "rhombic":
        Ve0, Vc0, _, _ = rhombic_volumes(0.0, g)
    else:
        Ve0, Vc0, _, _ = sine_volumes(0.0, g)
    y = np.array([p_mean,
                  p_mean * Vc0 / (gas["R"] * Tk), p_mean * g["Vk"] / (gas["R"] * Tk),
                  p_mean * g["Vr"] / (gas["R"] * Tr), p_mean * g["Vh"] / (gas["R"] * Th),
                  p_mean * Ve0 / (gas["R"] * Th)])
    dth = 2 * np.pi / nsteps
    hist = None
    for cyc in range(ncycles):
        cycle_start = y.copy()
        rec = []
        for i in range(nsteps):
            th = i * dth
            aux = _derivs(th, y, g, gas, Th, Tk, Tr)[1]
            rec.append((th, y[0], aux[0], aux[1], aux[2], aux[3], aux[4], aux[5]))
            k1 = _derivs(th, y, g, gas, Th, Tk, Tr)[0]
            k2 = _derivs(th + dth / 2, y + k1 * dth / 2, g, gas, Th, Tk, Tr)[0]
            k3 = _derivs(th + dth / 2, y + k2 * dth / 2, g, gas, Th, Tk, Tr)[0]
            k4 = _derivs(th + dth, y + k3 * dth, g, gas, Th, Tk, Tr)[0]
            y = y + (dth / 6) * (k1 + 2 * k2 + 2 * k3 + k4)
        hist = np.array(rec)
        periodic_residual = float(np.max(np.abs(y-cycle_start) / np.maximum(np.abs(cycle_start), 1e-12)))
        if cyc == ncycles // 2:  # mid-run calibration: linear system -> exact rescale
            scale = p_mean / hist[:, 1].mean()
            y = y * scale
    th = hist[:, 0]; p = hist[:, 1]
    Tc_a, Te_a = hist[:, 2], hist[:, 3]
    gck, gkr, grh, ghe = hist[:, 4], hist[:, 5], hist[:, 6], hist[:, 7]
    if kinematics == "rhombic":
        Ve, Vc, dVe, dVc = rhombic_volumes(th, g)
    else:
        Ve, Vc, dVe, dVc = sine_volumes(th, g)
    We = cycle_integral(p * dVe, th); Wc = cycle_integral(p * dVc, th); W = We + Wc
    return dict(theta=th, p=p, Tc=Tc_a, Te=Te_a, gkr=gkr, ghe=ghe, gck=gck,
                We=We, Wc=Wc, W=W, eta=W / We, p_mean_actual=p.mean(),
                power_kW=W * f / 1000, M_kg=y[1:].sum(), periodic_residual=periodic_residual)


if __name__ == "__main__":
    r = adiabatic()
    print(f"mean pressure (actual): {r['p_mean_actual']/1e6:.3f} MPa (target 4.130)")
    print(f"gas mass: {r['M_kg']*1000:.3f} g (published GPU-3 charge ~1.136 g)")
    print(f"We = {r['We']:7.2f} J, Wc = {r['Wc']:7.2f} J, W = {r['W']:7.2f} J/cycle")
    print(f"Rhombic-core indicated power: {r['power_kW']*1000:7.0f} W")
    print(f"Efficiency (W/We): {r['eta']*100:5.2f} %")
    print(f"Te swing: {r['Te'].min():.0f}..{r['Te'].max():.0f} K | Tc swing: {r['Tc'].min():.0f}..{r['Tc'].max():.0f} K")
    print(f"Pressure swing: {r['p'].min()/1e6:.2f}..{r['p'].max()/1e6:.2f} MPa")
