"""
Multi-condition GPU-3 validation of the upgraded engine model.
Sources: Martini NASA CR-168088, GPU-3 section 3.1 --
  Table 3-3 (NASA-Lewis tests: measured BRAKE power with measured gas
  temperatures), Table 3-4 (H2 INDICATED power from a cold-end energy
  balance at header gas 704 C, coolant inlet 15 C), Table 3-5 (H2 BRAKE
  power at the same nominal conditions), and the Urieli & Berchowitz
  case-study point (3,958 W indicated, 35 %, Th 977 K, Tk 288 K,
  4.13 MPa, 41.72 Hz, He).
Indicated and brake quantities are NEVER converted into each other; where
both exist at matched conditions the ratio brake/model-indicated is
reported as a consistency diagnostic only (the Table 3-4 'indicated'
series derives from a cold-end balance and is not a p-V indicated power;
at 2000 rpm it falls BELOW the Table 3-5 brake value).
Model boundary temperatures: Th = measured gas temperature midway
through the heater; Tk = measured gas temperature between cooler and
compression space (Table 3-3). For Tables 3-4/3-5 no gas temperatures are
tabulated; Tk = 330 K is an ESTIMATE from the Table 3-3 H2 cooler-gas
range (320.6-336.7 K) and is varied +-15 K.
Output: validation_results.json
"""
import json
import numpy as np
from losses import ladder_point
from adiabatic import HE, H2

OUT = {}

# ---- (0) Urieli headline point -------------------------------------------
# Primary correlation: standard Ergun on superficial (gross-area) velocity
# (Correction Round 2). The pre-correction free-flow variant is a DIFFERENT
# resistance model and is reported only as a labelled sensitivity.
b = ladder_point(977.0, 288.0)
b_alt = ladder_point(977.0, 288.0, regen_area="freeflow")
OUT["urieli_point"] = dict(
    model_indicated_W=b["W_net"], model_eta=b["eta_eng"], Q_h_model_W=b["Q_h"],
    measured_indicated_W=3958.0, measured_eta=0.35,
    Q_h_implied_W=3958.0 / 0.35,
    power_error_pct=100 * (b["W_net"] / 3958.0 - 1),
    alternative_resistance_model_W=b_alt["W_net"],
    alternative_resistance_model_eta=b_alt["eta_eng"],
    alternative_model_note=("'freeflow' variant: interstitial velocity in the "
                            "unchanged standard Ergun coefficients -- a "
                            "different empirical resistance model, NOT a "
                            "re-expression of the primary law."),
    components_J_per_cycle=dict(
        # expansion work = heater-cell heat of the ideal core by construction
        We=b["Qh_cyc"] - b["Q_reg_cyc"] - b["Q_cond_cyc"] - b["Q_sh_cyc"],
        Q_reg=b["Q_reg_cyc"], Q_cond=b["Q_cond_cyc"],
        Q_shuttle=b["Q_sh_cyc"], E_diss=b["E_diss_cyc"]))
c = OUT["urieli_point"]["components_J_per_cycle"]
OUT["urieli_point"]["heater_duty_note"] = (
    f"Expansion work alone is {c['We']*41.72/1000:.2f} kW, above the "
    f"{3958/0.35/1000:.2f} kW implied by the measured efficiency; even a "
    "perfect regenerator (Q_reg = 0) leaves Q_h above the implied value, "
    "so no regenerator effectiveness reconciles the heater duty. The gap "
    "originates in the ideal core's isothermal-cell heat throughput.")

# ---- (a) Table 3-3 helium points (brake) --------------------------------
# Brake powers/pressures/speeds are cross-verified by two independent OCR
# extractions. The per-point GAS-temperature rows of the poor-quality scan
# could NOT be reliably extracted (research_gpu3.md s.5 item 4), so no
# like-for-like model run is published for these points: model runs built
# on unverified boundary temperatures would be fabricated precision.
OUT["table3_3_helium"] = dict(
    note="Measured brake points (Martini Table 3-3, source TM-79103); "
         "gas-temperature rows not reliably extractable -- no model run.",
    points=[dict(f_Hz=f, p_MPa=p, brake_W=w, heater_tube_K=t, brake_eta=eta)
            for f, p, w, t, eta in
            [(50.00, 4.274, 2514.0, 1058.3, 0.138),
             (25.50, 4.260, 1853.0, 1023.9, 0.259),
             (49.97, 2.820, 1408.0, 1026.7, 0.183),
             (24.95, 2.568, 1208.0, 1007.8, 0.257)]])

# ---- (b) Tables 3-4 (indicated) & 3-5 (brake), H2, 2.76 MPa ---------------
RPM = [1000, 1500, 2000, 2500, 3000, 3500]
T34_IND = [1570, 2050, 2570, 3130, 3470, 3650]        # W, indicated, 704 C
T35 = {977.0: [1520, 2000, 2620, 3150, 3500, 3620],   # W, brake, 704 C
       922.0: [1200, 1800, 2480, 3000, 3250, 3270],   # 649 C
       866.0: [1150, 1820, 2300, 2770, 2850, 2800]}   # 593 C
rows = []
for rpm, ind, brk in zip(RPM, T34_IND, T35[977.0]):
    f = rpm / 60.0
    m = ladder_point(977.0, 330.0, p_mean=2.76e6, f=f, gas=H2)
    m_lo = ladder_point(977.0, 345.0, p_mean=2.76e6, f=f, gas=H2)
    m_hi = ladder_point(977.0, 315.0, p_mean=2.76e6, f=f, gas=H2)
    rows.append(dict(rpm=rpm, f_Hz=f, indicated_meas_W=float(ind),
                     brake_meas_W=float(brk), model_indicated_W=m["W_net"],
                     model_eta=m["eta_eng"],
                     model_Tk315_W=m_hi["W_net"], model_Tk345_W=m_lo["W_net"],
                     error_vs_indicated_pct=100 * (m["W_net"] / ind - 1)))
OUT["table3_4_3_5_hydrogen"] = rows
# Heater-temperature series (Table 3-5, brake): model indicated alongside.
series = {}
for Th, brks in T35.items():
    srows = []
    for rpm, brk in zip(RPM, brks):
        m = ladder_point(Th, 330.0, p_mean=2.76e6, f=rpm / 60.0, gas=H2)
        srows.append(dict(rpm=rpm, brake_meas_W=float(brk),
                          model_indicated_W=m["W_net"],
                          brake_over_model=brk / m["W_net"]))
    series[f"{Th:.0f}"] = srows
OUT["table3_5_heater_series"] = series

with open("validation_results.json", "w") as fh:
    json.dump(OUT, fh, indent=1)

u = OUT["urieli_point"]
print(f"Urieli point : model {u['model_indicated_W']:.0f} W / {u['model_eta']*100:.1f} % "
      f"vs 3958 W / 35 %  ({u['power_error_pct']:+.1f} %); alternative resistance model "
      f"{u['alternative_resistance_model_W']:.0f} W / {u['alternative_resistance_model_eta']*100:.1f} %")
print(f"               Q_h model {u['Q_h_model_W']/1000:.2f} kW vs implied "
      f"{u['Q_h_implied_W']/1000:.2f} kW; components {c}")
print("Table 3-3 He: measured brake points listed in JSON (no model run; "
      "gas-temperature rows not reliably extractable).")
print("Tables 3-4/3-5 H2 (2.76 MPa, Th 977 K, Tk 330 K est.):")
for r in OUT["table3_4_3_5_hydrogen"]:
    print(f"  {r['rpm']} rpm: ind {r['indicated_meas_W']:.0f}, brake {r['brake_meas_W']:.0f}, "
          f"model {r['model_indicated_W']:.0f} W ({r['error_vs_indicated_pct']:+.0f} %), "
          f"Tk+-15 K: [{r['model_Tk345_W']:.0f}, {r['model_Tk315_W']:.0f}]")
print("Table 3-5 heater series (brake measured; model indicated):")
for Th, srows in OUT["table3_5_heater_series"].items():
    print("  Th " + Th + " K: " + "; ".join(
        f"{r['rpm']} rpm brake/model {r['brake_over_model']:.2f}" for r in srows))
