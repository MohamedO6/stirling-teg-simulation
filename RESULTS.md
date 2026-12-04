# Current results — 2026-12-04

This file replaces all earlier Step 1–5 summaries. Historical statements in NOTES.md and older commits are not the current evidence.

Engine comparison: 5.233 kW indicated, 32.51% efficiency; published comparison 3.958 kW indicated, 35%. The power discrepancy is +32.2%. A brake-efficiency rescaling does not resolve it.

## Fixed 981 K nominal reference

Totals sum indicated engine power and conditioned TEG power before auxiliaries.

| Configuration | Accounting total (kW) |
|---|---|
| BASE | 4.701 |
| A | 10.389 |
| B (800) | 4.375 |
| A+B | 10.132 |

Continuous A: 5.688 kW, 229.53 module-equivalents. Integer-bank scenario: 5.061 kW from 245 modules.

## Best found equipped candidates

Full fidelity, finite candidate union; not certified global optima.

| Configuration | Accounting total (kW) |
|---|---|
| BASE | 7.206 |
| A | 12.473 |
| B | 6.961 |
| A+B | 12.363 |

## Paired uncertainty

| Cooling | Jointly feasible | Positive gains | Median gain (W) | One-sided 95% upper probability |
|---|---|---|---|---|
| water | 22/60 | 0 | -314.3 | 12.7% |
| airmild | 28/60 | 0 | -297.6 | 10.1% |
| airhot | 44/60 | 0 | -277.0 | 6.6% |

See the manuscript and JSON records for assumptions, exclusions and limitations.
