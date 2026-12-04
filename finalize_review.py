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
    # Expected group count is DERIVED from the suite source (Correction
    # Round 2: the count was previously hardcoded as 13 and went stale).
    suite=Path('tests_physics.py').read_text(encoding='utf-8')
    expected_groups=len(re.findall(r'(?m)^# \d+\.',suite))
    if groups!=expected_groups:
        raise RuntimeError(f'Assertion groups in log ({groups}) != suite source ({expected_groups})')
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
9. (Upgrade) Replace sinusoidal kinematics with the documented GPU-3 rhombic drive; reconcile the regenerator geometry; rebuild TEG tables from traceable measured data; add multi-condition validation and a balance-of-plant layer; regenerate all downstream results.
10. (Correction Round 2) Pressure drop: the standard Ergun equation on the superficial (gross-area) velocity is the primary correlation everywhere; the interstitial-velocity re-expression uses the transformed coefficients (A*eps, B*eps^2) and is asserted identical in the test suite; the previous free-flow variant is a different resistance model, retained only as a labelled sensitivity.
11. (Correction Round 2) ZT experiment: the earlier scaling (alpha x sqrt(s), k / sqrt(s)) realised an actual ZT multiplier of s^1.5, not s, and its mechanism narrative was contradicted by its own states. The experiment is rewritten with the actual multiplier and separate alpha/rho/k/joint pathways, full state records, and conclusions scoped to the tested families; the universal "no material rescues the architecture" claim is withdrawn.
12. (Correction Round 2) The pre-registered high-rejection-temperature protocol of research_literature.md s.4 is executed as specified (Tk 320-520 K, ZT 0.5-5, fair and 4x UA) alongside the near-ambient study; every reported gain names its basis (accounting / protocol-net / BOP-net), and "net" is no longer applied to the mixed accounting total.
13. (Correction Round 2) Property compilation correctly attributed to Freer et al. (2022); Bi2Te3 coherent-specimen alternatives propagated to config B; the delivered factor is defined as the combined drive x generator conversion factor (0.97 x 0.95 = 0.9215); the probability bound is named correctly (one-sided Clopper-Pearson exact); the evidence manifest and audit documents are regenerated for the final state.
14. (Correction Round 3) The stored differential-evolution point is re-evaluated at full fidelity (de_reevaluation.py): its bank rounds to zero B modules, so it is an A/bypass cross-check (12.61 kW continuous bank, 11.98 kW integer bank), not an A+B result; the reduced-fidelity 11.20 kW figure is removed. The protocol is supplemented by an absolute-ZT sweep (hypothesis_absolute_zt.py): achieved absolute ZT is tabulated for every protocol state (multiplier 5 realises only 1.60/2.28 at Tk 450/520 K), and multipliers are extended per condition to reach absolute ZT targets {1, 2, 3, 4, 5} (15.8 at 450 K, 11.0 at 520 K). A full numeric audit synchronises every table cell and percentage in both manuscripts against the result files, with each percentage's basis named; the sync verifier is extended accordingly.
15. (Correction Round 4) The protocol UA mechanism is corrected from the stored records: the coolant temperature is re-solved per UA so the BASE cold end sits at its target, configuration B's cold end and junction temperatures shift by up to ~0.3 K and its engine power by up to ~5 W between UA variants, and the gain change (-0.8 to -5.6 W) flows through the engine-penalty term, not the auxiliary term (< 0.01 W); the earlier auxiliary-only / fixed-junction-state description is withdrawn. ZT claims are separated into multiplier and absolute-ZT statements throughout and phrased as observations at tested points. README and the source audit are rewritten to the current state, the regeneration instructions include the round-3 scripts, and de_result.json / de_reevaluation.json are added to manifest coverage.
'''
    limits='''The model does not independently validate the coupled cold-end response or installed-system performance; our search found no suitable published coolant-sweep curve for the GPU-3. The engine implements documented rhombic kinematics and the standard Ergun correlation on the superficial velocity; a genuinely different resistance model (interstitial velocity in unchanged coefficients) predicts materially different benchmark power and is carried as a model-form sensitivity. TEG property tables are traceable to measured compilation rows and published fits, with the PbTe 400-500 K interval interpolated between anchors and the range above the top anchor extrapolated; Bi2Te3 specimen spread is probed by coherent alternatives, not bounded exhaustively. Parameter distributions, source/cooling conditions, BOP allowances and the combined conversion factor are stated assumptions; the BOP is an assumed-design scenario, not a sized installation. Conditional probabilities exclude source-infeasible draws; a zero observed count is not a zero physical probability. The evaluated candidate front does not prove global optimality. No journal acceptance or experimental performance is certified.'''
    import subprocess
    head=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()
    audit=f'''# Computational audit — final comprehensive review, 2026-12-04 (incl. Correction Round 2)

Reviewed state: `{head}` (branch fix/review-round-2, merged to main); upgrade baseline `ed02f3d2e959731658bf29180ccbdbec13a63ac3`; audited baseline `76d3d75`.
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

## Coupled 975 K nominal reference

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
    review=f'''# Comprehensive manuscript and repository review — 2026-12-04 (updated for the scientific upgrade and Correction Round 2)

**Recommendation: technically reviewable as a conditional numerical study; the two critical defects identified in independent review of the upgrade (pressure-drop velocity basis; ZT-experiment parameterisation) are corrected and all dependent results regenerated.** The package has an explicit, reproducible evidence chain. That does not establish physical accuracy or sufficient novelty for a particular journal. Q1 is a journal ranking, not a certification achieved by passing a test count.

## What was reviewed

The active engine/loss/device/coupling implementations; source and sink accounting; feasibility and bypass handling; the 300-design dataset; classifiers, regressors, seeded search and evaluated front; all 180 attempted UQ draws and conditional statistics; Sobol extrapolation scenarios; material treatments and discretisation; figures; numerical claims; declarations and author contributions; dependencies, regeneration instructions and evidence integrity. Source checks cover the load-bearing benchmark and contextual references, with access limits recorded in SOURCE_AUDIT.md. Historical scripts remain for provenance and are not endorsed as current results.

## What the evidence establishes

{checks}
The reported engine comparison is {e['W_net']/1000:.3f} kW indicated versus 3.958 kW indicated: **+{100*(e['W_net']/3958-1):.1f}%**, not agreement obtained by applying a drive factor. The numerical periodic-integration error has been corrected. The remaining discrepancy is scientific/model-form error, not a rounding issue.

The reported exhaust benefit is conditional on a large specified heat source and a separate cold-junction-controlled loop. Continuous module equivalents are not a buildable design. Integer bank counts are now thermally re-solved. Gross accounting gains are distinguished from delivered electrical power and illustrative auxiliary-adjusted gains.

The corrected paired UQ contains no positive jointly feasible gains in these samples. Its finite-sample upper bounds and excluded states are explicit. The input distributions are assumed, and no inference of zero probability or universal impossibility is justified. The derivative criterion is an accounting decomposition with a local approximation, not an independently validated physical law.

## Remaining reviewer vulnerabilities, in priority order

1. **Engine physical agreement.** Kinematics (rhombic) and the pressure-drop basis (standard Ergun, superficial velocity, with a velocity-basis invariance test) are now resolved as implementation questions; the remaining gap is physical: the model still does not reproduce the GPU-3 power and efficiency together, and its heater duty differs structurally from the value inferred from the cited efficiency. A different empirical resistance model moves the benchmark substantially and is reported as a model-form sensitivity, not hidden.
2. **Cold-end response.** Still without independent validation: our search found no suitable published coolant-sweep curve for this engine. The insertion verdict is a model result and is stated as such. Internal BVP agreement shares the same property data and cannot replace this check.
3. **Novelty.** The algorithms are standard and the screening relation is an accounting identity. The corrected ZT study supports a delimited numerical result (pathways and the pre-registered high-rejection-temperature protocol), not a universal impossibility claim; the paper's Q1 argument must rest on the placement comparison and its uncertainty treatment, stated at that scope.
4. **Installed-system accounting.** The BOP layer is an assumed-design scenario (stated allowances for pumps, fans, draft and interfaces), not a sized installation; exhaust backpressure is an allowance, and optimised designs are reported on the accounting basis, not as net-optimal plant designs.
5. **Robustness and search scope.** UQ remains conditional and fixed-point; model-form classes are reported as discrete scenarios. Sobol rankings shift when classifier-infeasible predictions are perturbed. Selected candidate verification establishes those designs, not a globally optimal or robust Pareto frontier. Journal-specific formatting and declarations require a chosen target journal.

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
    # MODEL_INPUTS.md is a curated, hand-maintained provenance document
    # (rewritten in the upgrade with traceable sources). It is NOT
    # regenerated here -- an earlier version of this generator overwrote
    # it with superseded baseline text. It is hashed into the manifest
    # like every other evidence file.
    notes=Path('NOTES.md').read_text(encoding='utf-8')
    if not notes.startswith('> HISTORICAL LOG'):
        notes='> HISTORICAL LOG — earlier numbers and readiness claims below are superseded. Use README.md, RESULTS.md, AUDIT.md and FULL_REVIEW.md for the current state.\n\n'+notes
    marker='## Comprehensive follow-up: source basis, periodic quadrature and device fluxes'
    if marker not in notes:notes+='\n\n'+marker+'\n\n'+corrections+'\nSee current generated evidence and the source audit.\n'
    Path('NOTES.md').write_text(notes,encoding='utf-8')
    files=[]
    for pattern in ['*.py','*.md','requirements*.txt','dataset3.csv','*_results.json',
                    'de_result.json','de_reevaluation.json',
                    'dataset3_audit.json','verified_candidates.json','step2_ladder.png',
                    'step4_v2.png','step5_v3.png','*_log.txt','uq2_*.npy','front3_raw.npy']:
        files.extend(Path('.').glob(pattern))
    hashes={}
    for p in sorted(set(files)):
        content=p.read_bytes()
        if p.suffix in ('.py','.md','.txt','.json','.csv'):content=content.replace(b'\r\n',b'\n')
        hashes[str(p)]=hashlib.sha256(content).hexdigest()
    manifest=dict(audit_date='2026-12-04',base_commit=head,
        python=sys.version,dependencies={name:importlib.metadata.version(name) for name in
            ['numpy','scipy','pandas','matplotlib','scikit-learn','pymoo','SALib']},
        hash_mode='text normalized to LF; binary bytes unchanged',physics_groups=groups,
        cross_file_groups=4,reproduction_passed=rep['passed'],reproduction_total=rep['total'],sha256=hashes)
    Path('audit_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(f'Final review written; manifest contains {len(hashes)} files')


if __name__=='__main__':main()
