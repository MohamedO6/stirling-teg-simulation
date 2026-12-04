"""
WS6 hypothesis test (pre-registered protocol, written before execution).

HYPOTHESIS: cold-end insertion (config B) becomes net-positive only when
the thermoelectric figure of merit is several times that of commercial
Bi2Te3. First-order accounting: per kelvin of cold-end rise, the harvest
per unit rejected heat scales ~ ZT/4 of the engine's fractional penalty,
giving a threshold ZT* ~ 4 (i.e. a multiplier s* ~ 4 on the present
material, whose couple ZT is ~1.0-1.3 over the B junction range).
PREDICTIONS: (i) no crossing at s <= 2 in any cooling scenario;
(ii) s* decreases as cooling strengthens (higher UA_C keeps the cold
junction colder, raising device ZT and lowering the penalty rate);
(iii) s* is of order 4, not of order 1 or 10.

METHOD: virtual materials built from the traceable Bi2Te3 leg tables by
alpha x sqrt(s), k / sqrt(s) at fixed rho (ZT x s exactly, per leg).
Config B is evaluated with the full coupled model (system2.config_B2,
N = 800 modules, dT_int = 6 K, Th = 975 K, 4.13 MPa, 41.72 Hz) against
the matched BASE under the same cooling. s* is located by bisection on
the net gain where a crossing exists for s <= 10; otherwise reported as
> 10 (not found). This tests a MODEL prediction; the scaled materials
are hypothetical and no experimental claim is made.
"""
import json
import numpy as np
import teg
from teg import TEGModule
from system2 import base_point, config_B2, COOLING

TH, P, F = 975.0, 4.13e6, 41.72


def scaled_module(s):
    d = teg.MATERIALS_LEGS["bi2te3"]
    teg.MATERIALS_LEGS["zt_scaled"] = dict(
        T=d["T"], ap=d["ap"] * np.sqrt(s), rp=d["rp"], kp=d["kp"] / np.sqrt(s),
        an=d["an"] * np.sqrt(s), rn=d["rn"], kn=d["kn"] / np.sqrt(s))
    teg.HOT_JUNCTION_CAP["zt_scaled"] = 550.0
    return TEGModule(material="zt_scaled")


def gain(s, amb, ua_c):
    base = base_point(TH, P, F, amb, ua_c, fast=True)
    b = config_B2(TH, P, F, amb, ua_c, dT_int=6.0, N_mod=800, fast=True,
                  module=scaled_module(s))
    if not b.get("feasible"):
        return None, base["W_tot"], b
    return b["W_tot"] - base["W_tot"], base["W_tot"], b


def main():
    out = dict(hypothesis="B net-positive only above ZT multiplier s* ~ 4",
               scenarios={})
    for name, (amb, ua_c) in COOLING.items():
        g1, wbase, _ = gain(1.0, amb, ua_c)
        row = dict(BASE_W=wbase, gain_at_s={})
        for s in (0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0):
            g, _, _ = gain(s, amb, ua_c)
            row["gain_at_s"][str(s)] = g
        # bisection for s* if a sign change exists in [1, 10]
        s_star = None
        gs = [(float(k), v) for k, v in row["gain_at_s"].items() if v is not None]
        for (s0, g0), (s1, g1v) in zip(gs, gs[1:]):
            if g0 is not None and g1v is not None and g0 < 0 <= g1v:
                lo, hi = s0, s1
                for _ in range(14):
                    mid = 0.5 * (lo + hi)
                    gm, _, _ = gain(mid, amb, ua_c)
                    if gm is not None and gm >= 0:
                        hi = mid
                    else:
                        lo = mid
                s_star = 0.5 * (lo + hi)
                break
        row["s_star"] = s_star
        out["scenarios"][name] = row
        print(f"{name}: BASE {wbase:.0f} W; gains "
              + ", ".join(f"s={k}: {v:+.0f}" for k, v in row["gain_at_s"].items())
              + f"  -> s* = {s_star}")
    with open("hypothesis_results.json", "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
