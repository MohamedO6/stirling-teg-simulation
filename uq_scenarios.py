"""UQ scenario classes beyond the parameter draws of uq2.py (upgrade WS5).

Same seed and the same 60 paired draws as uq2.py, water scenario only:
  (a) MODEL-FORM: the regenerator resistance model switched to the
      alternative 'freeflow' variant (interstitial velocity in the
      unchanged standard Ergun coefficients -- a different empirical
      resistance model; the primary is standard Ergun on the superficial
      gross-area velocity, Correction Round 2), propagated to BASE and B.
  (b) PROPERTY-DATA: the PbTe n-leg anchors swapped to the independently
      measured specimen [Freer ref 104] (affects config A's device data;
      B uses Bi2Te3, so B gains are expected to be unchanged -- the run
      verifies that expectation rather than assuming it).
Outputs uq_scenarios.json with the same summarisation as uq2.py.
"""
import json
import numpy as np
import teg
from teg import TEGModule
from system2 import base_point, config_B2, ua_required, UA_H
from uq2 import summarise

rng = np.random.default_rng(2026)
N = 60
draws = dict(eps=rng.uniform(.90, .98, N), dpf=rng.uniform(.80, 1.25, N),
             rf=rng.uniform(1.05, 1.30, N), kf=rng.uniform(1., 1.15, N),
             uaf=rng.uniform(.90, 1.10, N))
AMB, UA = 300.0, 950.0


def run(extra_engine_kw=None, tag=""):
    gains = np.full(N, np.nan)
    njoint = 0
    for i in range(N):
        params = dict(eps_regen=draws['eps'][i], dp_factor=draws['dpf'][i],
                      **(extra_engine_kw or {}))
        ua = UA * draws['uaf'][i]
        base = base_point(975., 4.13e6, 41.72, AMB, ua, fast=True, **params)
        b = config_B2(975., 4.13e6, 41.72, AMB, ua, N_mod=800, fast=True,
                      module=TEGModule(r_factor=draws['rf'][i],
                                       k_factor=draws['kf'][i]), **params)
        ua0 = float(ua_required(base['engine']['Q_h'], 975.)[0])
        conv = bool(b.get('feasible') and b.get('converged'))
        uab = float(ua_required(b['engine']['Q_h'], 975.)[0]) if conv else np.nan
        if np.isfinite(ua0) and ua0 <= UA_H and conv and np.isfinite(uab) and uab <= UA_H:
            gains[i] = b['W_tot'] - base['W_tot']
            njoint += 1
    s = summarise(gains)
    print(f"{tag}: jointly feasible {njoint}/{N}, median {s['median_W']}, "
          f"positives {s['positive']}, upper95 {s['upper_95_probability_positive']}",
          flush=True)
    return dict(summary=s, jointly_feasible=njoint)


out = {}
out["alt_resistance_model"] = run(dict(regen_area="freeflow"),
                                  "alternative resistance model (freeflow)")
orig = teg.MATERIALS_LEGS["pbte"]
alt_n = [(300.0, -88.0, 2901.0, 0.89), (720.0, -225.0, 322.0, 0.50)]
an, rn, kn = teg._pbte_leg(alt_n, orig["T"])
teg.MATERIALS_LEGS["pbte"] = dict(orig, an=an, rn=rn, kn=kn)
try:
    out["alt_specimen_n_leg"] = run(None, "alt PbTe n-leg specimen")
finally:
    teg.MATERIALS_LEGS["pbte"] = orig
with open("uq_scenarios.json", "w") as fh:
    json.dump(out, fh, indent=1)
print("UQ SCENARIOS DONE")
