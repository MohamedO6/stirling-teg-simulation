"""Cross-file integrity checks independent of the model's numerical rerun."""
import json
import re
from pathlib import Path
import numpy as np
from scipy.stats import beta,qmc


def read(name):return json.loads(Path(name).read_text(encoding='utf-8'))


def main():
    data=np.genfromtxt('dataset3.csv',delimiter=',',names=True)
    audit=read('dataset3_audit.json')
    actual=np.column_stack([data[k] for k in ['Th','p','f','NB','dT','Ts']])
    lo=np.array([880.,2.8e6,25.,0.,2.,400.]);hi=np.array([1020.,6.9e6,55.,800.,12.,520.])
    expected=lo+qmc.LatinHypercube(d=6,seed=123).random(300)*(hi-lo)
    assert np.allclose(actual,expected,rtol=1e-14)
    assert len(data)==audit['rows']==300
    for field,flag in [('W_BASE','feas_base'),('W_A','feas_base'),('W_B','feas_B'),('W_AB','feas_B')]:
        assert np.isfinite(data[field][data[flag]>.5]).all()
    assert int(data['feas_base'].sum())==audit['base_feasible']
    assert int(data['feas_B'].sum())==audit['B_feasible']
    print('PASS dataset seed, shape, retained states and feasibility records')
    result=read('ai_layer3_results.json')
    for flag in ['feas_base','feas_B']:
        assert sum(map(sum,result[flag]['cm']))==300
    for cfg,flag in [('BASE','feas_base'),('A','feas_base'),('B','feas_B'),('A+B','feas_B')]:
        assert result[cfg]['n']==int(data[flag].sum())
    for i,v in enumerate(result['front']):
        assert v[2][3]>=1
        assert not any(w[0]>=v[0] and w[1]>=v[1] and (w[0]>v[0] or w[1]>v[1]) for w in result['front'])
    print('PASS analysis sample counts and stored-front non-dominance')
    uq=read('uq2_results.json')
    for scenario,s in uq['scenarios'].items():
        gains=np.load(f'uq2_{scenario}.npy')
        values=[]
        assert len(s['records'])==len(gains)==60
        for i,r in enumerate(s['records']):
            joint=r['base_feasible'] and r['B_feasible']
            assert joint==bool(np.isfinite(gains[i]))
            if joint:
                assert r['UA_base_W_K']<=300 and r['UA_B_W_K']<=300 and r['B_converged']
                assert gains[i]==r['gain_W']
                values.append(r['gain_W'])
        n=len(values);pos=int(np.sum(np.array(values)>0))
        assert s['n']==n and s['positive']==pos
        assert np.isclose(s['median_W'],np.median(values))
        assert np.allclose(s['band90_W'],np.percentile(values,[5,95]))
        upper=1. if pos==n else beta.ppf(.95,pos+1,n-pos)
        assert np.isclose(s['upper_95_probability_positive'],upper)
    print('PASS all attempted UQ records, exclusions, arrays and conditional statistics')
    text=Path('manuscript_submission.md').read_text(encoding='utf-8')
    for path in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text):assert Path(path).is_file(),path
    assert 'To be confirmed' not in text
    assert 'measured indicated power output' in text and '3,958 W' in text
    assert 'Mohamed Tamer Mohamed and Mohamed Awad Nabieh:' in text
    print('PASS manuscript images, corrected benchmark basis and author contributions')
    print('EVIDENCE CHECK DONE: 4 groups passed')


if __name__=='__main__':main()
