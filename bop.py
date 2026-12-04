"""
Balance-of-plant layer for the Stirling-TEG system study (upgrade WS4).
Adds physically specified auxiliaries on top of system2's matched
reference points and reports four output bases with explicit boundaries:

  1. indicated          engine indicated output (model basis)
  2. + conditioned TEG  basis 1 + TEG electricity after the stated 0.95
                        conditioning/matching factor
  3. delivered          ETA_CONV * engine indicated + conditioned TEG
                        electricity, where ETA_CONV = 0.9215 is the
                        COMBINED drive x generator conversion factor
                        (0.97 mechanical drive x 0.95 generator, both
                        stated assumptions -- Correction Round 2: the
                        earlier text called the combined factor a
                        generator efficiency alone)
  4. net                basis 3 - auxiliaries (coolant pump/fan on every
                        rejection path, exhaust draft fan for config A)

Stated BOP assumptions (declared design allowances, NOT measurements;
see MODEL_INPUTS.md s.5):
  water loop : coolant dT 8 K, circuit dp 30 kPa, pump eta 0.60,
               rho 997 kg/m3, cp 4178 J/kgK
  air path   : air dT 12 K, coil dp 250 Pa, fan eta 0.50, rho 1.15,
               cp 1007 J/kgK
  exhaust    : source stream mdot = C_SRC/1100 = 0.136 kg/s; bottoming
               HX dp 300 Pa (sensitivity 150/600), draft eta 0.55,
               rho at the stream mean temperature, R = 287 J/kgK
  conversion : combined drive x generator factor 0.97 x 0.95 = 0.9215
               applied to engine indicated output (sensitivity
               0.88/0.95 on the combined factor reported for water BASE)
  interfaces : TIM resistance 1e-4 m2K/W per TEG interface on a
               40x40 mm footprint -- reported as a diagnostic against
               the model's DT_IF / dT_int allowances (not double-counted)
Config A's TEG coolant loop is costed with the SAME law as the engine
rejection path of the scenario. Config B adds no separate loop (it sits
in the engine rejection path); its loop duty changes with Q_k - P_gross.
"""
import json
import numpy as np
from system import exhaust_bottoming, engine_point
from system2 import (base_point, config_B2, ua_required, C_SRC, T_SRC,
                     ETA_ELEC, COOLING)

TH_REF = 975.0
ETA_DRIVE = 0.97     # mechanical drive efficiency (stated assumption)
ETA_GEN = 0.95       # generator efficiency (stated assumption)
ETA_CONV = ETA_DRIVE * ETA_GEN   # 0.9215 combined conversion factor
DP_EXH = 300.0


def pump_water(Q_rej):
    mdot = Q_rej / (4178.0 * 8.0)
    return mdot * 30e3 / (997.0 * 0.60), mdot


def fan_air(Q_rej, dT_air=12.0):
    mdot = Q_rej / (1007.0 * dT_air)
    return mdot / 1.15 * 250.0 / 0.50, mdot


def reject_cost(Q_rej, scenario, a_loop=False):
    if scenario == "water":
        return pump_water(Q_rej)
    # Config A's loop asserts cold junctions at T_amb + 10 K, so its air
    # rise is capped at 8 K (air leaves 2 K below the junction); the
    # engine path asserts no loop temperature and uses a 12 K rise.
    return fan_air(Q_rej, 8.0 if a_loop else 12.0)


def draft_power(T_out, T_stack, dp=DP_EXH):
    mdot = C_SRC / 1100.0
    Tm = 0.5 * (T_out + T_stack)
    rho = 101325.0 / (287.0 * Tm)
    return mdot / rho * dp / 0.55


def bases(W_ind, P_teg_cond, aux):
    delivered = ETA_CONV * W_ind + P_teg_cond
    return dict(indicated_W=W_ind, plus_conditioned_teg_W=W_ind + P_teg_cond,
                delivered_W=delivered, net_W=delivered - aux, aux_W=aux)


def compute():
    out = dict(Th_K=TH_REF, eta_gen=ETA_GEN, eta_drive=ETA_DRIVE,
               eta_conv=ETA_CONV, dp_exh_Pa=DP_EXH, scenarios={})
    scen = {"water": COOLING["water (300 K)"], "airmild": COOLING["air, mild (305 K)"],
            "airhot": COOLING["air, hot climate (315 K)"]}
    for name, (amb, ua_c) in scen.items():
        base = base_point(TH_REF, 4.13e6, 41.72, amb, ua_c, fast=True)
        e = base["engine"]
        T_out = T_SRC - e["Q_h"] / C_SRC
        ua_req, _ = ua_required(e["Q_h"], TH_REF)
        aux_base, _ = reject_cost(e["Q_k"], name)
        row = dict(T_amb_K=amb, UA_c=ua_c, Tk_K=base["Tk"], Q_h_W=e["Q_h"],
                   Q_k_W=e["Q_k"], UA_required_WK=ua_req, T_out_K=T_out,
                   BASE=bases(e["W_net"], 0.0, aux_base))
        # --- config A on the BASE exhaust
        P_A_raw, n_A, det = exhaust_bottoming(T_out, C_SRC, 430.0, Tc_j=amb + 10.0)
        P_A = P_A_raw * ETA_ELEC
        Q_A_in = C_SRC * (T_out - 430.0)
        aux_A = aux_base + reject_cost(Q_A_in - P_A_raw, name, a_loop=True)[0] \
            + draft_power(T_out, 430.0)
        row["A"] = dict(bases(e["W_net"], P_A, aux_A),
                        P_teg_cond_W=P_A, N_modules=n_A, Q_in_W=Q_A_in,
                        mean_eta=P_A_raw / Q_A_in)
        # --- config B (N = 800) and A+B
        b = config_B2(TH_REF, 4.13e6, 41.72, amb, ua_c, N_mod=800, fast=True)
        be = b["engine"]
        aux_B, _ = reject_cost(be["Q_k"] - b["P_teg_gross"], name)
        passive = engine_point(TH_REF, b["Tk"], fast=True)
        row["B800"] = dict(bases(be["W_net"], b["P_teg"], aux_B),
                           P_teg_cond_W=b["P_teg"], Tk_K=b["Tk"],
                           penalty_W=passive["W_net"] - e["W_net"],
                           harvest_gross_W=b["P_teg_gross"])
        T_out_b = T_SRC - be["Q_h"] / C_SRC
        P_Ab_raw, _, _ = exhaust_bottoming(T_out_b, C_SRC, 430.0, Tc_j=amb + 10.0)
        P_Ab = P_Ab_raw * ETA_ELEC
        aux_AB = aux_B + reject_cost(C_SRC * (T_out_b - 430.0) - P_Ab_raw,
                                      name, a_loop=True)[0] \
            + draft_power(T_out_b, 430.0)
        row["AB800"] = dict(bases(be["W_net"], b["P_teg"] + P_Ab, aux_AB),
                            P_teg_cond_W=b["P_teg"] + P_Ab)
        out["scenarios"][name] = row
    # --- A-benefit decomposition (water): separate cooling vs accessed heat
    w = out["scenarios"]["water"]
    T_out = w["T_out_K"]
    P_hot, _, _ = exhaust_bottoming(T_out, C_SRC, 430.0, Tc_j=w["Tk_K"])
    out["A_decomposition_water"] = dict(
        P_A_delivered_W=w["A"]["P_teg_cond_W"],
        P_A_if_rejected_at_engine_Tk_W=P_hot * ETA_ELEC,
        separate_cooling_component_W=w["A"]["P_teg_cond_W"] - P_hot * ETA_ELEC,
        accessed_heat_component_W=P_hot * ETA_ELEC,
        note="By construction ALL of A's heat input is source heat the BASE "
             "engine discards below its heater outlet; the counterfactual "
             "raises A's cold junctions from T_amb+10 K to the BASE engine "
             "cold-end temperature to price the separate-cooling part.")
    out["draft_sensitivity_W"] = {str(dp): draft_power(T_out, 430.0, dp)
                                  for dp in (150.0, 300.0, 600.0)}
    return out


if __name__ == "__main__":
    res = compute()
    with open("bop_results.json", "w") as fh:
        json.dump(res, fh, indent=1)
    for name, row in res["scenarios"].items():
        print(f"--- {name} (Th {TH_REF:.0f} K, Tk_base {row['Tk_K']:.1f} K, "
              f"UA_req {row['UA_required_WK']:.0f} W/K)")
        for cfg in ("BASE", "A", "B800", "AB800"):
            b = row[cfg]
            print(f"  {cfg:5s}: ind {b['indicated_W']:7.0f} | +TEG "
                  f"{b['plus_conditioned_teg_W']:7.0f} | delivered "
                  f"{b['delivered_W']:7.0f} | net {b['net_W']:7.0f} W "
                  f"(aux {b['aux_W']:.0f})")
    d = res["A_decomposition_water"]
    print(f"A decomposition (water): delivered {d['P_A_delivered_W']:.0f} W = "
          f"accessed-heat {d['accessed_heat_component_W']:.0f} + separate-cooling "
          f"{d['separate_cooling_component_W']:.0f} W")
    print(f"draft sensitivity: {res['draft_sensitivity_W']}")
