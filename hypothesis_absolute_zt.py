"""
Correction Round 3 (2026-12-04), Fix 2: absolute-ZT accounting for the
pre-registered protocol (hypothesis_test.py Part 2).

The protocol sweeps the material MULTIPLIER m. What a multiplier means
in absolute terms depends on the base material's ZT at the device's
actual operating temperature. The PbTe tables used at the hot
conditions (base Tk 450/520 K) have low ZT at those temperatures, so
m = 5 realises an achieved absolute ZT of only ~1.6 (450 K) / ~2.3
(520 K) -- the multiplier sweep does NOT test an absolute ZT of 4-5
at the hot conditions, whatever the multiplier label suggests.

This script:
  (a) tabulates the achieved absolute ZT for every stored Part-2
      state -- device-mean definition: the scaled material's ZT from
      the property functions at the state's mean junction temperature
      Tm = (Th_j + Tc_j)/2;
  (b) runs an absolute-ZT sweep at every protocol condition: for
      targets {1, 2, 3, 4, 5} it solves for the multiplier m that
      makes the ACHIEVED ZT (at the resulting state's own junction
      temperatures) equal the target, by fixed-point iteration on m,
      and records the full state and the gains on all three bases.
      At Tk 450/520 K the required multipliers exceed the protocol's
      swept range (m <= 5); this is the extension the round-3 review
      asked for.

Results are appended to hypothesis_results.json under
"part2_absolute_zt"; the stored multiplier sweep is not modified.
"""
import json
import numpy as np
import teg
from hypothesis_test import (scaled_module, zt_at, state_record,
                             solve_amb_for_Tk, TH, P, F, DT_INT, N_MOD)
from system2 import config_B2

TARGETS = (1.0, 2.0, 3.0, 4.0, 5.0)


def achieved_zt(base_material, m, Th_j, Tc_j, tag):
    scaled_module(base_material, "joint", m, tag)
    return zt_at(tag, 0.5 * (Th_j + Tc_j))


def solve_absolute(Tk_t, ua_mult, target):
    """One absolute-ZT target at one protocol condition."""
    base_material = "bi2te3" if Tk_t <= 380.0 else "pbte"
    ua_c = 950.0 * ua_mult
    amb, base = solve_amb_for_Tk(Tk_t, ua_c)
    tag = f"abs_Tk{int(Tk_t)}_UAx{ua_mult}_z{target}"
    m = target / zt_at(base_material, base["Tk"] + 15.0)
    rec, zt = None, None
    for _ in range(6):
        mod = scaled_module(base_material, "joint", m, tag)
        b = config_B2(TH, P, F, amb, ua_c, dT_int=DT_INT,
                      N_mod=N_MOD, fast=True, module=mod)
        if not b.get("feasible"):
            return dict(feasible=False, target_ZT=target,
                        m_required=m)
        Tm = 0.5 * (b["Th_j"] + b["Tc_j"])
        zt = zt_at(tag, Tm)
        if abs(zt / target - 1.0) < 0.01:
            break
        m *= target / zt
    rec = state_record(base, b, mod, "water")
    rec.update(target_ZT=target, achieved_ZT=zt, m_required=m,
               base_material=base_material)
    print(f"ABS Tk{Tk_t:.0f} UAx{ua_mult} target {target}: m {m:.2f}, "
          f"achieved ZT {zt:.3f}, protocol net "
          f"{rec['gain_protocol_net_W']:+.1f} W, accounting "
          f"{rec['gain_accounting_W']:+.1f} W", flush=True)
    return rec


def main():
    H = json.load(open("hypothesis_results.json"))
    p2 = H["part2_preregistered_protocol"]

    tabulation = {}
    for key, cond in p2.items():
        mat = cond["base_material"]
        tabulation[key] = {}
        for m_str, rec in cond["multipliers"].items():
            if not rec.get("feasible"):
                tabulation[key][m_str] = None
                continue
            tabulation[key][m_str] = achieved_zt(
                mat, float(m_str), rec["Th_j_K"], rec["Tc_j_K"],
                f"tab_{key}_{m_str}")
        print(f"TAB {key}: " + ", ".join(
            f"m={m}: ZT {z:.2f}" if z is not None else f"m={m}: infeasible"
            for m, z in tabulation[key].items()), flush=True)

    sweep = {}
    for Tk_t in (320.0, 380.0, 450.0, 520.0):
        for ua_mult in (1, 4):
            key = f"Tk{int(Tk_t)}_UAx{ua_mult}"
            sweep[key] = {}
            for target in TARGETS:
                sweep[key][str(target)] = solve_absolute(
                    Tk_t, ua_mult, target)

    H["part2_absolute_zt"] = dict(
        definition=("achieved absolute ZT of the scaled device material "
                    "at the computed state's mean junction temperature, "
                    "from the property functions (device factors "
                    "excluded); the multiplier m multiplies the base "
                    "material's ZT at fixed temperature, so achieved ZT "
                    "= m x ZT_base(Tm) with Tm set by the state itself"),
        tabulation_multiplier_sweep=tabulation,
        absolute_sweep=sweep)
    with open("hypothesis_results.json", "w") as fh:
        json.dump(H, fh, indent=1)
    print("ABSOLUTE-ZT DONE")


if __name__ == "__main__":
    main()
