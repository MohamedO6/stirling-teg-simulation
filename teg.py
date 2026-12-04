"""
Step 3 - Thermoelectric generator model with TRACEABLE property data
(rebuilt 2026-12-04; replaces the illustrative arrays of the audited
baseline). Full provenance for every anchor: MODEL_INPUTS.md s.3.

Construction (all steps declared; nothing digitised from figures):
- Bi2Te3 legs: p = Bi0.5Sb1.5Te3 class, n = Bi2Te2.7Se0.3 class.
  alpha(T) and rho(T) per leg: the temperature-dependent polynomials of
  Heliyon 8 (2022) e10025 Table 2 (published fits to refs [33-35] of that
  paper), cross-checked at 300-500 K against the measured compilation of
  Freer et al., J. Phys. Energy 4 (2022) 022002, Table 1 (Tellurides section, Ghosh & Biswas) (agreement inside
  the specimen spread; see MODEL_INPUTS). Total k per leg: measured
  total-k ("(kT)") rows of the same compilation -- p: 1.03 W/mK at
  323 K, 1.09 at 500 K; n: 1.14 at 398 K (held constant; single anchor).
  The Heliyon n-type k polynomial (2.25-2.93 W/mK) is NOT used: it
  conflicts with the measured total-k rows. The Heliyon p-type k
  polynomial as printed is a misprint and is not used either.
- PbTe legs: p = PbTe:Na (n_H ~ 9e19), n = PbTe0.9988I0.0012; measured
  anchors at 300 K and 750/723 K from Freer et al. Table 1 (S, sigma,
  kappa_L). rho = 1/sigma [derived]. Total k = kappa_L + L*sigma*T with
  Lorenz number L = 2.0e-8 V^2/K^2 (declared assumption). Between the
  anchors: piecewise-linear interpolation (disclosed); above the top
  anchor: linear extrapolation of S and rho, kappa_L clamped (declared).
  This RESOLVES the sub-500 K PbTe gap with measured 300 K anchors; the
  400-500 K interval is interpolation between measured endpoints, not
  measurement.
- Module factors: r_factor = 1.15 (electrical contact allowance;
  equivalent to rho_c ~ 9-15 uOhm cm2 at the leg lengths used, inside
  the measured 1e-7..1e-5 Ohm cm2 range and near the device-level
  multiplier 1.095 of Cell Rep. Phys. Sci. 2 (2021) 100412);
  k_factor = 1.05 (thermal bypass allowance; plausible for the
  high-fill-factor Bi2Te3 module only -- for the PbTe stage it assumes
  effective encapsulation and a 1.05/1.15/1.30 sensitivity is reported).

Model: standard 1-D couple equations (mean-temperature properties);
teg_seg.py provides the segmented BVP check on leg-averaged properties.
"""
import numpy as np

# ---- Bi2Te3: Heliyon 8 (2022) e10025 Table 2 polynomials (T in K) --------
def _bi_p_alpha(T):
    return (2.71e-3 - 2.58e-5 * T + 9.59e-8 * T ** 2 - 1.51e-10 * T ** 3
            + 8.53e-14 * T ** 4)

def _bi_p_rho(T):
    return 3.94e-5 - 3.12e-7 * T + 9.52e-10 * T ** 2 - 8.07e-13 * T ** 3

def _bi_n_alpha(T):
    return 4.29e-5 - 9.75e-7 * T + 9.56e-10 * T ** 2 + 1.39e-13 * T ** 3

def _bi_n_rho(T):
    return 5.40e-5 - 3.40e-7 * T + 8.29e-10 * T ** 2 - 6.06e-13 * T ** 3

_TB = np.arange(300.0, 551.0, 25.0)
BI2TE3 = dict(
    T=_TB,
    ap=_bi_p_alpha(_TB), rp=_bi_p_rho(_TB),
    kp=np.interp(_TB, [323.0, 500.0], [1.03, 1.09]),
    an=_bi_n_alpha(_TB), rn=_bi_n_rho(_TB),
    kn=np.full_like(_TB, 1.14))

# ---- PbTe: measured anchors, Freer et al. 2022 Table 1 -------------------
LORENZ = 2.0e-8                       # V^2/K^2, declared
# p-PbTe:Na [95]:        T, S [uV/K], sigma [S/cm], kappa_L
_PB_P = [(300.0, 62.0, 2840.0, 2.05), (750.0, 270.0, 338.0, 0.80)]
# n-PbTe0.9988I0.0012 [105]
_PB_N = [(300.0, -83.0, 3436.0, 1.53), (723.0, -206.0, 571.0, 0.78)]


def _pbte_leg(anchors, Tq):
    Ta = np.array([a[0] for a in anchors])
    S = np.array([a[1] for a in anchors]) * 1e-6
    rho = 1.0 / (100.0 * np.array([a[2] for a in anchors]))
    kL = np.array([a[3] for a in anchors])
    S_q = np.interp(Tq, Ta, S)
    rho_q = np.interp(Tq, Ta, rho)
    kL_q = np.interp(Tq, Ta, kL)
    hi = Tq > Ta[-1]                       # declared extrapolation > top anchor
    if np.any(hi):
        sS = (S[-1] - S[0]) / (Ta[-1] - Ta[0])
        sr = (rho[-1] - rho[0]) / (Ta[-1] - Ta[0])
        S_q = np.where(hi, S[-1] + sS * (Tq - Ta[-1]), S_q)
        rho_q = np.where(hi, rho[-1] + sr * (Tq - Ta[-1]), rho_q)
    k_q = kL_q + LORENZ * Tq / rho_q       # total k = kappa_L + L sigma T
    return S_q, rho_q, k_q


_TP = np.arange(300.0, 851.0, 25.0)
_ap, _rp, _kp = _pbte_leg(_PB_P, _TP)
_an, _rn, _kn = _pbte_leg(_PB_N, _TP)
PBTE = dict(T=_TP, ap=_ap, rp=_rp, kp=_kp, an=_an, rn=_rn, kn=_kn)

MATERIALS_LEGS = {"bi2te3": BI2TE3, "pbte": PBTE}


def leg_props(Tm, material="bi2te3"):
    """Per-leg (alpha_p, rho_p, k_p, alpha_n, rho_n, k_n) at Tm [K]."""
    d = MATERIALS_LEGS[material]
    return tuple(float(np.interp(Tm, d["T"], d[key]))
                 for key in ("ap", "rp", "kp", "an", "rn", "kn"))


def props(Tm, material="bi2te3"):
    """(alpha_couple, rho_leg_mean, k_leg_mean) -- the interface used by
    TEGModule.rk and teg_seg (symmetric-leg formulation on leg-averaged
    properties; R and K use (rho_p + rho_n) and (k_p + k_n) exactly)."""
    ap, rp, kp, an, rn, kn = leg_props(Tm, material)
    return ap - an, 0.5 * (rp + rn), 0.5 * (kp + kn)


# Backward-compatible (alpha_c, rho, k) table view
def _table(material):
    d = MATERIALS_LEGS[material]
    return (d["T"], d["ap"] - d["an"], 0.5 * (d["rp"] + d["rn"]),
            0.5 * (d["kp"] + d["kn"]))

MATERIALS = {m: _table(m) for m in MATERIALS_LEGS}


class TEGModule:
    """127-couple module, legs 1.4 x 1.4 mm, length 1.2 mm (Bi2Te3 stage);
    geometry is overridden per stage by the system model."""
    def __init__(self, n_couples=127, leg_area=1.4e-3 * 1.4e-3, leg_len=1.2e-3,
                 r_factor=1.15, k_factor=1.05, material="bi2te3"):
        self.N, self.A, self.L = n_couples, leg_area, leg_len
        self.r_factor, self.k_factor = r_factor, k_factor
        self.material = material

    def rk(self, Tm):
        a, rho, k = props(Tm, self.material)
        R = self.N * 2 * rho * self.L / self.A * self.r_factor
        K = self.N * 2 * k * self.A / self.L * self.k_factor
        return a, R, K

    def operate(self, Th, Tc, load_ratio=1.0):
        Tm = 0.5 * (Th + Tc)
        a, R, K = self.rk(Tm)
        Voc = self.N * a * (Th - Tc)
        I = Voc / (R * (1 + load_ratio))
        P = I ** 2 * R * load_ratio
        Qh = self.N * a * I * Th + K * (Th - Tc) - 0.5 * I ** 2 * R
        return dict(I=I, V=I * R * load_ratio, P=P, Qh=Qh,
                    eta=P / Qh if Qh > 0 else 0.0, Voc=Voc, R=R, K=K)

    def max_power(self, Th, Tc):
        return self.operate(Th, Tc, 1.0)


HOT_JUNCTION_CAP = {"bi2te3": 550.0, "pbte": 850.0}


def eta_max_formula(Th, Tc, ZTbar):
    s = np.sqrt(1 + ZTbar)
    return (Th - Tc) / Th * (s - 1) / (s + Tc / Th)


if __name__ == "__main__":
    print("Traceable property tables (couple level):")
    for mat, Ts in [("bi2te3", [300, 350, 400, 450, 500, 550]),
                    ("pbte", [300, 400, 500, 600, 700, 800, 850])]:
        for T in Ts:
            ap, rp, kp, an, rn, kn = leg_props(T, mat)
            ac = ap - an
            ZT = ac ** 2 * T / ((rp + rn) * (kp + kn))
            print(f"  {mat} {T:3.0f} K: a_c {ac*1e6:5.0f} uV/K, rho_p {rp*1e6:5.1f}, "
                  f"rho_n {rn*1e6:5.1f} uOhm m, k_p {kp:.2f}, k_n {kn:.2f}, ZT {ZT:.2f}")
    m = TEGModule(r_factor=1.0, k_factor=1.0)
    print("Module check vs ZT formula (ideal device):")
    for Th, Tc in [(350, 300), (400, 300), (500, 300), (550, 320)]:
        r = m.max_power(Th, Tc)
        Tm = 0.5 * (Th + Tc)
        a, rho, k = props(Tm)
        ZT = (a / 2) ** 2 / (rho * k) * Tm
        print(f"  {Th}/{Tc}: Pmax {r['P']:5.2f} W, eta {r['eta']*100:5.2f} % "
              f"(formula {eta_max_formula(Th, Tc, ZT)*100:5.2f} %, ZT {ZT:.2f})")
