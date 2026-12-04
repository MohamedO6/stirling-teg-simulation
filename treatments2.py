"""Property-data treatments on the TRACEABLE TEG tables (rebuilt 2026-12-04).

The audited baseline's treatments probed an invented sub-500 K PbTe
extension; the upgraded tables are anchored on measured 300 K data, so
that question is closed. The remaining property-data uncertainties are
probed instead:
  1. Slice-size convergence of the bottoming integral (as before).
  2. PbTe-stage thermal bypass factor k_f = 1.05 / 1.15 / 1.30 -- the
     1.05 figure has no measured support at 500-850 K (radiative bypass);
     the Bi2Te3 slices keep 1.05.
  3. Specimen spread: the PbTe n-leg anchors are swapped from
     PbTe0.9988I0.0012 [Ghosh ref 105] to the independently measured
     PbTe-1%CdTe-0.055%PbI2 specimen [ref 104] (300 K: S -88 uV/K,
     sigma 2901 S/cm, kappa_L 0.89; 720 K: -225, 322, 0.50) -- a real
     measured alternative, not an invented perturbation.
  4. BVP (segmented) module checks at 700/350 K for the stack and the
     specimen case.
All cases are scenarios, not error bounds.
"""
import json
from pathlib import Path
import numpy as np
import teg
import system
from teg import TEGModule
from teg_seg import seg_solve
from system import exhaust_bottoming


def stack_power():
    power, count, _ = exhaust_bottoming(998.0, 150.0, 430.0, Tc_j=310.0)
    return 0.95 * power, count


def main():
    report = {"source_K": 998.0, "stack_K": 430.0, "cold_junction_K": 310.0,
              "segment_size": [], "kf_sensitivity": {}, "specimen_cases": {}}
    for size in (40.0, 20.0, 10.0, 5.0):
        power, count, _ = exhaust_bottoming(998.0, 150.0, 430.0, Tc_j=310.0,
                                            dTs=size)
        report["segment_size"].append(dict(slice_K=size, delivered_W=0.95 * power,
                                           module_equivalents=count))
    base_stack, base_n = stack_power()
    report["kf_sensitivity"]["1.05"] = dict(stack_delivered_W=base_stack,
                                            module_equivalents=base_n)
    for kf in (1.15, 1.30):
        system.PBTE.k_factor = kf
        try:
            p, n = stack_power()
        finally:
            system.PBTE.k_factor = 1.05
        report["kf_sensitivity"][str(kf)] = dict(stack_delivered_W=p,
                                                 module_equivalents=n)
    module = TEGModule(material="pbte", leg_area=4e-6, leg_len=0.002)
    r = seg_solve(module, 700.0, 350.0, M=80)
    report["specimen_cases"]["baseline_105"] = dict(
        stack_delivered_W=base_stack, module_P_W=r["P"], module_eta=r["eta"],
        module_balance_W=r["balance_W"])
    # specimen swap: n-leg anchors from Ghosh ref [104]
    orig = teg.MATERIALS_LEGS["pbte"]
    alt_n = [(300.0, -88.0, 2901.0, 0.89), (720.0, -225.0, 322.0, 0.50)]
    Tp = orig["T"]
    an, rn, kn = teg._pbte_leg(alt_n, Tp)
    teg.MATERIALS_LEGS["pbte"] = dict(orig, an=an, rn=rn, kn=kn)
    try:
        p_alt, n_alt = stack_power()
        r_alt = seg_solve(module, 700.0, 350.0, M=80)
    finally:
        teg.MATERIALS_LEGS["pbte"] = orig
    report["specimen_cases"]["alt_n_104"] = dict(
        stack_delivered_W=p_alt, module_P_W=r_alt["P"],
        module_eta=r_alt["eta"], module_balance_W=r_alt["balance_W"])
    for v in report["specimen_cases"].values():
        assert abs(v["module_balance_W"]) < 0.05
    Path("property_treatments_results.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
