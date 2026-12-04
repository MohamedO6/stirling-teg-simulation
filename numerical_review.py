"""Independent mesh, cycle-closure and device diagnostics for the final review."""
import json
from pathlib import Path
from adiabatic import adiabatic
from system import engine_point
from teg import TEGModule
from teg_seg import seg_solve


def main():
    core=[]
    for steps,cycles in [(360,14),(720,30),(720,60),(1440,60),(2880,60)]:
        r=adiabatic(nsteps=steps,ncycles=cycles)
        core.append(dict(steps=steps,cycles=cycles,power_W=r['W']*41.72,
                         eta=r['eta'],mass_g=r['M_kg']*1000,
                         periodic_residual=r['periodic_residual'],
                         mean_pressure_Pa=r['p_mean_actual']))
        print('engine refinement',core[-1],flush=True)
    e=engine_point(977.,288.)
    eps={str(v):engine_point(977.,288.,eps_regen=v)['eta_eng'] for v in [.90,.95,.97]}
    derivative=(engine_point(977.,330.,fast=True)['W_net']-engine_point(977.,288.,fast=True)['W_net'])/42.
    devices=[]
    for material,hot,cold,geom in [('bi2te3',500.,300.,{}),('bi2te3',450.,310.,{}),
                                 ('pbte',800.,500.,dict(leg_area=4e-6,leg_len=.002))]:
        for factors in [(1.,1.),(1.15,1.05)]:
            module=TEGModule(material=material,r_factor=factors[0],k_factor=factors[1],**geom)
            mean=module.operate(hot,cold)
            for mesh in [40,80,160,320]:
                r=seg_solve(module,hot,cold,M=mesh)
                if not r['converged'] or not r['eta_below_carnot']:
                    raise AssertionError('device diagnostic failed')
                devices.append(dict(material=material,Th=hot,Tc=cold,r_factor=factors[0],
                    k_factor=factors[1],mesh=mesh,P_W=float(r['P']),eta=float(r['eta']),
                    rel_balance=float(r['rel_balance']),mean_P_W=float(mean['P']),
                    power_difference_percent=float(100*(r['P']/mean['P']-1))))
    result=dict(core=core,loss_benchmark=e,eps_efficiencies=eps,
                cold_secant_W_per_K=derivative,devices=devices,
                experimental_reference=dict(power_W=3958.,eta=.35,basis='measured power output (case-study context: indicated)',
                    source='https://people.ohio.edu/urieli/stirling/engines/Rhombic-GPU-3.pdf'),
                scope='Numerical diagnostics on the upgraded model (rhombic kinematics, traceable TEG data); internal verification only, not experimental validation.')
    Path('numerical_review_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Numerical review saved',flush=True)


if __name__=='__main__':main()
