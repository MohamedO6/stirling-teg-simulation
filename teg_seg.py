"""Segmented-leg TEG check, done as a proper boundary-value problem.
Solves  d/dx(k dT/dx) + rho J^2 - tau J dT/dx = 0  on 40 nodes with local
properties (tau = T d(alpha)/dT, Thomson term), Dirichlet junction temps,
fixed-point iteration on properties and current. Compares module power and
efficiency at matched load against the mean-temperature model."""
import numpy as np
from teg import TEGModule, props

def seg_module(module, Th, Tc, M=40):
    N, A, L = module.N, module.A, module.L
    h = L / M
    T = np.linspace(Th, Tc, M + 1)
    I = 0.0
    for _ in range(300):
        Tn = 0.5 * (T[:-1] + T[1:])
        a_s = np.array([props(t, module.material)[0] for t in Tn])
        r_s = np.array([props(t, module.material)[1] for t in Tn])
        k_s = np.array([props(t, module.material)[2] for t in Tn])
        Voc = N * np.sum(a_s * (T[:-1] - T[1:]))
        R = N * np.sum(2 * r_s * h / A) * module.r_factor
        I_new = Voc / (2 * R)                      # matched load
        J = I_new / A                              # per-leg current density
        # node properties (interior nodes use segment averages)
        a_n = np.array([props(t, module.material)[0] for t in T])
        r_n = np.array([props(t, module.material)[1] for t in T])
        tau_n = T * np.gradient(a_n, T)
        k_face = k_s                               # segment conductivity = face conductivity
        # assemble tridiagonal for interior nodes 1..M-1
        n = M - 1
        A_mat = np.zeros((n, n)); b = np.zeros(n)
        for j in range(1, M):
            i = j - 1
            kp, km = k_face[j], k_face[j - 1]
            A_mat[i, i] = -(kp + km) / h ** 2
            if i > 0: A_mat[i, i - 1] = km / h ** 2 + tau_n[j] * J / (2 * h)
            else: b[i] -= (km / h ** 2 + tau_n[j] * J / (2 * h)) * Th
            if i < n - 1: A_mat[i, i + 1] = kp / h ** 2 - tau_n[j] * J / (2 * h)
            else: b[i] -= (kp / h ** 2 - tau_n[j] * J / (2 * h)) * Tc
            b[i] -= r_n[j] * J ** 2
        T_new = np.concatenate([[Th], np.linalg.solve(A_mat, b), [Tc]])
        if np.max(np.abs(T_new - T)) < 1e-9 and abs(I_new - I) < 1e-12:
            T, I = T_new, I_new; break
        T, I = T_new, I_new
    Tn = 0.5 * (T[:-1] + T[1:])
    a_s = np.array([props(t, module.material)[0] for t in Tn])
    r_s = np.array([props(t, module.material)[1] for t in Tn])
    k_s = np.array([props(t, module.material)[2] for t in Tn])
    Voc = N * np.sum(a_s * (T[:-1] - T[1:]))
    R = N * np.sum(2 * r_s * h / A) * module.r_factor
    P = I * Voc - I ** 2 * R                       # = I^2 R at matched load
    q_cond_hot = 2 * A * k_s[0] * (T[0] - T[1]) / h * module.k_factor
    Qh = N * (a_s[0] * I * Th) + N * q_cond_hot
    return P, Qh, P / Qh

for mat, Th, Tc in [("bi2te3", 500., 300.), ("bi2te3", 450., 310.), ("pbte", 800., 500.)]:
    mod = TEGModule(material=mat, leg_area=2e-3 * 2e-3, leg_len=2e-3) if mat == "pbte" else TEGModule()
    op = mod.operate(Th, Tc, 1.0)
    P, Qh, eta = seg_module(mod, Th, Tc)
    print(f"{mat} {Th:.0f}/{Tc:.0f} K: mean-T  P={op['P']:7.3f} W  eta={op['eta']*100:5.2f} % | "
          f"segmented P={P:7.3f} W  eta={eta*100:5.2f} % | dP {(P/op['P']-1)*100:+.1f} %, deta {(eta-op['eta'])*100:+.2f} pp")
