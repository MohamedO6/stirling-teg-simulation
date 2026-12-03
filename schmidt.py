"""
Step 1 - Ideal Schmidt (isothermal) analysis of a Stirling engine.

Assumptions (textbook Schmidt): expansion & compression spaces isothermal at
Th / Tc, regenerator at log-mean temperature with PERFECT regeneration,
sinusoidal volume variations, no pressure drops, ideal gas.

Built-in verification: with perfect regeneration the Schmidt efficiency must
equal the Carnot efficiency between Th and Tc. If the numbers do not confirm
that, the implementation is wrong - the theory itself is the test.
"""
import numpy as np

trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz


def schmidt(Vse, Vsc, Ve_cl, Vc_cl, Vh, Vr, Vk, Th, Tc, p_mean,
            phase_deg=90.0, n=1440):
    """All volumes in m^3, temperatures in K, p_mean in Pa.
    phase_deg: angle by which the expansion volume variation LEADS the
    compression volume variation (positive-work convention)."""
    Tr = (Th - Tc) / np.log(Th / Tc)          # regenerator log-mean temp
    th = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    a = np.deg2rad(phase_deg)
    Ve = Ve_cl + 0.5 * Vse * (1.0 + np.cos(th))
    Vc = Vc_cl + 0.5 * Vsc * (1.0 + np.cos(th - a))
    S = Ve / Th + Vh / Th + Vr / Tr + Vk / Tc + Vc / Tc
    p_raw = 1.0 / S                            # p proportional to 1/S
    p = p_raw * (p_mean / p_raw.mean())        # scale mass -> target p_mean
    dVe = -0.5 * Vse * np.sin(th)              # analytic dVe/dtheta
    dVc = -0.5 * Vsc * np.sin(th - a)          # analytic dVc/dtheta
    We = trapz(p * dVe, th)                    # expansion work  (+)
    Wc = trapz(p * dVc, th)                    # compression work (-)
    W = We + Wc
    return {
        "theta_deg": np.rad2deg(th), "p_Pa": p,
        "V_tot_m3": Ve + Vc + Vh + Vr + Vk,
        "We_J": We, "Wc_J": Wc, "W_J": W,
        "eta": W / We, "eta_carnot": 1.0 - Tc / Th,
        "p_min_Pa": p.min(), "p_max_Pa": p.max(),
    }


if __name__ == "__main__":
    # Nominal GPU-3-class operating point (textbook values, smoke test only;
    # the formal validation against published GPU-3 data is Step 2).
    r = schmidt(
        Vse=120.8e-6, Vsc=120.8e-6,          # swept volumes (m^3)
        Ve_cl=30e-6, Vc_cl=30e-6,            # clearance volumes
        Vh=70e-6, Vr=75e-6, Vk=35e-6,        # heater / regenerator / cooler dead vol
        Th=977.0, Tc=288.0,                  # hot / cold temperature (K)
        p_mean=4.13e6,                       # mean cycle pressure (Pa)
        phase_deg=90.0, n=230400,
    )
    f = 41.67                                # Hz  (2500 rpm)
    print(f"Expansion work   We = {r['We_J']:8.2f} J/cycle")
    print(f"Compression work Wc = {r['Wc_J']:8.2f} J/cycle")
    print(f"Net work          W = {r['W_J']:8.2f} J/cycle")
    print(f"Indicated power @ {f} Hz = {r['W_J']*f/1000:6.2f} kW")
    print(f"Pressure swing: {r['p_min_Pa']/1e6:.2f} .. {r['p_max_Pa']/1e6:.2f} MPa")
    print(f"Schmidt efficiency = {r['eta']*100:6.3f} %")
    print(f"Carnot efficiency  = {r['eta_carnot']*100:6.3f} %")
    print(f"Match (theory check): {abs(r['eta']-r['eta_carnot']) < 5e-4}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.2, 4.6), dpi=150)
    ax.plot(r["V_tot_m3"] * 1e6, r["p_Pa"] / 1e6, lw=1.8, color="#1a5276")
    ax.set_xlabel("Total volume (cm$^3$)")
    ax.set_ylabel("Pressure (MPa)")
    ax.set_title("Step 1 - Schmidt P-V diagram (GPU-3-class nominal point)\n"
                 f"W = {r['W_J']:.1f} J/cycle,  P = {r['W_J']*f/1000:.2f} kW @ 2500 rpm,  "
                 f"$\\eta$ = {r['eta']*100:.1f}% = Carnot")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("step1_pv.png")
    print("saved step1_pv.png")
