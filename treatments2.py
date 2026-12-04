"""Executed PbTe extrapolation scenarios, with genuinely extended tables.

The old script selected tt<500 on a table starting at 500, so all three
treatments were identical. These are explicit scenarios, not error bounds.
"""
import json
from pathlib import Path
import numpy as np
import teg
from teg import TEGModule
from teg_seg import seg_solve
from system import exhaust_bottoming


def extended_table(original, treatment):
    tt,*properties=original
    added=np.arange(300.,500.,25.)
    grid=np.r_[added,tt]
    values=[]
    for array,factor in zip(properties,[.8,1.3,1.2]):
        if treatment=='linear':
            low=array[0]+(array[1]-array[0])/(tt[1]-tt[0])*(added-tt[0])
        else:
            low=np.full_like(added,array[0]*(factor if treatment=='stress' else 1.))
        values.append(np.r_[low,array])
    return (grid,*values)


def main():
    report={'source_K':998.,'stack_K':430.,'cold_junction_K':310.,
            'stress_definition':'alpha x0.8, rho x1.3, k x1.2 through 475 K; linear return to original values at 500 K',
            'segment_size':[],'property_cases':{}}
    for size in [40.,20.,10.,5.]:
        power,count,_=exhaust_bottoming(998.,150.,430.,Tc_j=310.,dTs=size)
        report['segment_size'].append(dict(slice_K=size,delivered_W=.95*power,module_equivalents=count))
    original=teg.MATERIALS['pbte']
    module=TEGModule(material='pbte',leg_area=4e-6,leg_len=.002)
    try:
        for label in ['clamp','linear','stress']:
            teg.MATERIALS['pbte']=extended_table(original,label)
            result=seg_solve(module,700.,350.,M=80)
            if not result['converged'] or not result['eta_below_carnot']:
                raise AssertionError(f'{label} BVP failed to converge physically')
            power,count,_=exhaust_bottoming(998.,150.,430.,Tc_j=310.)
            report['property_cases'][label]=dict(stack_delivered_W=.95*power,
                module_P_W=result['P'],module_eta=result['eta'],
                module_balance_W=result['balance_W'],module_equivalents=count,
                properties_at_350K=list(teg.props(350.,'pbte')))
            print(label,report['property_cases'][label],flush=True)
        cases=report['property_cases']
        assert not np.isclose(cases['linear']['module_P_W'],cases['clamp']['module_P_W'],rtol=1e-5)
        assert cases['stress']['module_P_W'] < cases['clamp']['module_P_W']
    finally:
        teg.MATERIALS['pbte']=original
    Path('property_treatments_results.json').write_text(json.dumps(report,indent=2)+'\n', encoding="utf-8")


if __name__=='__main__': main()
