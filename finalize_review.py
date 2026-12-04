"""Generate current review documents and evidence hashes after completed checks."""
import hashlib
import importlib.metadata
import json
import re
import sys
from pathlib import Path


def read(name):return json.loads(Path(name).read_text(encoding='utf-8'))


def main():
    rep=read('reproduction_results.json')
    if rep['passed']!=rep['total']:raise RuntimeError('Reproduction has not passed')
    physics=Path('physics_test_log.txt').read_text(encoding='utf-8-sig')
    if 'ALL TESTS PASSED' not in physics:raise RuntimeError('Physics tests have not passed')
    groups=len(re.findall(r'(?m)^\d+\..*PASS',physics))
    if groups!=13:raise RuntimeError('Expected the complete 13-group assertion suite')
    evidence=Path('evidence_test_log.txt').read_text(encoding='utf-8-sig')
    if 'EVIDENCE CHECK DONE: 4 groups passed' not in evidence:raise RuntimeError('Cross-file checks have not passed')
    R=read('ai_layer3_results.json');D=read('dataset3_audit.json')
    expected_checks=14+len(R['best'])+2*len(R['front'])
    if rep['total']!=expected_checks:
        raise RuntimeError('Reproduction report does not match the current candidate/front count')
    U=read('uq2_results.json')['scenarios'];N=read('numerical_review_results.json')
    F=read('reference_results.json')['scenarios']['water'];e=N['loss_benchmark']
    checks=f'''- **{groups}/{groups}** physical/regression assertion groups passed.
- **{rep['passed']}/{rep['total']}** headline and independently recomputed candidate comparisons passed.
- **4/4** cross-file evidence groups passed (seeded input design, analysis counts/front, raw UQ records/statistics, manuscript assets/declarations).
- Device analytical/energy tests and the audit driver completed with failure propagation.
- Ideal-core refinement: 720 steps/30 cycles versus 2,880 steps/60 cycles differs by {abs(N['core'][1]['power_W']-N['core'][-1]['power_W']):.4f} W at the comparison point. This does not certify all operating points.
- Dataset rebuilt: {D['rows']} inputs; {D['base_feasible']} BASE-feasible and {D['B_feasible']} B-feasible rows. All valid BASE/A states are retained when B fails.
- Candidate union: {R['verification']['candidates']} full-model evaluations and {len(R['front'])} evaluated non-dominated equipped designs.
'''
    uq_rows='\n'.join(f"| {name} | {u['n']}/60 | {u['positive']} | {u['median_W']:.1f} | {100*u['upper_95_probability_positive']:.1f}% |" for name,u in U.items())
    corrections='''1. Propagate paired engine parameters into BASE; evaluate source feasibility separately for both branches and retain all attempted uncertainty draws.
2. Recover exact BASE for zero inserted modules; require actual B convergence.
3. Enforce material-specific hot-junction caps, conserve source heat when rounding bank counts, and retain the final short stream slice.
4. Integrate the complete periodic cycle. The old endpoint-excluding trapezoid omitted the closing interval in work and loss integrals. Reset the donor-direction seed on each engine call and report periodic-state residuals.
5. Account for contact Joule heat and passive thermal bypass separately in the BVP. Remove overwritten boundary terms and use second-order boundary fluxes. A constant-property test now checks both power and hot-side heat with these factors enabled.
6. Rebuild dataset/search/UQ/Sobol/property/reference evidence and figures. Use each configuration's own classifier and true feasibility. Stored headline candidates are recomputed, not checked against their own rounded cache.
7. Correct the published 3,958 W quantity to indicated power. Withdraw mechanical-efficiency bracketing as validation. Remove unsupported exact property-table attribution and distinguish numerical checks from physical validation.
8. Replace stale active results documentation; preserve old notes as explicitly historical. Synchronise both manuscript copies and the authors' confirmed joint CRediT roles.
'''
    limits='''The model does not independently validate cold-end response, exact material data or installed-system performance. The engine uses sinusoidal rather than actual rhombic motion, retains an unresolved regenerator area/velocity convention, and overpredicts the indicated-power comparison. Property arrays are illustrative. Parameter distributions, source/cooling conditions and drive efficiencies are assumptions. Conditional probabilities exclude source-infeasible draws; a zero observed count is not a zero physical probability. The evaluated candidate front does not prove global optimality. No journal acceptance or experimental performance is certified.'''
    audit=f'''# Computational audit — final comprehensive review, 2026-12-04

Reviewed baseline: `2b772502bba75549873bc4e1ac6ed8a1c8b67a13` (earlier correction branch); original main baseline `0e8101a5fcdaf7a2e281f38a365a2e1247f835ef`.
Scope: implementation consistency, source/claim checks and numerical reproducibility.

## Corrections

{corrections}
## Executed evidence

{checks}
## Correctly paired uncertainty

| Cooling | Jointly feasible | Positive gains | Median gain (W) | One-sided 95% upper probability |
|---|---|---|---|---|
{uq_rows}

The confidence bounds are conditional on joint feasibility under the assumed distributions.

## Scientific limits

{limits}

See FULL_REVIEW.md for readiness and SOURCE_AUDIT.md for source-specific decisions.
'''
    Path('AUDIT.md').write_text(audit,encoding='utf-8')
    Path('REPRODUCTION.md').write_text(f'''# Current reproduction report

Executed headline/candidate result: **{rep['passed']}/{rep['total']} PASS**.
Detailed values and tolerances: reproduction_results.json; full output: reproduction_test_log.txt.
The script independently reevaluates all reported best designs and every reported front point, checks true feasibility and exits nonzero on failure.

Physical/regression assertions: **{groups}/{groups}** groups; cross-file integrity: **4/4** groups.
The detailed logs and numerical_review_results.json are part of the evidence package.

Install from README.md, then run `python tests_physics.py`, `python teg_checks.py`, `python audit.py`, `python reproduce_check.py` and `python evidence_check.py`.
These are numerical and bookkeeping checks, not independent physical validation.
''',encoding='utf-8')
    totals=[('BASE',F['BASE_W']),('A',F['A_W']),('B (800)',F['arrays']['800']['total_W']),('A+B',F['AB_W'])]
    table='\n'.join(f'| {name} | {power/1000:.3f} |' for name,power in totals)
    best='\n'.join(f'| {name} | {value[1]/1000:.3f} |' for name,value in R['best'].items())
    Path('RESULTS.md').write_text(f'''# Current results — 2026-12-04

This file replaces all earlier Step 1–5 summaries. Historical statements in NOTES.md and older commits are not the current evidence.

Engine comparison: {e['W_net']/1000:.3f} kW indicated, {100*e['eta_eng']:.2f}% efficiency; published comparison 3.958 kW indicated, 35%. The power discrepancy is +{100*(e['W_net']/3958-1):.1f}%. A brake-efficiency rescaling does not resolve it.

## Fixed 981 K nominal reference

Totals sum indicated engine power and conditioned TEG power before auxiliaries.

| Configuration | Accounting total (kW) |
|---|---|
{table}

Continuous A: {F['A_TEG_W']/1000:.3f} kW, {F['module_count_continuous']:.2f} module-equivalents. Integer-bank scenario: {F['A_integer_TEG_W']/1000:.3f} kW from {int(F['module_count_integer'])} modules.

## Best found equipped candidates

Full fidelity, finite candidate union; not certified global optima.

| Configuration | Accounting total (kW) |
|---|---|
{best}

## Paired uncertainty

| Cooling | Jointly feasible | Positive gains | Median gain (W) | One-sided 95% upper probability |
|---|---|---|---|---|
{uq_rows}

See the manuscript and JSON records for assumptions, exclusions and limitations.
''',encoding='utf-8')
    review=f'''# Comprehensive manuscript and repository review — 2026-12-04

**Recommendation: technically reviewable as a conditional numerical study; major scientific strengthening remains advisable before an ambitious Q1 submission.** The package now has an explicit, reproducible evidence chain. That improvement does not establish physical accuracy or sufficient novelty for a particular journal. Q1 is a journal ranking, not a certification achieved by passing a test count.

## What was reviewed

The active engine/loss/device/coupling implementations; source and sink accounting; feasibility and bypass handling; the 300-design dataset; classifiers, regressors, seeded search and evaluated front; all 180 attempted UQ draws and conditional statistics; Sobol extrapolation scenarios; material treatments and discretisation; figures; numerical claims; declarations and author contributions; dependencies, regeneration instructions and evidence integrity. Source checks cover the load-bearing benchmark and contextual references, with access limits recorded in SOURCE_AUDIT.md. Historical scripts remain for provenance and are not endorsed as current results.

## What the evidence establishes

{checks}
The reported engine comparison is {e['W_net']/1000:.3f} kW indicated versus 3.958 kW indicated: **+{100*(e['W_net']/3958-1):.1f}%**, not agreement obtained by applying a drive factor. The numerical periodic-integration error has been corrected. The remaining discrepancy is scientific/model-form error, not a rounding issue.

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

{corrections}
## Author contributions

Both authors confirmed joint work on conceptualisation, methodology, software, validation, formal analysis, investigation and both drafting and revision. The CRediT statement records that shared contribution without adding unsupported funding acquisition or supervision roles.
'''
    Path('FULL_REVIEW.md').write_text(review,encoding='utf-8')
    Path('README_EVIDENCE.md').write_text('''# Evidence navigation

- README.md: active installation, checks and regeneration order.
- manuscript_submission.md: corrected Markdown paper with three linked PNG figures.
- RESULTS.md: current numerical summary; older notes are historical.
- AUDIT.md and REPRODUCTION.md: completed computational checks.
- FULL_REVIEW.md: scientific readiness and remaining reviewer vulnerabilities.
- SOURCE_AUDIT.md: source checks, corrections and unresolved provenance.
- MODEL_INPUTS.md: complete numerical material arrays with units and provenance status.
- audit_manifest.json: canonical text/raw binary SHA256 values; run python verify_manifest.py.
''',encoding='utf-8')
    from teg import MATERIALS
    inputs='''# Numerical material inputs

These are **illustrative arrays**, not a traceable measured specimen dataset.
General books [10,11] do not establish the provenance of these exact numbers.
Alpha is per couple; resistivity and conductivity are per leg. Linear interpolation
and endpoint clamping are used. Each module has 127 couples. Bi2Te3 leg area is
1.96 mm² and length 1.2 mm; PbTe leg area is 4 mm² and length 2 mm.
Contact resistance multiplier is 1.15 and thermal bypass multiplier is 1.05.

'''
    for material,arrays in MATERIALS.items():
        inputs+=f'## {material}\n\n| T (K) | Couple alpha (microV/K) | Per-leg rho (microohm m) | Per-leg k (W/m K) |\n|---|---|---|---|\n'
        inputs+='\n'.join(f'| {t:.0f} | {a*1e6:.1f} | {rho*1e6:.1f} | {k:.2f} |' for t,a,rho,k in zip(*arrays))+'\n\n'
    inputs+='Sub-500 K PbTe alternatives are defined in treatments2.py and property_treatments_results.json. Source/sink and uncertainty assumptions are stated in manuscript_submission.md. The adopted regenerator superficial-velocity area of 24.06 cm² remains unreconciled to an identified geometric source.\n'
    Path('MODEL_INPUTS.md').write_text(inputs,encoding='utf-8')
    notes=Path('NOTES.md').read_text(encoding='utf-8')
    if not notes.startswith('> HISTORICAL LOG'):
        notes='> HISTORICAL LOG — earlier numbers and readiness claims below are superseded. Use README.md, RESULTS.md, AUDIT.md and FULL_REVIEW.md for the current state.\n\n'+notes
    marker='## Comprehensive follow-up: source basis, periodic quadrature and device fluxes'
    if marker not in notes:notes+='\n\n'+marker+'\n\n'+corrections+'\nSee current generated evidence and the source audit.\n'
    Path('NOTES.md').write_text(notes,encoding='utf-8')
    files=[]
    for pattern in ['*.py','*.md','requirements*.txt','dataset3.csv','*_results.json',
                    'dataset3_audit.json','verified_candidates.json','step2_ladder.png',
                    'step4_v2.png','step5_v3.png','*_log.txt','uq2_*.npy','front3_raw.npy']:
        files.extend(Path('.').glob(pattern))
    hashes={}
    for p in sorted(set(files)):
        content=p.read_bytes()
        if p.suffix in ('.py','.md','.txt','.json','.csv'):content=content.replace(b'\r\n',b'\n')
        hashes[str(p)]=hashlib.sha256(content).hexdigest()
    manifest=dict(audit_date='2026-12-04',base_commit='2b772502bba75549873bc4e1ac6ed8a1c8b67a13',
        python=sys.version,dependencies={name:importlib.metadata.version(name) for name in
            ['numpy','scipy','pandas','matplotlib','scikit-learn','pymoo','SALib']},
        hash_mode='text normalized to LF; binary bytes unchanged',physics_groups=groups,
        cross_file_groups=4,reproduction_passed=rep['passed'],reproduction_total=rep['total'],sha256=hashes)
    Path('audit_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(f'Final review written; manifest contains {len(hashes)} files')


if __name__=='__main__':main()
