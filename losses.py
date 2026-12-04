"""
Step 2b - Decoupled second-order loss ladder on top of the adiabatic core.
Losses: (1) flow-friction dissipation (heater/cooler tubes: Darcy;
regenerator: signed Ergun), (2) regenerator ineffectiveness heat load,
(3) axial conduction (rate form), (4) displacer shuttle heat loss
(Martini CR-168088 eq. 5-55 form). All computed FROM the ideal adiabatic
solution (one-way coupling) -- the standard second-order approach, labelled
as such. Appendix-gap pumping loss and gas-spring hysteresis are NOT
included; they are carried as model-form uncertainty (see manuscript).

REGENERATOR GEOMETRY (reconciled 2026-12-04): 8 parallel canisters,
diameter 22.6 mm, length 22.6 mm, wire 40 um, porosity 0.697
(Martini Table 3-1/3-2; Cheng & Yu 2010 Table 1). Gross cross-section
8 * pi/4 * D^2 = 32.08 cm2; free-flow area = porosity * gross = 22.36 cm2;
void volume = gross * L * porosity = 50.5 cm3 (model Vr = 50.55 cm3).

PRESSURE-DROP CONVENTION (Correction Round 2, 2026-12-04): the PRIMARY
correlation is the standard Ergun equation on the SUPERFICIAL velocity
(mass flow over the GROSS area), with the standard coefficients and
porosity powers. Re-expressing the SAME law in the interstitial
velocity u_i = u_s/eps requires the transformed coefficients
A*eps and B*eps^2 (porosity denominators eps^2 and eps respectively);
regen_dp_transformed() implements that form and the test suite asserts
it returns identical Delta p to machine precision -- a notation change,
not a new model. Inserting the interstitial velocity into the
UNCHANGED standard coefficients (the pre-correction 'freeflow'
option) is a DIFFERENT, more resistive empirical model; it is retained
only as a clearly labelled alternative-resistance sensitivity, never
in headline numbers. The pre-upgrade unprovenanced 24.06 cm2
("legacy") is retained only to reproduce the audited baseline.
"""
import numpy as np
from adiabatic import adiabatic, GPU3, HE, H2, cycle_integral, RHOMBIC

trapz = cycle_integral

REGEN = dict(n_can=8, D=22.6e-3, L=22.6e-3, eps=0.697, dw=40e-6)
REGEN["A_gross"] = REGEN["n_can"] * np.pi / 4 * REGEN["D"] ** 2     # 32.08 cm2
REGEN["A_free"] = REGEN["eps"] * REGEN["A_gross"]                    # 22.36 cm2
REGEN_AREAS = {"gross": REGEN["A_gross"], "freeflow": REGEN["A_free"],
               "legacy": 24.06e-4}   # Prieto & Garcia free-flow area, from
# their different regenerator description (eps = 0.741, L = 24.6 mm);
# inconsistent with the Martini geometry above -- retained only to
# reproduce the audited baseline.

# Gas transport properties (standard tabulated values, power-law in T).
_GASPROP = {  # mu0 at 273 K [Pa s], mu exponent, k0 at 273 K [W/mK], k exponent
    "He": (1.96e-5, 0.68, 0.1513, 0.71),
    "H2": (0.84e-5, 0.70, 0.1820, 0.70),
}
GASES = {"He": HE, "H2": H2}


def _gas_name(gas):
    return "H2" if gas["R"] > 3000 else "He"


def mu_gas(T, gas=HE):
    mu0, ex, _, _ = _GASPROP[_gas_name(gas)]
    return mu0 * (T / 273.0) ** ex


def k_gas(T, gas=HE):
    _, _, k0, ex = _GASPROP[_gas_name(gas)]
    return k0 * (T / 273.0) ** ex


def mu_he(T):                       # backward-compatible helium viscosity
    return mu_gas(T, HE)


def tube_dp(mdot, p, T, n_tubes, d, L, gas=HE):
    R = gas["R"]
    rho = p / (R * T)
    A = n_tubes * np.pi / 4 * d ** 2
    u = mdot / (rho * A)
    Re = rho * np.abs(u) * d / mu_gas(T, gas)
    f = np.where(Re < 2300, 64.0 / np.maximum(Re, 1.0), 0.316 * np.maximum(Re, 1.0) ** -0.25)
    return f * (L / d) * rho * u * np.abs(u) / 2, rho, u


def regen_dp(mdot, p, Tr, gas=HE, area="gross"):
    """Signed Ergun pressure drop across the wire-mesh regenerator.
    `area` selects the flow area used to form the velocity:
    'gross' (PRIMARY: standard Ergun equation on the superficial
    velocity over the gross/frontal area), 'freeflow' (ALTERNATIVE
    resistance model: interstitial velocity inserted into the unchanged
    standard coefficients -- a different empirical model, used only as
    a labelled sensitivity), 'legacy' (the pre-upgrade unprovenanced
    24.06 cm2, baseline reproduction only)."""
    eps, dw, L = REGEN["eps"], REGEN["dw"], REGEN["L"]
    A_flow = REGEN_AREAS[area] if isinstance(area, str) else float(area)
    rho = p / (gas["R"] * Tr)
    # 'gross': u is the superficial velocity. 'freeflow': u is the
    # interstitial (pore) velocity. The label follows the area used.
    u = mdot / (rho * A_flow)
    mu = mu_gas(Tr, gas)
    dp = L * (150 * mu * (1 - eps) ** 2 / (eps ** 3 * dw ** 2) * u
              + 1.75 * (1 - eps) / (eps ** 3 * dw) * rho * u * np.abs(u))
    return dp, rho


def regen_dp_transformed(mdot, p, Tr, gas=HE):
    """The SAME standard Ergun law re-expressed in interstitial velocity.
    With u_s = eps * u_i, A*u_s + B*rho*u_s*|u_s| becomes
    (A*eps)*u_i + (B*eps^2)*rho*u_i*|u_i|; the porosity denominators
    become eps^2 (viscous) and eps (inertial). Must return exactly the
    regen_dp(..., area='gross') result -- asserted in tests_physics.py.
    This is a change of variables, not a different correlation."""
    eps, dw, L = REGEN["eps"], REGEN["dw"], REGEN["L"]
    rho = p / (gas["R"] * Tr)
    u_i = mdot / (rho * REGEN["A_free"])         # interstitial velocity
    mu = mu_gas(Tr, gas)
    A_c = 150 * mu * (1 - eps) ** 2 / (eps ** 2 * dw ** 2)
    B_c = 1.75 * (1 - eps) / (eps * dw)
    dp = L * (A_c * u_i + B_c * rho * u_i * np.abs(u_i))
    return dp, rho


# Shuttle loss (Martini eq. 5-55 form, SI): Q = (pi/8)(1+XB) k_g D S^2 dT /
# (gap * L_d). Only the product gap*L_d is needed; it follows from the
# measured displacer annular clearance volume 3.34 cm3 (Martini Table 3-2):
# gap*L_d = V_annulus / (pi * D) = 1.521e-5 m2. XB = 0 (near-sinusoidal
# factor of the source formula; rhombic waveform correction not applied).
GAP_TIMES_LD = 3.34e-6 / (np.pi * RHOMBIC["bore"])


def shuttle_rate(Th, Tk, gas=HE, stroke=31.49e-3):
    Tm = 0.5 * (Th + Tk)
    return (np.pi / 8) * k_gas(Tm, gas) * RHOMBIC["bore"] * stroke ** 2 \
        * (Th - Tk) / GAP_TIMES_LD


C_COND = 0.4178     # W/K, housing conduction rate coefficient (see system.py)


def ladder_point(Th, Tk, p_mean=4.13e6, f=41.72, gas=HE, kinematics="rhombic",
                 eps_regen=0.95, dp_factor=1.0, regen_area="gross",
                 shuttle=True, fast=False):
    """Full second-order point: adiabatic core + loss ladder.
    Returns W_net, Q_h, Q_k [W], eta_eng and per-cycle diagnostics."""
    ns, nc = (360, 14) if fast else (720, 30)
    r = adiabatic(Th=Th, Tk=Tk, p_mean=p_mean, f=f, gas=gas,
                  nsteps=ns, ncycles=nc, kinematics=kinematics)
    th, p = r["theta"], r["p"]
    omega = 2 * np.pi * f
    Tr = (Th - Tk) / np.log(Th / Tk)
    dp_h, rho_h, _ = tube_dp(r["ghe"] * omega, p, Th, 40, 3.02e-3, 245.3e-3, gas=gas)
    dp_k, rho_k, _ = tube_dp(r["gck"] * omega, p, Tk, 312, 1.08e-3, 46.1e-3, gas=gas)
    dp_r, rho_r = regen_dp(r["gkr"] * omega, p, Tr, gas=gas, area=regen_area)
    E_diss = dp_factor * (trapz(np.abs(dp_h) * np.abs(r["ghe"]) / rho_h, th)
              + trapz(np.abs(dp_k) * np.abs(r["gck"]) / rho_k, th)
              + trapz(np.abs(dp_r) * np.abs(r["gkr"]) / rho_r, th))
    m_thr = trapz(np.abs(r["gkr"]), th) / 2      # one-direction throughput, kg/cycle
    Q_reg = (1 - eps_regen) * m_thr * gas["cp"] * (Th - Tk)
    Q_cond = C_COND * (Th - Tk) / f              # rate form: J/cycle
    Q_sh = shuttle_rate(Th, Tk, gas=gas) / f if shuttle else 0.0
    W_net_cyc = r["W"] - E_diss
    Qh_cyc = r["We"] + Q_reg + Q_cond + Q_sh
    return dict(W_net=W_net_cyc * f, Q_h=Qh_cyc * f, Q_k=(Qh_cyc - W_net_cyc) * f,
                eta_eng=W_net_cyc / Qh_cyc, W_cyc=W_net_cyc, Qh_cyc=Qh_cyc,
                W_ideal_cyc=r["W"], E_diss_cyc=E_diss, Q_reg_cyc=Q_reg,
                Q_cond_cyc=Q_cond, Q_sh_cyc=Q_sh, M_kg=r["M_kg"],
                periodic_residual=r["periodic_residual"])


def ladder(eps_regen=0.95):
    """Benchmark-point wrapper (GPU-3: He, 4.13 MPa, 41.72 Hz, 977/288 K)."""
    out = ladder_point(977.0, 288.0, eps_regen=eps_regen)
    out.update(W1=out["W_net"], power_net_kW=out["W_net"] / 1000,
               eta_net=out["eta_eng"], m_thr_g=np.nan)
    return out


if __name__ == "__main__":
    print("GPU-3 point: He, 4.13 MPa, 41.72 Hz, 977/288 K. Experiment: 3958 W, 35.0 %")
    print(f"Regenerator: gross {REGEN['A_gross']*1e4:.2f} cm2, free-flow "
          f"{REGEN['A_free']*1e4:.2f} cm2, void {REGEN['A_gross']*REGEN['L']*REGEN['eps']*1e6:.1f} cm3")
    for kin in ("rhombic", "sine"):
        for area in ("gross", "freeflow", "legacy"):
            L = ladder_point(977.0, 288.0, kinematics=kin, regen_area=area)
            print(f"  {kin:8s} Ergun[{area:8s}]: core {L['W_ideal_cyc']*41.72:.0f} W, "
                  f"E_diss {L['E_diss_cyc']:.1f} J, net {L['W_net']:.0f} W / {L['eta_eng']*100:.1f} %, "
                  f"Q_h {L['Q_h']/1000:.2f} kW (Q_reg {L['Q_reg_cyc']:.0f} J, Q_sh {L['Q_sh_cyc']:.1f} J)")
