"""
Hypothesis tests for cold-end insertion (config B) -- REWRITTEN in
Correction Round 2 (2026-12-04) after independent review.

Two distinct protocols are run and reported separately:

PART 1 -- Near-ambient path study (exploratory parameter study).
  The pre-upgrade experiment scaled alpha x sqrt(s), k / sqrt(s) at fixed
  rho and called s the "ZT multiplier"; the ACTUAL ZT multiplier of that
  path is s^1.5 (nominal 4 -> x8, nominal 10 -> x31.62), and the
  mechanism narrative attached to it was contradicted by its own states.
  Here materials are parameterised by the ACTUAL ZT multiplier
  m in {1, 2, 4, 10}, realised by four separate pathways at the same m:
    alpha-only : alpha x sqrt(m)
    rho-only   : rho / m
    k-only     : k / m
    joint      : alpha x m^(1/4), rho / m^(1/4), k / m^(1/4)
  Each pathway's ZT ratio is verified numerically from the property
  functions at 300/350/400 K before use. ZT does not uniquely specify a
  device's thermal impedance, so conclusions are scoped to the tested
  pathways. Every state records junction temperatures, cold-end
  temperature, current, hot-side heat, loaded effective conductance,
  delivered TEG power, and the gain on BOTH the accounting basis
  (indicated engine + conditioned TEG) and the BOP-net basis
  (delivered electrical minus auxiliaries, bop.py).

PART 2 -- The pre-registered protocol of research_literature.md s.4
  (written in commit 03aacb0, BEFORE any hypothesis results): sweep
  actual ZT multiplier in {0.5, 1, 2, 3, 4, 5} x base cold-end
  temperature Tk in {320, 380, 450, 520} K x cold-side UA in
  {fair (water UA_C = 950 W/K), 4x fair}, source, heater UA and engine
  geometry held fixed, joint pathway, recording the protocol's net
  dW_B = W_TEG,delivered - |dW_eng| - dW_aux (water-loop costing) as
  well as the accounting and BOP-net gains. Prediction to falsify:
  the zero-crossing ZT*(Tk) is > 4 everywhere, decreases towards ~4 as
  Tk rises and UA increases, and no crossing exists at ZT <= 2.
  Base material for the virtual legs: Bi2Te3 tables for the 320/380 K
  regimes, PbTe tables for 450/520 K (junction temperatures there
  exceed the Bi2Te3 range; PbTe anchors span 300-850 K).

The scaled materials are hypothetical; no experimental claim is made.
"""
import json
import numpy as np
import teg
from teg import TEGModule
from system2 import base_point, config_B2, COOLING
import bop as bop_mod

TH, P, F = 975.0, 4.13e6, 41.72
N_MOD, DT_INT = 800, 6.0
BOP_SCEN = {"water (300 K)": "water", "air, mild (305 K)": "airmild",
            "air, hot climate (315 K)": "airhot"}
PATHS = ("alpha", "rho", "k", "joint")


def zt_at(material, T):
    """Material ZT at T from the leg-averaged couple properties
    (device factors excluded): ZT = alpha_c^2 T / (4 rho k)."""
    a, rho, k = teg.props(T, material)
    return a ** 2 * T / (4.0 * rho * k)


def scaled_module(base_material, path, m, tag):
    d = teg.MATERIALS_LEGS[base_material]
    out = dict(T=d["T"])
    fa = {"alpha": np.sqrt(m), "rho": 1.0, "k": 1.0,
          "joint": m ** 0.25}[path]
    fr = {"alpha": 1.0, "rho": 1.0 / m, "k": 1.0,
          "joint": m ** -0.25}[path]
    fk = {"alpha": 1.0, "rho": 1.0, "k": 1.0 / m,
          "joint": m ** -0.25}[path]
    for key in ("ap", "an"):
        out[key] = d[key] * fa
    for key in ("rp", "rn"):
        out[key] = d[key] * fr
    for key in ("kp", "kn"):
        out[key] = d[key] * fk
    teg.MATERIALS_LEGS[tag] = out
    teg.HOT_JUNCTION_CAP[tag] = teg.HOT_JUNCTION_CAP[base_material]
    return TEGModule(material=tag)


def verify_multipliers():
    """Numerically confirm each pathway realises ZT ratio == m."""
    checks = {}
    for path in PATHS:
        for m in (2.0, 4.0, 10.0):
            tag = f"verify_{path}_{m}"
            scaled_module("bi2te3", path, m, tag)
            ratios = [zt_at(tag, T) / zt_at("bi2te3", T)
                      for T in (300.0, 350.0, 400.0)]
            checks[f"{path} x{m}"] = ratios
            assert all(abs(r / m - 1) < 1e-9 for r in ratios), \
                f"path {path} m={m}: ZT ratios {ratios}"
    return checks


def state_record(base, b, module, scen_bop):
    """Full state record for one B evaluation against its matched BASE."""
    if not b.get("feasible"):
        return dict(feasible=False)
    mod_op = module.operate(b["Th_j"], b["Tc_j"])
    dT_j = b["Th_j"] - b["Tc_j"]
    Q_k = b["engine"]["Q_k"]
    aux_base = bop_mod.reject_cost(base["engine"]["Q_k"], scen_bop)[0]
    aux_b = bop_mod.reject_cost(Q_k - b["P_teg_gross"], scen_bop)[0]
    net_base = bop_mod.bases(base["engine"]["W_net"], 0.0, aux_base)["net_W"]
    net_b = bop_mod.bases(b["engine"]["W_net"], b["P_teg"], aux_b)["net_W"]
    return dict(
        feasible=True,
        Th_j_K=b["Th_j"], Tc_j_K=b["Tc_j"], dT_j_K=dT_j,
        Tk_engine_K=b["Tk"], Tk_base_K=base["Tk"],
        current_A=mod_op["I"], Qh_per_module_W=mod_op["Qh"],
        Q_k_W=Q_k,
        K_eff_loaded_WK=Q_k / dT_j if dT_j > 0 else None,
        P_teg_gross_W=b["P_teg_gross"], P_teg_delivered_W=b["P_teg"],
        engine_W=b["engine"]["W_net"], base_engine_W=base["engine"]["W_net"],
        gain_accounting_W=b["W_tot"] - base["W_tot"],
        gain_protocol_net_W=b["P_teg"]
        - abs(b["engine"]["W_net"] - base["engine"]["W_net"])
        - (aux_b - aux_base),
        gain_bop_net_W=net_b - net_base,
        aux_base_W=aux_base, aux_B_W=aux_b)


def part1():
    out = {}
    for scen, (amb, ua_c) in COOLING.items():
        scen_bop = BOP_SCEN[scen]
        base = base_point(TH, P, F, amb, ua_c, fast=True)
        out[scen] = {}
        for path in PATHS:
            out[scen][path] = {}
            for m in (1.0, 2.0, 4.0, 10.0):
                mod = scaled_module("bi2te3", path, m, f"p1_{path}_{m}")
                b = config_B2(TH, P, F, amb, ua_c, dT_int=DT_INT,
                              N_mod=N_MOD, fast=True, module=mod)
                rec = state_record(base, b, mod, scen_bop)
                rec["actual_ZT_multiplier"] = m
                out[scen][path][str(m)] = rec
                print(f"P1 {scen} {path} m={m}: "
                      + (f"gain_acc {rec['gain_accounting_W']:+.1f} W, "
                         f"gain_net {rec['gain_bop_net_W']:+.1f} W, dT_j "
                         f"{rec['dT_j_K']:.2f} K, Tk {rec['Tk_engine_K']:.1f} K"
                         if rec.get("feasible") else "INFEASIBLE"),
                      flush=True)
    return out


def solve_amb_for_Tk(Tk_target, ua_c):
    """Ambient that makes the BASE cold end equal Tk_target (water loop)."""
    amb = Tk_target - 20.0
    base = None
    for _ in range(5):
        base = base_point(TH, P, F, amb, ua_c, fast=True)
        amb += Tk_target - base["Tk"]
    return amb, base


def part2():
    out = {}
    for Tk_t in (320.0, 380.0, 450.0, 520.0):
        base_material = "bi2te3" if Tk_t <= 380.0 else "pbte"
        for ua_mult in (1, 4):
            ua_c = 950.0 * ua_mult
            amb, base = solve_amb_for_Tk(Tk_t, ua_c)
            key = f"Tk{int(Tk_t)}_UAx{ua_mult}"
            out[key] = dict(Tk_target_K=Tk_t, Tk_base_actual_K=base["Tk"],
                            T_amb_K=amb, UA_c=ua_c,
                            base_material=base_material,
                            BASE_W=base["W_tot"], multipliers={})
            for m in (0.5, 1.0, 2.0, 3.0, 4.0, 5.0):
                mod = scaled_module(base_material, "joint", m, f"p2_{key}_{m}")
                b = config_B2(TH, P, F, amb, ua_c, dT_int=DT_INT,
                              N_mod=N_MOD, fast=True, module=mod)
                rec = state_record(base, b, mod, "water")
                rec["actual_ZT_multiplier"] = m
                out[key]["multipliers"][str(m)] = rec
                print(f"P2 {key} m={m}: "
                      + (f"protocol net {rec['gain_protocol_net_W']:+.1f} W, "
                         f"acc {rec['gain_accounting_W']:+.1f} W"
                         if rec.get("feasible") else "INFEASIBLE"),
                      flush=True)
            ms = [(float(k), v.get("gain_protocol_net_W"))
                  for k, v in out[key]["multipliers"].items()]
            cross = None
            for (m0, g0), (m1, g1) in zip(ms, ms[1:]):
                if g0 is not None and g1 is not None and g0 < 0 <= g1:
                    cross = m0 + (m1 - m0) * (-g0) / (g1 - g0)
            out[key]["ZT_star_protocol_net"] = cross
    return out


def main():
    out = dict(
        parameterisation=("actual ZT multiplier m; pathways alpha-only, "
                          "rho-only, k-only, joint (normalised)"),
        zt_verification=verify_multipliers(),
        bases=dict(
            accounting="indicated engine + conditioned TEG (x0.95)",
            protocol_net=("TEG delivered - |engine penalty| - d(aux), "
                          "water-loop costing (research_literature.md s.4)"),
            bop_net=("delivered electrical (engine x 0.9215 combined "
                     "drive x generator) + conditioned TEG - auxiliaries")),
        part1_near_ambient_paths=part1(),
        part2_preregistered_protocol=part2())
    with open("hypothesis_results.json", "w") as fh:
        json.dump(out, fh, indent=1)
    print("HYPOTHESIS DONE")


if __name__ == "__main__":
    main()
