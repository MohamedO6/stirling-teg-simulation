"""
Step 2b - Decoupled second-order loss ladder on top of the adiabatic core.
Losses: (1) flow-friction dissipation (heater/cooler tubes: Darcy;
regenerator: Ergun), (2) regenerator ineffectiveness heat load,
(3) axial conduction through the regenerator housings (order-of-magnitude).
All computed FROM the ideal adiabatic solution (one-way coupling), which is
the standard second-order approach and is labelled as such.
"""
import numpy as np
from adiabatic import adiabatic, GPU3, HE, cycle_integral

trapz = cycle_integral


def mu_he(T):                       # helium viscosity, Pa.s (power-law approx)
    return 1.96e-5 * (T / 273.0) ** 0.68


def tube_dp(mdot, p, T, n_tubes, d, L, R=2077.0):
    rho = p / (R * T)
    A = n_tubes * np.pi / 4 * d ** 2
    u = mdot / (rho * A)
    Re = rho * np.abs(u) * d / mu_he(T)
    f = np.where(Re < 2300, 64.0 / np.maximum(Re, 1.0), 0.316 * np.maximum(Re, 1.0) ** -0.25)
    return f * (L / d) * rho * u * np.abs(u) / 2, rho, u


def regen_dp(mdot, p, Tr, R=2077.0):
    # Ergun equation across the wire-mesh matrix
    eps, dw, L = 0.697, 40e-6, 22.6e-3          # porosity, wire dia, length
    A_flow = 24.06e-4                            # m^2, assumed superficial-flow reference
    rho = p / (R * Tr)
    u = mdot / (rho * A_flow)                    # superficial velocity under this convention
    mu = mu_he(Tr)
    # Signed Ergun form (review round 8, section 1): BOTH terms must be odd in
    # u so the pressure gradient reverses with the flow; the previous form used
    # |u| in the viscous term, which kept that term positive in reverse flow
    # and understated |dp| (hence dissipation) over half the cycle. u here is
    # interpreted as superficial velocity. Exact provenance and the area
    # convention of the inherited 24.06 cm2 value remain unverified.
    dp = L * (150 * mu * (1 - eps) ** 2 / (eps ** 3 * dw ** 2) * u
              + 1.75 * (1 - eps) / (eps ** 3 * dw) * rho * u * np.abs(u))
    return dp, rho


def ladder(eps_regen=0.95):
    r = adiabatic()
    th, p = r["theta"], r["p"]
    f_hz = 41.72; omega = 2 * np.pi * f_hz
    Th, Tk = 977.0, 288.0; Tr = (Th - Tk) / np.log(Th / Tk)
    # mass flows kg/s through each component (g arrays are kg/rad)
    mdot_h = r["ghe"] * omega
    mdot_k = r["gck"] * omega
    mdot_r = r["gkr"] * omega
    dp_h, rho_h, _ = tube_dp(mdot_h, p, Th, 40, 3.02e-3, 245.3e-3)
    dp_k, rho_k, _ = tube_dp(mdot_k, p, Tk, 312, 1.08e-3, 46.1e-3)
    dp_r, rho_r = regen_dp(mdot_r, p, Tr)
    # dissipated energy per cycle: int |dp| * |g| / rho dtheta
    E_diss = (trapz(np.abs(dp_h) * np.abs(r["ghe"]) / rho_h, th)
              + trapz(np.abs(dp_k) * np.abs(r["gck"]) / rho_k, th)
              + trapz(np.abs(dp_r) * np.abs(r["gkr"]) / rho_r, th))
    W1 = r["W"] - E_diss
    # regenerator ineffectiveness
    m_thr = trapz(np.abs(r["gkr"]), th) / 2      # one-direction throughput, kg/cycle
    Q_reg = (1 - eps_regen) * m_thr * HE["cp"] * (Th - Tk)
    # conduction through 8 regenerator housings (stainless, order-of-magnitude)
    A_wall = 8 * np.pi * 22.6e-3 * 1.0e-3
    Q_cond_rate = 16.6 * A_wall * (Th - Tk) / 22.6e-3     # W
    Q_cond = Q_cond_rate / f_hz                            # J/cycle
    Qh = r["We"] + Q_reg + Q_cond
    return dict(W_ideal=r["W"], eta_ideal=r["eta"], E_diss=E_diss, W_net=W1,
                m_thr_g=m_thr * 1000, Q_reg=Q_reg, Q_cond=Q_cond, Qh=Qh,
                eta_net=W1 / Qh, dp_h_max=np.abs(dp_h).max() / 1e6,
                dp_r_max=np.abs(dp_r).max() / 1e6, dp_k_max=np.abs(dp_k).max() / 1e6,
                power_net_kW=W1 * f_hz / 1000)


if __name__ == "__main__":
    print("GPU-3 point: He, 4.13 MPa, 41.72 Hz, 977/288 K. Experiment: 3958 W, 35.0 %")
    for eps in (0.97, 0.95, 0.90):
        L = ladder(eps)
        print(f"\neps_regen = {eps:.2f}: throughput {L['m_thr_g']:.3f} g/cycle, "
              f"Q_reg-loss {L['Q_reg']:.0f} J, Q_cond {L['Q_cond']:.1f} J")
        print(f"  friction dissipation {L['E_diss']:.1f} J/cycle "
              f"(dp peaks: heater {L['dp_h_max']:.3f}, regen {L['dp_r_max']:.3f}, cooler {L['dp_k_max']:.3f} MPa)")
        print(f"  LADDER: ideal adiabatic {L['W_ideal']*41.72:.0f} W / {L['eta_ideal']*100:.1f} %"
              f"  ->  with losses {L['power_net_kW']*1000:.0f} W / {L['eta_net']*100:.1f} %")
