# Current results — 2026-12-04

This file replaces all earlier Step 1–5 summaries. Historical statements in NOTES.md and older commits are not the current evidence.

Engine comparison: 5.627 kW indicated, 32.87% efficiency; published comparison 3.958 kW indicated, 35%. The power discrepancy is +42.2%. A brake-efficiency rescaling does not resolve it.

## Coupled 975 K nominal reference

Totals sum indicated engine power and conditioned TEG power before auxiliaries.

| Configuration | Accounting total (kW) |
|---|---|
| BASE | 5.025 |
| A | 10.512 |
| B (800) | 4.623 |
| A+B | 10.218 |

Continuous A: 5.487 kW, 276.20 module-equivalents. Integer-bank scenario: 4.709 kW from 292 modules.

## Best found equipped candidates

Full fidelity, finite candidate union; not certified global optima.

| Configuration | Accounting total (kW) |
|---|---|
| BASE | 7.341 |
| A | 12.618 |
| B | 7.212 |
| A+B | 12.295 |

## Paired uncertainty

| Cooling | Jointly feasible | Positive gains | Median gain (W) | One-sided 95% upper probability |
|---|---|---|---|---|
| water | 20/60 | 0 | -389.9 | 13.9% |
| airmild | 27/60 | 0 | -360.5 | 10.5% |
| airhot | 43/60 | 0 | -328.8 | 6.7% |

See the manuscript and JSON records for assumptions, exclusions and limitations.
