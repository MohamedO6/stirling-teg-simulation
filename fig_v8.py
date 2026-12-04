"""Submission figures from executable-model and analysis output files."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from system import engine_point


def main():
    reference=json.loads(Path('reference_results.json').read_text(encoding="utf-8"))
    analysis=json.loads(Path('ai_layer3_results.json').read_text(encoding="utf-8"))
    sensitivity=json.loads(Path('sobol3_results.json').read_text(encoding="utf-8"))
    engine=engine_point(977.,288.,4.13e6,41.72)
    fig,ax=plt.subplots(figsize=(6.4,3.4))
    values=[7.677,engine['W_net']/1000,3.958]
    ax.bar(['Adiabatic\ncore','Loss model','Experiment\n(brake)'],values,
           color=['#7aa6c2','#2e6f9e','#c25e7a'],width=.55)
    ax.axhspan(engine['W_net']*.69/1000,engine['W_net']*.84/1000,
               alpha=.15,color='#2e6f9e',label='Brake-equivalent band (0.69-0.84)')
    for i,v in enumerate(values): ax.text(i,v+.12,f'{v:.2f}',ha='center')
    ax.set(ylabel='Power (kW)',ylim=(0,8.6),title='GPU-3 benchmark')
    ax.legend(fontsize=8);fig.tight_layout();fig.savefig('step2_ladder.png',dpi=200);plt.close(fig)

    water=reference['scenarios']['water']
    fig,axes=plt.subplots(1,2,figsize=(9.2,3.4))
    totals=np.array([water['BASE_W'],water['A_W'],water['arrays']['800']['total_W'],water['AB_W']])/1000
    axes[0].bar(['BASE','A','B (800)','A+B'],totals,color=['#7aa6c2','#3f9e4d','#c25e7a','#7a9e3f'])
    for i,v in enumerate(totals): axes[0].text(i,v+.15,f'{v:.2f}',ha='center',fontsize=9)
    axes[0].set(ylabel='Accounting power (kW)',ylim=(0,11.8),title='Nominal reference (reduced fidelity)')
    x=np.arange(3)
    for offset,count in zip([-.22,0,.22],[200,400,800]):
        gains=[reference['scenarios'][name]['arrays'][str(count)]['gain_W']
               for name in ['water','airmild','airhot']]
        axes[1].bar(x+offset,gains,.22,label=f'N={count}')
    axes[1].axhline(0,color='k',lw=.8)
    axes[1].set_xticks(x,['Water\n300 K','Air mild\n305 K','Air hot\n315 K'])
    axes[1].set(ylabel='B gain over BASE (W)',title='Same cooling, fixed heater at 981 K')
    axes[1].legend(fontsize=8);fig.tight_layout();fig.savefig('step4_v2.png',dpi=200);plt.close(fig)

    front=analysis['front']
    fig,axes=plt.subplots(1,2,figsize=(9.2,3.4))
    power=np.array([v[0] for v in front])/1000; efficiency=np.array([v[1] for v in front])*100
    axes[0].plot(power,efficiency,'o-',color='#2e6f9e',ms=4)
    axes[0].set(xlabel='A+B accounting power (kW)',ylabel='Extracted-heat efficiency (%)',
                title='Evaluated Pareto front (full fidelity)')
    names=['p','NB','f','Ts','Th','dT']; x=np.arange(len(names)); central=sensitivity['as-modelled']
    first=[central[n][0] for n in names]; total=[central[n][1] for n in names]
    axes[1].bar(x-.18,first,.36,yerr=[sensitivity['S1_conf'][n] for n in names],capsize=2,label='S1')
    axes[1].bar(x+.18,total,.36,yerr=[sensitivity['ST_conf'][n] for n in names],capsize=2,label='ST')
    axes[1].set_xticks(x,names);axes[1].set(title='Surrogate Sobol indices, stated box',ylabel='Index')
    axes[1].legend(fontsize=8)
    for ax in axes:ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig('step5_v3.png',dpi=200);plt.close(fig)
    print('Figures regenerated from reference_results.json, ai_layer3_results.json and sobol3_results.json')


if __name__=='__main__': main()
