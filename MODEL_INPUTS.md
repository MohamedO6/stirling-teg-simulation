# Numerical material inputs

These are **illustrative arrays**, not a traceable measured specimen dataset.
General books [10,11] do not establish the provenance of these exact numbers.
Alpha is per couple; resistivity and conductivity are per leg. Linear interpolation
and endpoint clamping are used. Each module has 127 couples. Bi2Te3 leg area is
1.96 mm² and length 1.2 mm; PbTe leg area is 4 mm² and length 2 mm.
Contact resistance multiplier is 1.15 and thermal bypass multiplier is 1.05.

## bi2te3

| T (K) | Couple alpha (microV/K) | Per-leg rho (microohm m) | Per-leg k (W/m K) |
|---|---|---|---|
| 300 | 420.0 | 10.0 | 1.55 |
| 350 | 435.0 | 11.0 | 1.45 |
| 400 | 445.0 | 12.5 | 1.40 |
| 450 | 450.0 | 14.5 | 1.42 |
| 500 | 445.0 | 17.0 | 1.50 |
| 550 | 430.0 | 20.0 | 1.62 |

## pbte

| T (K) | Couple alpha (microV/K) | Per-leg rho (microohm m) | Per-leg k (W/m K) |
|---|---|---|---|
| 500 | 340.0 | 12.0 | 2.60 |
| 600 | 380.0 | 15.0 | 2.30 |
| 700 | 410.0 | 19.0 | 2.10 |
| 800 | 430.0 | 24.0 | 2.00 |
| 850 | 435.0 | 27.0 | 2.00 |

Sub-500 K PbTe alternatives are defined in treatments2.py and property_treatments_results.json. Source/sink and uncertainty assumptions are stated in manuscript_submission.md. The adopted regenerator superficial-velocity area of 24.06 cm² remains unreconciled to an identified geometric source.
