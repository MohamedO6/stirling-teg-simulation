# Comprehensive manuscript and repository review — 2026-12-04

**Recommendation: technically reviewable as a conditional numerical study; major scientific strengthening remains advisable before an ambitious Q1 submission.** The package now has an explicit, reproducible evidence chain. That improvement does not establish physical accuracy or sufficient novelty for a particular journal. Q1 is a journal ranking, not a certification achieved by passing a test count.

## What was reviewed

The active engine/loss/device/coupling implementations; source and sink accounting; feasibility and bypass handling; the 300-design dataset; classifiers, regressors, seeded search and evaluated front; all 180 attempted UQ draws and conditional statistics; Sobol extrapolation scenarios; material treatments and discretisation; figures; numerical claims; declarations and author contributions; dependencies, regeneration instructions and evidence integrity. Source checks cover the load-bearing benchmark and contextual references, with access limits recorded in SOURCE_AUDIT.md. Historical scripts remain for provenance and are not endorsed as current results.

## What the evidence establishes

- **13/13** physical/regression assertion groups passed.
- **24/24** headline and independently recomputed candidate comparisons passed.
- **4/4** cross-file evidence groups passed (seeded input design, analysis counts/front, raw UQ records/statistics, manuscript assets/declarations).
- Device analytical/energy tests and the audit driver completed with failure propagation.
- Ideal-core refinement: 720 steps/30 cycles versus 2,880 steps/60 cycles differs by 0.0002 W at the comparison point. This does not certify all operating points.
- Dataset rebuilt: 300 inputs; 186 BASE-feasible and 201 B-feasible rows. All valid BASE/A states are retained when B fails.
- Candidate union: 48 full-model evaluations and 3 evaluated non-dominated equipped designs.

The reported engine comparison is 5.233 kW indicated versus 3.958 kW indicated: **+32.2%**, not agreement obtained by applying a drive factor. The numerical periodic-integration error has been corrected. The remaining discrepancy is scientific/model-form error, not a rounding issue.

The reported exhaust benefit is conditional on a large specified heat source and a separate cold-junction-controlled loop. Continuous module equivalents are not a buildable design. Integer bank counts are now thermally re-solved. Gross accounting gains are distinguished from delivered electrical power and illustrative auxiliary-adjusted gains.

The corrected paired UQ contains no positive jointly feasible gains in these samples. Its finite-sample upper bounds and excluded states are explicit. The input distributions are assumed, and no inference of zero probability or universal impossibility is justified. The derivative criterion is an accounting decomposition with a local approximation, not an independently validated physical law.

## Remaining reviewer vulnerabilities, in priority order

1. **Engine physical validation and kinematics.** Reconcile the sinusoidal approximation with actual rhombic motion; establish the regenerator velocity/area convention; compare on the correct indicated basis at several extractable conditions. Calibrating a drive factor to bracket the measurement is not a solution. The model's heater duty also differs from the value inferred from the cited efficiency if the same heat-input basis applies.
2. **Material data traceability and coupled response.** Identify exact measured property datasets, specimen/composition and temperature coverage. Validate the cold-end response using a measured curve or an independently validated higher-fidelity model. Internal BVP agreement shares the same assumed property data and cannot replace these checks.
3. **Novelty.** The algorithms are standard and the screening relation is largely an accounting identity. A Q1 argument should rest on a demonstrably new, physically supported comparison or generalisable design result. A focused comparison with the closest full papers is still needed; checking abstracts and metadata is not an exhaustive novelty review.
4. **Installed-system accounting.** Model or measure exhaust backpressure, coolant/HX sizing, contact interfaces and auxiliary power. Re-optimise using one consistently delivered/net objective if claiming plant electrical superiority. A fixed-temperature second coolant loop is a substantial assumption.
5. **Robustness and search scope.** Current UQ is conditional and fixed-point; model-form error is unsampled. Sobol rankings shift strongly when classifier-infeasible predictions are perturbed. Selected candidate verification establishes those designs, not a globally optimal or robust Pareto frontier. Journal-specific length, formatting, reference style and submission declarations also require a chosen target journal.

## Readiness decision

No further cosmetic version is needed to make the current scope legible. The corrected Markdown paper and evidence can be shared for technical review. For a demanding Q1 thermal/energy journal, the remaining priorities above are substantive research work. The present review does not call the study experimentally validated, reviewer-proof, or guaranteed publishable. No PDF/DOCX build or journal submission was performed in this task.

## Corrections made in the audit series

1. Propagate paired engine parameters into BASE; evaluate source feasibility separately for both branches and retain all attempted uncertainty draws.
2. Recover exact BASE for zero inserted modules; require actual B convergence.
3. Enforce material-specific hot-junction caps, conserve source heat when rounding bank counts, and retain the final short stream slice.
4. Integrate the complete periodic cycle. The old endpoint-excluding trapezoid omitted the closing interval in work and loss integrals. Reset the donor-direction seed on each engine call and report periodic-state residuals.
5. Account for contact Joule heat and passive thermal bypass separately in the BVP. Remove overwritten boundary terms and use second-order boundary fluxes. A constant-property test now checks both power and hot-side heat with these factors enabled.
6. Rebuild dataset/search/UQ/Sobol/property/reference evidence and figures. Use each configuration's own classifier and true feasibility. Stored headline candidates are recomputed, not checked against their own rounded cache.
7. Correct the published 3,958 W quantity to indicated power. Withdraw mechanical-efficiency bracketing as validation. Remove unsupported exact property-table attribution and distinguish numerical checks from physical validation.
8. Replace stale active results documentation; preserve old notes as explicitly historical. Synchronise both manuscript copies and the authors' confirmed joint CRediT roles.

## Author contributions

Both authors confirmed joint work on conceptualisation, methodology, software, validation, formal analysis, investigation and both drafting and revision. The CRediT statement records that shared contribution without adding unsupported funding acquisition or supervision roles.
