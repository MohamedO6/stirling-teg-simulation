"""Generate the nominal configuration/regime-map numbers from the models."""
import json
from pathlib import Path
from system import exhaust_bottoming
from system2 import base_point, config_B2, C_SRC, T_SRC


def compute():
    # Th = 975 K is the COUPLED reference on the upgraded model: the
    # UA_H = 300 W/K heater constraint solves to Th = 974.7 K under water
    # cooling; the audited 981 K point would need UA_H = 356 W/K on the
    # upgraded model and is outside the search constraint. UA_required at
    # 975 K: 294 (water) / 266 (air mild) / 237 (air hot) W/K -- feasible.
    results = dict(Th_K=975., pressure_Pa=4.13e6, frequency_Hz=41.72,
                   fidelity='reduced: 360 steps, 14 cycles', scenarios={})
    for name,(ambient,cooler) in {'water':(300.,950.),'airmild':(305.,475.),
                                 'airhot':(315.,300.)}.items():
        base = base_point(975.,4.13e6,41.72,ambient,cooler,fast=True)
        arrays = {}
        for number in (200,400,800):
            b = config_B2(975.,4.13e6,41.72,ambient,cooler,N_mod=number,fast=True)
            if not b.get('feasible'):
                raise RuntimeError(f'nominal {name}/{number} infeasible')
            arrays[str(number)] = dict(total_W=b['W_tot'], engine_W=b['engine']['W_net'],
                TEG_W=b['P_teg'], gain_W=b['W_tot']-base['W_tot'],Tk_K=b['Tk'])
        row = dict(BASE_W=base['W_tot'],BASE_Tk_K=base['Tk'],arrays=arrays)
        if name=='water':
            outlet=T_SRC-base['engine']['Q_h']/C_SRC
            power,count,_=exhaust_bottoming(outlet,C_SRC,430.,Tc_j=310.)
            pi,ni,_=exhaust_bottoming(outlet,C_SRC,430.,Tc_j=310.,integer_modules=True)
            b=config_B2(975.,4.13e6,41.72,ambient,cooler,N_mod=800,fast=True)
            pb,_,_=exhaust_bottoming(T_SRC-b['engine']['Q_h']/C_SRC,C_SRC,430.,Tc_j=310.)
            row.update(A_TEG_W=.95*power,A_W=base['W_tot']+.95*power,
                       AB_W=b['W_tot']+.95*pb,module_count_continuous=count,
                       module_count_integer=ni,A_integer_TEG_W=.95*pi,
                       heater_outlet_K=outlet,heater_duty_W=base['engine']['Q_h'])
        results['scenarios'][name]=row
    return results


if __name__=='__main__':
    result=compute()
    Path('reference_results.json').write_text(json.dumps(result,indent=2)+'\n', encoding="utf-8")
    print('Nominal reference/regime-map results saved to reference_results.json')
