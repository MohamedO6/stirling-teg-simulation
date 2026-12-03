# SUPERSEDED IN PART: system-level (Step 4-5) numbers below are v1 and are
# replaced by the v2 revision - see NOTES.md revision map and manuscript.md.
# Engine validation (Steps 1-2) and TEG device results (Step 3) stand.

# Stirling + TEG cascade — verified results summary (working document)
All numbers from our own models (~/workspace/stirling-teg-sim). Benchmark
engine: GPU-3 (He, 4.13 MPa, 41.72 Hz, 977/288 K) unless stated.

## Model ladder (validation, Step 1–2)
| Model | Power | Efficiency | Reference |
|---|---|---|---|
| Schmidt ideal (real GPU-3 geometry) | 6.76 kW | 70.52 % | = Carnot exactly (theory check) |
| Adiabatic ideal (ours) | 7.68 kW | 62.38 % | Urieli & Berchowitz: 8.30 kW / 62.5 % |
| Adiabatic + loss ladder (ours, eps_r=0.95) | 6.46 kW | 40.1 % | — |
| Best published dynamic model (Timoumi) | 4.27 kW | 38.5 % | — |
| EXPERIMENT (GPU-3) | 3.96 kW | 35.0 % | NASA Lewis data via literature |

Charge mass predicted 1.138 g vs published 1.136 g. No parameter tuning
was used anywhere in the ladder. Remaining model–experiment gap is
attributed to finite-rate heat transfer, coupled pressure drop, shuttle
loss and gas-spring hysteresis (named, not fitted).

## TEG device model (Step 3)
Bi2Te3 module (127 couples): verified against the textbook ZT efficiency
formula (model 0.15–0.3 pp below the max-efficiency formula at matched
load — the correct power-vs-efficiency offset). With contact/bypass
allowances: 14.3 W, 7.7 % at 500/300 K junctions. PbTe set added for the
hot exhaust stage.

## Coupled system (Step 4) — exhaust source 1100 K, C = 45 W/K, sink 300 K
| Configuration | Total power | vs engine alone |
|---|---|---|
| Engine alone (Tk 310 K) | 5.95 kW | — |
| A: + segmented exhaust-bottoming TEG (to 430 K stack) | 6.76 kW | **+13.7 %** |
| B: + cold-end in-system TEG (water-cooled, best N) | 5.68 kW | −4.5 % |
| A + B (water-cooled) | 6.52 kW | +9.6 % |

Config B regime map (net gain vs direct cooling): B pays only when the
baseline cooler approach is large (hot-climate air cooling): +123 W at
25 K approach/N=800, +459 W at 40 K/N=800, **+780 W at 55 K/N=800**;
always negative with a good water cooler (approach 10 K).
**Design principle:** a cascade TEG pays only on heat streams with no
competing use; on the engine rejection path it competes against direct
cooling and wins only when that cooling is poor.

## AI layer (Step 5) — surrogate + NSGA-II + Sobol, optima VERIFIED
Dataset: 300 Latin-hypercube designs evaluated on the coupled model
(fast fidelity, -1.24 % W bias vs full, stated). Variables: Th 880-1020 K,
p_mean 2.8-6.9 MPa, f 25-55 Hz, N_B 0-800, dT_int 2-12 K, T_stack 400-520 K.
Surrogates (gradient boosting): 5-fold CV R^2 = 0.85 (power), 0.85
(efficiency) - a guide, not gospel; hence every reported optimum was
re-evaluated on the TRUE full-fidelity model:

| Design | Surrogate | TRUE (full fidelity) |
|---|---|---|
| Max power | 10.61 kW / 33.8 % | **10.79 kW / 34.8 %** |
| Knee | 10.59 kW / 38.1 % | **10.72 kW / 39.4 %** |
| Max efficiency | 10.35 kW / 38.9 % | **11.10 kW / 42.2 %** |

All optima sit in one neighbourhood: Th ~1015 K, p_mean ~6.7-6.8 MPa,
f ~52 Hz, N_B ~800 - i.e. at the high-loading boundary of the design box
(beyond-box optimum possible; GPU-3 hardware envelope noted). Key
discovery: at high engine loading the cold-end TEG (config B) flips from
liability to asset - rejected-heat flow grows with throughput while its
temperature drop is set by array area.
Sobol (power): p_mean 0.56 >> N_B 0.23 > f 0.09 > Th 0.03 >> rest.
vs the Step-4 hand-picked reference (6.76 kW / 22.4 %): the verified
optimised system reaches 10.7-11.1 kW / 39-42 %.
