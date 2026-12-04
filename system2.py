"""
Step 4 v2 - Coupled Stirling + TEG system study, REBUILT after external review.
Fixes vs v1:
  * Heater is a finite heat exchanger: source 1100 K at C = 150 W/K, heater
    conductance UA_H = 300 W/K. A design point (Th, p, f) is FEASIBLE only if
    the exchanger can deliver the engine's heat duty at that Th
    (UA_required <= UA_H, stream outlet stays above Th). Active paper
    references fix Th=981 K and check this constraint; the search varies
    Th within it. solve_coupled is a separate optional diagnostic.
  * Fair cooling: BASE and config B reject through the SAME cold-side
    exchanger (conductance UA_C) and the same interface allowance DT_IF.
    B's extra engine-side interface dT_int is its own design variable.
    Engine output at B's cold-end temperature without adding generation
    gives an algebraic penalty decomposition, not a passive-circuit solve.
  * TEG electrical output carries a stated 0.95 conversion/matching factor.
  * eta_ref is retained for historical compatibility. The active search
    uses eta_ext based on each design's extracted source heat.
"""
import numpy as np
from system import engine_point, teg_array_from_Q, exhaust_bottoming, BI2TE3

T_SRC, C_SRC, UA_H = 1100.0, 150.0, 300.0
DT_IF = 4.0            # interface approach on the rejection path (both configs)
ETA_ELEC = 0.95        # TEG DC conditioning / matching factor (stated)
T_REF_STACK = 430.0    # fixed reference for eta_ref

COOLING = {            # name: (T_amb K, UA_C W/K)
    "water (300 K)": (300.0, 950.0),
    "air, mild (305 K)": (305.0, 475.0),
    "air, hot climate (315 K)": (315.0, 300.0),
}


def ua_required(Qh, Th):
    """Conductance a heater exchanger needs to deliver Qh to an isothermal
    engine side at Th from the source stream. inf if stream outlet <= Th."""
    T_out = T_SRC - Qh / C_SRC
    if T_out <= Th + 0.5:
        return np.inf, T_out
    d1, d2 = T_SRC - Th, T_out - Th
    lmtd = (d1 - d2) / np.log(d1 / d2)
    return Qh / lmtd, T_out


def solve_coupled(p_mean, f, Tk, fast=True):
    """Solve heater-gas temperature Th from source + UA_H (bisection on
    UA_required(Th) = UA_H; UA_required grows monotonically with Th)."""
    lo, hi = Tk + 60.0, T_SRC - 3.0
    e_lo = engine_point(lo, Tk, p_mean, f, fast=fast)
    if ua_required(e_lo["Q_h"], lo)[0] > UA_H:
        return None                      # source cannot sustain even lo
    for _ in range(9):
        mid = 0.5 * (lo + hi)
        e = engine_point(mid, Tk, p_mean, f, fast=fast)
        if ua_required(e["Q_h"], mid)[0] <= UA_H:
            lo = mid
        else:
            hi = mid
    Th = lo
    e = engine_point(Th, Tk, p_mean, f, fast=fast)
    _, T_out = ua_required(e["Q_h"], Th)
    return dict(Th=Th, engine=e, T_out=T_out)


def base_point(Th, p_mean, f, T_amb, UA_c, fast=True, **ekw):
    """Engine alone; cold end set by the shared cold-side exchanger."""
    Tk = T_amb + DT_IF + 8.0
    for _ in range(4):
        e = engine_point(Th, Tk, p_mean, f, fast=fast, **ekw)
        Tk_new = T_amb + DT_IF + e["Q_k"] / UA_c
        if abs(Tk_new - Tk) < 0.05:
            Tk = Tk_new
            break
        Tk = Tk_new
    e = engine_point(Th, Tk, p_mean, f, fast=fast, **ekw)
    return dict(engine=e, Tk=Tk, W_tot=e["W_net"], P_teg=0.0)


def config_B2(Th, p_mean, f, T_amb, UA_c, dT_int=6.0, N_mod=400, fast=True, module=None, **ekw):
    """Cold-end TEG with the SAME cold-side exchanger as BASE.
    Path: engine -dT_int-> TEG hot junction ... TEG cold junction -DT_IF->
    cold-side HX (UA_c) -> ambient.
    Round-8 (s.4): the HX carries only the heat the TEG did NOT extract,
    Q_k - P_gross; gross generation, delivered power (x ETA_ELEC) and the
    conversion loss (dissipated in the power conditioner, outside the
    thermal path) are reported separately. Fixed-point iteration runs to
    |dTk| < 0.01 K (max 50) and reports its residual; an array that cannot
    absorb Q_k below the material cap makes the design INFEASIBLE."""
    if not np.isfinite(N_mod) or N_mod < 0:
        raise ValueError('N_mod must be finite and non-negative')
    if N_mod < 1:
        base = base_point(Th, p_mean, f, T_amb, UA_c, fast=fast, **ekw)
        residual = abs(base['Tk'] - (T_amb + DT_IF + base['engine']['Q_k'] / UA_c))
        return dict(base, P_teg_gross=0.0, Th_j=base['Tk'], Tc_j=base['Tk'],
                    feasible=residual < 0.05, converged=residual < 0.05,
                    resid_K=residual, bypass=True, N_mod=0)
    Tk = T_amb + DT_IF + 25.0
    P_gross, Th_j, Tc_j = 0.0, Tk - dT_int, T_amb + DT_IF
    converged, resid = False, float("inf")
    for _ in range(50):
        e = engine_point(Th, Tk, p_mean, f, fast=fast, **ekw)
        Tc_j = T_amb + DT_IF + (e["Q_k"] - P_gross) / UA_c
        try:
            P_new, Th_j = teg_array_from_Q(module or BI2TE3, N_mod, e["Q_k"], Tc_j)
        except (RuntimeError, ValueError):
            return dict(feasible=False, N_mod=N_mod)
        resid = abs(Th_j + dT_int - Tk)
        Tk, P_gross = Th_j + dT_int, P_new
        if resid < 0.01:
            converged = True
            break
    e = engine_point(Th, Tk, p_mean, f, fast=fast, **ekw)
    Tc_j = T_amb + DT_IF + (e["Q_k"] - P_gross) / UA_c
    P_del = P_gross * ETA_ELEC
    return dict(engine=e, P_teg=P_del, P_teg_gross=P_gross, Tk=Tk, Th_j=Th_j,
                Tc_j=Tc_j, W_tot=e["W_net"] + P_del, feasible=converged,
                converged=converged, resid_K=resid)


def bottoming(T_out, T_stack, T_amb):
    """Config A on the post-heater stream; TEG cold junctions on a coolant
    loop at T_amb + 10 K. Returns (P_elec W, N_modules)."""
    P, n, _ = exhaust_bottoming(T_out, C_SRC, T_stack, Tc_j=T_amb + 10.0)
    return P * ETA_ELEC, n


def eta_ref(W_tot):
    return W_tot / (C_SRC * (T_SRC - T_REF_STACK))


def run_reference():
    """Optional coupled-temperature diagnostic, not the fixed-Th paper driver."""
    p, f = 4.13e6, 41.72
    T_amb, UA_c = COOLING["water (300 K)"]
    print("=" * 80)
    print(f"V2 REFERENCE: source {T_SRC:.0f} K, C = {C_SRC:.0f} W/K, UA_H = {UA_H:.0f} W/K; "
          f"cooling water T_amb = {T_amb:.0f} K, UA_C = {UA_c:.0f} W/K")
    # coupled Th under BASE cooling: iterate (Tk from base, Th from HX)
    Tk = T_amb + DT_IF + 10.0
    for _ in range(4):
        sol = solve_coupled(p, f, Tk, fast=True)
        b = base_point(sol["Th"], p, f, T_amb, UA_c, fast=True)
        if abs(b["Tk"] - Tk) < 0.1:
            Tk = b["Tk"]
            break
        Tk = b["Tk"]
    Th = sol["Th"]; base = b; T_out = sol["T_out"]
    e = base["engine"]
    print(f"\nCoupled operating point: Th = {Th:.0f} K (SOLVED, not imposed), Tk = {Tk:.0f} K, "
          f"stream leaves heater at {T_out:.0f} K")
    print(f"BASE : W = {e['W_net']/1000:.2f} kW, Q_h = {e['Q_h']/1000:.2f} kW, "
          f"eta_eng = {e['eta_eng']*100:.1f} %, eta_ref = {eta_ref(e['W_net'])*100:.1f} %")
    P_A, n_A = bottoming(T_out, 430.0, T_amb)
    print(f"A    : + bottoming to 430 K: P_teg = {P_A/1000:.2f} kW ({n_A:.0f} modules), "
          f"W_tot = {(e['W_net']+P_A)/1000:.2f} kW ({P_A/e['W_net']*100:+.1f} %), "
          f"eta_ref = {eta_ref(e['W_net']+P_A)*100:.1f} %")
    print("B    : cold-end TEG (fair cooling), dT_int = 6 K:")
    for N in (200, 400, 800):
        bb = config_B2(Th, p, f, T_amb, UA_c, N_mod=N, fast=True)
        pas = engine_point(Th, bb["Tk"], p, f, fast=True)
        print(f"   N = {N:4d}: Tk {bb['Tk']:.0f} K, P_teg {bb['P_teg']:5.0f} W, "
              f"W_tot {bb['W_tot']/1000:.2f} kW (net {bb['W_tot']-e['W_net']:+.0f} W) | "
              f"passive control W {pas['W_net']/1000:.2f} kW (penalty {pas['W_net']-e['W_net']:+.0f} W)")
    bb = config_B2(Th, p, f, T_amb, UA_c, N_mod=800, fast=True)
    P_Ab, _ = bottoming(T_SRC - bb["engine"]["Q_h"] / C_SRC, 430.0, T_amb)
    print(f"A+B  : (B at N=800) W_tot = {(bb['W_tot']+P_Ab)/1000:.2f} kW "
          f"({(bb['W_tot']+P_Ab-e['W_net'])/e['W_net']*100:+.1f} % vs base)")
    print("\nREGIME MAP v2 - B net gain (W) vs BASE under the SAME cooling:")
    for name, (Ta, Uc) in COOLING.items():
        Tk_r = Ta + DT_IF + 10.0
        for _ in range(3):
            sol_r = solve_coupled(p, f, Tk_r, fast=True)
            b_r = base_point(sol_r["Th"], p, f, Ta, Uc, fast=True)
            if abs(b_r["Tk"] - Tk_r) < 0.1:
                Tk_r = b_r["Tk"]; break
            Tk_r = b_r["Tk"]
        row = []
        for N in (200, 400, 800):
            bb = config_B2(sol_r["Th"], p, f, Ta, Uc, N_mod=N, fast=True)
            row.append(bb["W_tot"] - b_r["engine"]["W_net"])
        print(f"   {name:28s} Th {sol_r['Th']:.0f} K, base {b_r['engine']['W_net']/1000:.2f} kW: "
              + "  ".join(f"N={n}: {v:+.0f} W" for n, v in zip((200, 400, 800), row)))
    print("\nCold-end sensitivity at benchmark (Th = 977 K, lab conditions):")
    for Tkx in (288.0, 310.0, 330.0):
        ee = engine_point(977.0, Tkx, fast=True)
        print(f"   Tk = {Tkx:.0f} K: W = {ee['W_net']:.0f} W, eta = {ee['eta_eng']*100:.1f} %")
    e1 = engine_point(977.0, 288.0, fast=True); e2 = engine_point(977.0, 330.0, fast=True)
    print(f"   dW/dTk ~ {(e2['W_net']-e1['W_net'])/42.0:.1f} W/K")


if __name__ == "__main__":
    run_reference()
