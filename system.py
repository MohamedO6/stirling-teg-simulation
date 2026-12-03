"""
Step 4 - Coupled Stirling + TEG system study (GPU-3-class engine).
Common source: exhaust gas, T_in = 1100 K, heat-capacity rate C = 45 W/K.
Sink: coolant at T_sink (default 300 K).
  BASE : engine alone, cooler straight to sink (Tk = T_sink + 10 K)
  A    : + TEG bank bottoming the exhaust after the heater (PbTe modules),
         exhaust cooled to a stack temperature of 430 K
  B    : + TEG array inside the cooler rejection path (Bi2Te3 modules) -
         Mohamed's in-system concept; the engine cold-end temperature rises
         by the TEG stack + interface approach (the honest trade-off)
  A+B  : both cascades
Engine: adiabatic model + Step-2 loss ladder (eps_regen = 0.95).
"""
import numpy as np
from adiabatic import adiabatic, HE
from losses import tube_dp, regen_dp
from teg import TEGModule

trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
F_HZ = 41.72
EPS_R = 0.95

BI2TE3 = TEGModule()                                            # 127 cpl, 1.4x1.4x1.2 mm
PBTE = TEGModule(leg_area=2e-3 * 2e-3, leg_len=2e-3, material="pbte")


def engine_point(Th, Tk, p_mean=4.13e6, f=F_HZ, fast=False):
    """Returns dict: W_net, Q_h, Q_k (all W), plus per-cycle values."""
    ns, nc = (360, 14) if fast else (720, 30)
    r = adiabatic(Th=Th, Tk=Tk, p_mean=p_mean, f=f, nsteps=ns, ncycles=nc)
    th, p = r["theta"], r["p"]
    omega = 2 * np.pi * f
    Tr = (Th - Tk) / np.log(Th / Tk)
    dp_h, rho_h, _ = tube_dp(r["ghe"] * omega, p, Th, 40, 3.02e-3, 245.3e-3)
    dp_k, rho_k, _ = tube_dp(r["gck"] * omega, p, Tk, 312, 1.08e-3, 46.1e-3)
    dp_r, rho_r = regen_dp(r["gkr"] * omega, p, Tr)
    E_diss = (trapz(np.abs(dp_h) * np.abs(r["ghe"]) / rho_h, th)
              + trapz(np.abs(dp_k) * np.abs(r["gck"]) / rho_k, th)
              + trapz(np.abs(dp_r) * np.abs(r["gkr"]) / rho_r, th))
    m_thr = trapz(np.abs(r["gkr"]), th) / 2
    Q_reg = (1 - EPS_R) * m_thr * HE["cp"] * (Th - Tk)
    Q_cond = 6.9 * (Th - Tk) / 689.0            # scaled GPU-3 estimate, J/cycle
    W_net_cyc = r["W"] - E_diss
    Qh_cyc = r["We"] + Q_reg + Q_cond
    return dict(W_net=W_net_cyc * f, Q_h=Qh_cyc * f, Q_k=(Qh_cyc - W_net_cyc) * f,
                eta_eng=W_net_cyc / Qh_cyc, W_cyc=W_net_cyc, Qh_cyc=Qh_cyc)


def teg_array_from_Q(module, N_mod, Q_target, Tc_j):
    """Solve hot-junction temp so N_mod modules absorb Q_target (W) at
    matched load; returns (P_total W, Th_j). Bisection (Q grows with Th_j)."""
    lo, hi = Tc_j + 0.05, Tc_j + 400.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        q = N_mod * module.operate(mid, Tc_j, 1.0)["Qh"]
        if q < Q_target:
            lo = mid
        else:
            hi = mid
    Th_j = 0.5 * (lo + hi)
    op = module.operate(Th_j, Tc_j, 1.0)
    return N_mod * op["P"], Th_j


def teg_bank_on_stream(module, Q_avail, T_hot_j, T_cold_j):
    """Size a TEG bank to absorb Q_avail at fixed junction temps.
    Returns (P W, N_modules)."""
    op = module.operate(T_hot_j, T_cold_j, 1.0)
    n = Q_avail / op["Qh"]
    return n * op["P"], n


def config_B(Th, p_mean, f, T_sink, dT_int=6.0, N_mod=80, fast=False):
    """Cold-end cascade. Iterates engine <-> TEG to consistency."""
    Tc_j = T_sink + 5.0
    Tk_eng = Tc_j + 30.0
    for _ in range(5):
        e = engine_point(Th, Tk_eng, p_mean, f, fast=fast)
        P_teg, Th_j = teg_array_from_Q(BI2TE3, N_mod, e["Q_k"], Tc_j)
        Tk_new = Th_j + dT_int
        if abs(Tk_new - Tk_eng) < 0.05:
            Tk_eng = Tk_new
            break
        Tk_eng = Tk_new
    e = engine_point(Th, Tk_eng, p_mean, f, fast=fast)
    P_teg, Th_j = teg_array_from_Q(BI2TE3, N_mod, e["Q_k"], Tc_j)
    return dict(engine=e, P_teg=P_teg, Tk_eng=Tk_eng, Th_j=Th_j,
                W_tot=e["W_net"] + P_teg)


def run_reference():
    T_IN, C_EXH, T_SINK = 1100.0, 45.0, 300.0
    Th = 977.0
    print("=" * 78)
    print(f"REFERENCE SCENARIO: exhaust {T_IN:.0f} K, C = {C_EXH:.0f} W/K, sink {T_SINK:.0f} K")
    base = engine_point(Th, T_SINK + 10.0)
    T_e1 = T_IN - base["Q_h"] / C_EXH
    print(f"\nBASE  engine alone: W = {base['W_net']/1000:.2f} kW, Q_h = {base['Q_h']/1000:.2f} kW, "
          f"eta_eng = {base['eta_eng']*100:.1f} %, exhaust after heater {T_e1:.0f} K")
    # --- A: exhaust bottoming, segmented PbTe (hot) + Bi2Te3 (cool), stack 430 K
    P_A, n_A, det_A = exhaust_bottoming(T_e1, C_EXH, 430.0)
    print(f"A     + exhaust TEG (segmented): Q_avail = {C_EXH*(T_e1-430)/1000:.2f} kW -> "
          f"P_teg = {P_A/1000:.2f} kW ({n_A:.0f} modules), W_tot = {(base['W_net']+P_A)/1000:.2f} kW "
          f"(gain {P_A/base['W_net']*100:+.1f} %)")
    # --- B: cold-end cascade, swept over module count (design variable!)
    print("B     cold-end TEG (Bi2Te3) vs module count (sink 300 K, dT_int = 6 K):")
    b_best = None
    for N in (80, 200, 400, 800):
        b = config_B(Th, 4.13e6, F_HZ, T_SINK, N_mod=N)
        print(f"        N = {N:4d}: engine Tk {b['Tk_eng']:.0f} K, P_teg {b['P_teg']:5.0f} W, "
              f"W_tot {b['W_tot']/1000:.2f} kW (net {b['W_tot']-base['W_net']:+.0f} W)")
        if b_best is None or b["W_tot"] > b_best["W_tot"]:
            b_best = b
    b = b_best
    # --- A+B (B at its best N, A segmented on the B-engine exhaust)
    T_e1b = T_IN - b["engine"]["Q_h"] / C_EXH
    P_Ab, n_Ab, _ = exhaust_bottoming(T_e1b, C_EXH, 430.0)
    print(f"A+B   both (B best-N): W_tot = {(b['W_tot']+P_Ab)/1000:.2f} kW "
          f"(gain vs base {(b['W_tot']+P_Ab-base['W_net'])/base['W_net']*100:+.1f} %)")
    Q_avail = C_EXH * (T_IN - 430.0)
    print(f"\nEfficiency on TOTAL exhaust heat available (1100 -> 430 K = {Q_avail/1000:.1f} kW):")
    for name, W in [("BASE", base["W_net"]), ("A", base["W_net"] + P_A),
                    ("B(best)", b["W_tot"]), ("A+B", b["W_tot"] + P_Ab)]:
        print(f"  {name:7s}: eta = {W/Q_avail*100:5.1f} %")
    return base, P_A, b, P_Ab


def exhaust_bottoming(T_stream_in, C, T_stack, T_split=560.0, Tc_j=320.0, approach=12.0):
    """Segmented TEG bottoming of an exhaust stream: PbTe where the stream is
    hot, Bi2Te3 below T_split. Each segment's cold side goes to coolant.
    Returns (P_total W, N_modules, detail list)."""
    P_tot, N_tot, det = 0.0, 0.0, []
    segs = []
    if T_stream_in > T_split:
        segs.append((PBTE, T_stream_in, T_split))
        segs.append((BI2TE3, T_split, T_stack))
    else:
        segs.append((BI2TE3, T_stream_in, T_stack))
    for mod, t1, t2 in segs:
        if t1 <= t2:
            continue
        Q = C * (t1 - t2)
        T_lm = (t1 - t2) / np.log(t1 / t2)
        P, n = teg_bank_on_stream(mod, Q, T_lm - approach, Tc_j)
        P_tot += P; N_tot += n; det.append((mod.material, t1, t2, Q, P, n))
    return P_tot, N_tot, det


def regime_map_B():
    print("\n" + "=" * 78)
    print("REGIME MAP v2 - config B net gain (W) vs engine-alone with the SAME sink.")
    print("Baseline cooler approach = how many K above sink the engine cold end sits")
    print("with direct cooling. B wins only where direct cooling is poor (hot-climate")
    print("air cooling). Sink 300 K, dT_int = 4 K. Rows: baseline approach (K);")
    print("cols: TEG module count.")
    print("             " + "".join(f"{n:>9.0f}" for n in (200, 400, 800)))
    gains = {}
    for appr in (10.0, 25.0, 40.0, 55.0):
        base = engine_point(977.0, 300.0 + appr, fast=True)
        row = []
        for N in (200, 400, 800):
            b = config_B(977.0, 4.13e6, F_HZ, 300.0, dT_int=4.0, N_mod=N, fast=True)
            row.append(b["W_tot"] - base["W_net"])
        gains[appr] = row
        print(f"  appr {appr:4.0f} K " + "".join(f"{v:>9.0f}" for v in row))
    return gains


if __name__ == "__main__":
    # fast-vs-full fidelity check at the reference engine point
    ef = engine_point(977.0, 310.0, fast=True)
    eu = engine_point(977.0, 310.0, fast=False)
    print(f"fidelity check (Tk=310): fast W = {ef['W_net']:.0f} W vs full {eu['W_net']:.0f} W "
          f"({(ef['W_net']/eu['W_net']-1)*100:+.2f} %)")
    run_reference()
    regime_map_B()
