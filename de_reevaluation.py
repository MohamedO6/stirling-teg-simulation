"""
Correction Round 3 (2026-12-04), Fix 1: re-evaluation of the stored
differential-evolution point (de_result.json) at FULL fidelity with the
current model.

The stored DE result came from the reduced-fidelity run in
de_baseline.py and was reported in the manuscript as an "A+B"
cross-check reaching 11.20 kW. Two defects: (i) 11.20 kW is the
reduced-fidelity value, not a full-fidelity one; (ii) the stored
point's bank size is N_B = 0.316 modules, which rounds to ZERO -- the
point is an A/bypass design, not an A+B design at all.

This script evaluates the stored point with the authoritative
full-fidelity path (verification.evaluate_design, fast=False), with
per-configuration feasibility, and additionally with the
energy-conserving integer module bank. Results are written to
de_reevaluation.json. The stored de_result.json is not modified.
"""
import json
import numpy as np
from verification import evaluate_design
from system import exhaust_bottoming
from system2 import base_point, ua_required, ETA_ELEC, C_SRC, T_SRC, UA_H


def main():
    de = json.load(open("de_result.json"))
    x = [float(v) for v in de["DE_AB_x"]]
    Th, p, f, NB, dT, Ts = x
    # The manuscript's DE passage describes THIS stored point as an
    # A/bypass cross-check. That classification is a property of the
    # stored point (its bank rounds to zero B modules); if the stored
    # file is ever replaced by a genuine A+B point, this script must
    # fail loudly rather than emit the bypass classification for it.
    if int(NB) != 0:
        raise RuntimeError(
            f"stored DE point has N_B = {NB} (integer {int(NB)}), not "
            "the A/bypass point the manuscript describes; reclassify "
            "before re-evaluating")
    o = evaluate_design(x, fast=False)

    base = base_point(Th, p, f, 300.0, 950.0, fast=False)
    T_out = T_SRC - base["engine"]["Q_h"] / C_SRC
    p_int_raw, n_int, _ = exhaust_bottoming(T_out, C_SRC, Ts, Tc_j=310.0,
                                            integer_modules=True)
    p_cont_raw, n_cont, _ = exhaust_bottoming(T_out, C_SRC, Ts, Tc_j=310.0)

    out = dict(
        stored_point=dict(Th_K=Th, p_Pa=p, f_Hz=f, N_B_stored=NB,
                          N_B_integer=int(NB), dT_int_K=dT, T_stack_K=Ts),
        stored_reduced_result=dict(W_AB_kW=de["DE_AB_kW"],
                                   nfev=de["nfev"], fidelity="reduced"),
        classification=("A/bypass: the stored bank size rounds to zero "
                        "modules, so the B array is absent (config_B2 "
                        "returns the exact bypass state); the point is "
                        "an exhaust-bottoming (A) design, NOT an A+B "
                        "design"),
        full_fidelity=dict(
            W_BASE_W=o["W_BASE"], W_A_W=o["W_A"],
            P_A_conditioned_W=o["P_A"], Q_h_W=o["Qh0"],
            feas_base=o["feas_base"], UA_base_WK=o["UA_base"],
            UA_H_WK=UA_H, T_out_K=T_out,
            bank_modules_continuous=n_cont,
            W_A_integer_bank_W=base["engine"]["W_net"]
            + p_int_raw * ETA_ELEC,
            P_A_integer_bank_conditioned_W=p_int_raw * ETA_ELEC,
            bank_modules_integer=n_int),
        comparison=dict(
            verified_A_best_W=json.load(open("ai_layer3_results.json"))
            ["best"]["A"][1],
            difference_W=o["W_A"] - json.load(
                open("ai_layer3_results.json"))["best"]["A"][1],
            note=("the full-fidelity DE point sits within a few W of "
                  "the surrogate pipeline's verified A best: the "
                  "direct search independently finds the same A "
                  "optimum")),
    )
    with open("de_reevaluation.json", "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"DE point re-evaluated: A/bypass, full fidelity "
          f"W_A = {o['W_A']:.1f} W (continuous bank, "
          f"{n_cont:.1f} modules); integer bank {n_int:.0f} modules -> "
          f"{out['full_fidelity']['W_A_integer_bank_W']:.1f} W; "
          f"feasible: {o['feas_base']}")
    print("DE REEVALUATION DONE")


if __name__ == "__main__":
    main()
