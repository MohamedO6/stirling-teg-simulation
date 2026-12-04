"""
Step 3 - Thermoelectric generator model (Bi2Te3 module), temperature-dependent
properties via piecewise-linear interpolation of representative published
Bi2Te3 data (Goldsmid / CRC Handbook class values; ZT ~ 1 near 350 K).

Model: standard one-dimensional couple equations with Peltier, Joule and
Fourier terms, properties evaluated at the mean junction temperature:
  V_oc = N * alpha_c * (Th - Tc)
  Qh   = alpha_c*N*I*Th + K*(Th-Tc) - 0.5*I^2*R
  P    = I^2 * R_load ,  I = V_oc / (R + R_load)
Internal check: max efficiency must reproduce the textbook ZT formula.
"""
import numpy as np

_T = np.array([300., 350., 400., 450., 500., 550.])
_ALPHA_C = np.array([420., 435., 445., 450., 445., 430.]) * 1e-6   # V/K per couple
_RHO = np.array([10., 11., 12.5, 14.5, 17., 20.]) * 1e-6          # ohm.m per leg
_KTH = np.array([1.55, 1.45, 1.40, 1.42, 1.50, 1.62])             # W/m.K per leg


# PbTe (mid-temperature stage), representative published values
_T2 = np.array([500., 600., 700., 800., 850.])
_ALPHA2 = np.array([340., 380., 410., 430., 435.]) * 1e-6
_RHO2 = np.array([12., 15., 19., 24., 27.]) * 1e-6
_KTH2 = np.array([2.6, 2.3, 2.1, 2.0, 2.0])

MATERIALS = {
    "bi2te3": (_T, _ALPHA_C, _RHO, _KTH),
    "pbte": (_T2, _ALPHA2, _RHO2, _KTH2),
}


def props(Tm, material="bi2te3"):
    tt, aa, rr, kk = MATERIALS[material]
    return (float(np.interp(Tm, tt, aa)), float(np.interp(Tm, tt, rr)),
            float(np.interp(Tm, tt, kk)))


class TEGModule:
    """127-couple Bi2Te3 module, legs 1.4 x 1.4 mm, length 1.2 mm."""
    def __init__(self, n_couples=127, leg_area=1.4e-3 * 1.4e-3, leg_len=1.2e-3,
                 r_factor=1.15, k_factor=1.05, material="bi2te3"):
        # r_factor: electrical contact-resistance allowance; k_factor: thermal
        # bypass (ceramic, filler, radiation) allowance. Set both to 1.0 for the
        # ideal device used in the ZT-formula verification.
        self.N, self.A, self.L = n_couples, leg_area, leg_len
        self.r_factor, self.k_factor = r_factor, k_factor
        self.material = material

    def rk(self, Tm):
        a, rho, k = props(Tm, self.material)
        R = self.N * 2 * rho * self.L / self.A * self.r_factor
        K = self.N * 2 * k * self.A / self.L * self.k_factor
        return a, R, K

    def operate(self, Th, Tc, load_ratio=1.0):
        """load_ratio = R_load / R_int (1.0 = matched). Returns dict."""
        Tm = 0.5 * (Th + Tc)
        a, R, K = self.rk(Tm)
        Voc = self.N * a * (Th - Tc)
        I = Voc / (R * (1 + load_ratio))
        P = I ** 2 * R * load_ratio
        Qh = self.N * a * I * Th + K * (Th - Tc) - 0.5 * I ** 2 * R
        return dict(I=I, V=I * R * load_ratio, P=P, Qh=Qh, eta=P / Qh if Qh > 0 else 0.0,
                    Voc=Voc, R=R, K=K)

    def max_power(self, Th, Tc):
        return self.operate(Th, Tc, 1.0)


# Hot-junction caps [K]: table maxima / practical material limits (round 8 s.5)
HOT_JUNCTION_CAP = {"bi2te3": 550.0, "pbte": 850.0}


def eta_max_formula(Th, Tc, ZTbar):
    s = np.sqrt(1 + ZTbar)
    return (Th - Tc) / Th * (s - 1) / (s + Tc / Th)


if __name__ == "__main__":
    m = TEGModule(r_factor=1.0, k_factor=1.0)   # ideal device for verification
    print("Module check (127 couples Bi2Te3):")
    for Th, Tc in [(350, 300), (400, 300), (500, 300), (550, 320)]:
        r = m.max_power(Th, Tc)
        Tm = 0.5 * (Th + Tc)
        a, rho, k = props(Tm)
        ZT = (a / 2) ** 2 / (rho * k) * Tm * 2 / 2  # per-leg ZT (alpha_leg = a/2)
        ZT = (a / 2) ** 2 / (rho * k) * Tm
        eta_f = eta_max_formula(Th, Tc, ZT)
        print(f"  Th={Th} Tc={Tc}: Pmax={r['P']:5.2f} W, eta={r['eta']*100:5.2f} % "
              f"(ZT-formula eta_max={eta_f*100:5.2f} %, ZTbar={ZT:.2f}, Voc={r['Voc']:.1f} V)")
