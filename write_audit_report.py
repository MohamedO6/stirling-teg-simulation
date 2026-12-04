"""Write audit documentation from completed test/output records."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys


def main():
    reproduction=json.loads(Path('reproduction_results.json').read_text(encoding="utf-8"))
    if reproduction['passed'] != reproduction['total']:
        raise RuntimeError('cannot issue a passing audit report')
    physics=Path('physics_test_log.txt').read_text(encoding='utf-8-sig')
    if 'ALL TESTS PASSED' not in physics:
        raise RuntimeError('physics assertion suite has not passed')
    R=json.loads(Path('ai_layer3_results.json').read_text(encoding="utf-8"))
    U=json.loads(Path('uq2_results.json').read_text(encoding="utf-8"))['scenarios']
    D=json.loads(Path('dataset3_audit.json').read_text(encoding="utf-8"))
    report=f'''# Independent computational audit — 2026-12-04

Base reviewed: `0e8101a5fcdaf7a2e281f38a365a2e1247f835ef`.
Scope: implementation consistency and reproducibility, not experimental validation.

## Corrections made

1. BASE now passes `eps_regen` and `dp_factor` to every engine evaluation.
   The new paired-parameter regression test failed before this fix and passes after it.
2. The zero-module B call exactly recovers BASE, including perturbed parameters.
3. UQ applies identical engine/cooling draws to both branches and reports source
   feasibility separately; gains are conditional on both states being feasible.
4. Both material hot-junction caps are enforced in bottoming. Integer bank counts
   are re-solved against the fixed stream heat, preventing extra heat/power creation.
5. The dataset retains valid BASE/A results when B is infeasible.
6. Stored optimisation points are independently recomputed by `reproduce_check.py`;
   comparing cached values with their own rounding has been removed. Failures return
   a nonzero exit code. The audit propagates child-test failures and uses the active interpreter.
7. PbTe treatment tables genuinely extend below 500 K before perturbation. The old
   below-500 mask selected no entries, so its alternative treatments were identical.
8. The candidate union includes sampled winners, stack-bound variants, larger arrays
   and bypass controls. Figures and manuscript tables read the generated results.
9. The dependency file is installable; the exact audited environment is recorded.

## Executed evidence

- Physical assertion suite: 10 groups passed (`physics_test_log.txt`).
- Headline/candidate reproduction: **{reproduction['passed']}/{reproduction['total']}**
  comparisons passed (`reproduction_results.json`). Nominal comparisons use printed
  rounding tolerances; stored designs are reevaluated at full fidelity.
- Dataset regenerated: {D['rows']} seeded rows; {D['base_evaluated']} BASE states and
  {D['B_evaluated']} B states evaluated; {D['base_feasible']} source-feasible BASE
  designs and {D['B_feasible']} source-feasible B designs.
- Full-fidelity candidate union: {R['verification']['candidates']} evaluations;
  {len(R['front'])} evaluated non-dominated equipped A+B designs.
'''
    for name,u in U.items():
        report+=f"- UQ {name}: {u['n']}/60 jointly feasible; {u['positive']} positive gains; median {u['median_W']:.1f} W; one-sided 95% upper probability {100*u['upper_95_probability_positive']:.1f}%.\n"
    report+='''
## Limits

The tests do not independently validate cold-end sensitivity, thermoelectric
property provenance, low-temperature extrapolation, or net installed-system
performance. Source-infeasible draws are not assigned a gain sign. Probability
bounds are conditional on the assumed distributions and joint feasibility.
The evaluated front is not proof of global optimality. No journal acceptance
or physical prototype performance is certified by this audit.
'''
    Path('AUDIT.md').write_text(report, encoding="utf-8")
    Path('REPRODUCTION.md').write_text(f'''# Reproduction report — independent computational revision

Run `python reproduce_check.py` from the repository root after installation.

Latest executed result: **{reproduction['passed']}/{reproduction['total']} PASS**.
The detailed values, tolerances and statuses are in `reproduction_results.json`.
Every stored best design and front point is recomputed using `verification.py`;
the script exits nonzero on a failed comparison or infeasible stored design.
This checks numerical consistency, not independent physical accuracy.

`python tests_physics.py` separately checks ten physical/regression groups.
See `README.md` for the full regeneration order and `AUDIT.md` for scope.
''', encoding="utf-8")
    Path('README_EVIDENCE.md').write_text('''# Evidence package

The active installation and reproduction instructions are in [README.md](README.md).
The completed checks are recorded in [AUDIT.md](AUDIT.md) and
[REPRODUCTION.md](REPRODUCTION.md). `audit_manifest.json` hashes the current
model, numerical outputs and manuscript files. Historical scripts and cached
results in earlier commits are not the current evidence chain.
''', encoding="utf-8")
    notes=Path('NOTES.md').read_text(encoding="utf-8")
    marker='## Independent paired-UQ and reproduction correction (2026-12-04)'
    if marker not in notes:
        notes+='\n\n'+marker+'\n\n'+report.split('## Corrections made\n\n',1)[1].split('## Executed evidence',1)[0]
        notes+='The earlier 12–17% positive-gain estimate is withdrawn because BASE dropped the paired engine parameters. The current conditional statistics and all attempted draws are stored in uq2_results.json. Both authors confirmed joint participation in the core research and writing activities; CRediT was updated accordingly.\n'
        Path('NOTES.md').write_text(notes, encoding="utf-8")
    files=[]
    for pattern in ['*.py','requirements*.txt','dataset3.csv','*_results.json',
                    'reference_results.json','verified_candidates.json',
                    'manuscript*.md','step2_ladder.png','step4_v2.png','step5_v3.png',
                    '*test_log.txt','uq2_*.npy','front3_raw.npy','AUDIT.md','REPRODUCTION.md']:
        files.extend(Path('.').glob(pattern))
    hashes={}
    for p in sorted(set(files)):
        content=p.read_bytes()
        if p.suffix in ('.py','.md','.txt','.json','.csv'):
            content=content.replace(b'\r\n',b'\n')
        hashes[str(p)]=hashlib.sha256(content).hexdigest()
    manifest=dict(audit_date='2026-12-04',base_commit='0e8101a5fcdaf7a2e281f38a365a2e1247f835ef',
                  python=sys.version,dependencies={n:importlib.metadata.version(n) for n in
                    ['numpy','scipy','pandas','matplotlib','scikit-learn','pymoo','SALib']},
                  hash_mode='text normalized to LF; binary bytes unchanged',
                  reproduction_passed=reproduction['passed'],reproduction_total=reproduction['total'],
                  sha256=hashes)
    Path('audit_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n', encoding="utf-8")
    print(f'Audit report written: {reproduction["passed"]}/{reproduction["total"]} reproduction checks passed')


if __name__=='__main__': main()
