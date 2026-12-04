"""Side-effect-free evaluation of stored designs for independent reproduction.

Each configuration uses its own engine state, source-feasibility check and
the authoritative sliced bottoming model. Importing starts no search.
"""
import numpy as np
from system2 import (base_point, config_B2, bottoming, ua_required,
                     T_SRC, C_SRC, UA_H)


def evaluate_design(x, fast=False):
    Th, pressure, frequency, count, interface, stack = map(float, x)
    base = base_point(Th, pressure, frequency, 300., 950., fast=fast)
    e0 = base['engine']
    ua0, outlet0 = ua_required(e0['Q_h'], Th)
    pa, _ = bottoming(outlet0, stack, 300.) if outlet0 > stack else (0., 0.)
    out = dict(W_BASE=e0['W_net'], W_A=e0['W_net'] + pa,
               W_eng0=e0['W_net'], P_A=pa, Qh0=e0['Q_h'],
               feas_base=bool(ua0 <= UA_H), UA_base=float(ua0))
    b = config_B2(Th, pressure, frequency, 300., 950.,
                  dT_int=interface, N_mod=int(count), fast=fast)
    if not b.get('feasible') or not b.get('converged'):
        return dict(out, W_B=np.nan, W_AB=np.nan, W_engB=np.nan,
                    P_B=np.nan, P_AonB=np.nan, QhB=np.nan, feas_B=False)
    uab, outletb = ua_required(b['engine']['Q_h'], Th)
    pab, _ = bottoming(outletb, stack, 300.) if outletb > stack else (0., 0.)
    return dict(out, W_B=b['W_tot'], W_AB=b['W_tot'] + pab,
                W_engB=b['engine']['W_net'], P_B=b['P_teg'], P_AonB=pab,
                QhB=b['engine']['Q_h'],
                feas_B=bool(uab <= UA_H), UA_B=float(uab),
                eta_ext_AB=(b['W_tot'] + pab)/(C_SRC*(T_SRC-stack)))
