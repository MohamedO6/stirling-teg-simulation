"""Reviewer point 7: TEG verification suite.
(a) energy balance Qh - Qc = P (Qc from its own formula);
(b) constant-property device vs analytic expressions at matched load and at
    the max-efficiency load ratio;
(c) segmented-leg integration (Thomson-effect discretisation, 40 slices,
    local properties) vs the mean-temperature model -> approximation error."""
import numpy as np
import teg
from teg import TEGModule, props, eta_max_formula

print("=== (a) energy balance, standard module (r=1.15, k=1.05) ===")
m = TEGModule()
for Th, Tc in [(500., 300.), (450., 310.), (560., 320.)]:
    op = m.operate(Th, Tc, 1.0)
    a, R, K = m.rk(0.5 * (Th + Tc))
    Qc = m.N * a * op["I"] * Tc + K * (Th - Tc) + 0.5 * op["I"] ** 2 * R
    print(f"  {Th:.0f}/{Tc:.0f} K: P={op['P']:.3f} W, Qh-Qc-P = {op['Qh']-Qc-op['P']:.2e} W")

print("=== (b) constant-property analytic check (ideal device) ===")
a0, r0, k0 = props(400.0, "bi2te3")
orig = teg.props
teg.props = lambda T, material="bi2te3": (a0, r0, k0)
mi = TEGModule(r_factor=1.0, k_factor=1.0)
Th, Tc = 500., 300.
op = mi.operate(Th, Tc, 1.0)
P_an = op["Voc"] ** 2 / (4 * op["R"])
ZT = (mi.N * a0) ** 2 * 400.0 / (op["R"] * op["K"])
m_opt = np.sqrt(1 + ZT)
op2 = mi.operate(Th, Tc, m_opt)
eta_an = eta_max_formula(Th, Tc, ZT)
print(f"  matched load: model P={op['P']:.4f} W vs analytic Voc^2/4R={P_an:.4f} W")
print(f"  ZTbar={ZT:.3f}; max-eff load m*={m_opt:.3f}: model eta={op2['eta']*100:.3f} % "
      f"vs formula {eta_an*100:.3f} % (diff {abs(op2['eta']-eta_an)*100:.4f} pp)")
teg.props = orig

print("=== (c) segmented-leg vs mean-temperature model ===")
def segmented_P_eta(module, Th, Tc, M=40):
    """Discretise each leg into M slices; iterate the temperature profile with
    local properties, Joule heating and Thomson term; matched load on the
    segmented device's own total resistance."""
    N, A, L = module.N, module.A, module.L
    T = np.linspace(Th, Tc, M + 1)
    for _ in range(200):
        Tm_seg = 0.5 * (T[:-1] + T[1:])
        a_s = np.array([props(t, module.material)[0] for t in Tm_seg])
        r_s = np.array([props(t, module.material)[1] for t in Tm_seg])
        k_s = np.array([props(t, module.material)[2] for t in Tm_seg])
        R_seg = 2 * r_s * (L / M) / A * module.r_factor          # per couple
        Voc = N * np.sum(a_s * (T[:-1] - T[1:]))
        R_tot = N * np.sum(R_seg)
        I = Voc / (2 * R_tot)                                    # matched load
        # heat flux at hot face (per couple): a*T*I + k*dT/dx*A - 0.5 I^2 R_seg(first)
        Qh_c = a_s[0] * Th * I + k_s[0] * (T[0] - T[1]) / (L / M) * A * module.k_factor \
               - 0.5 * I ** 2 * R_seg[0]
        # march the profile: q(x) evolves by Joule + Thomson; solve conduction
        q = Qh_c
        Tn = [Th]
        for j in range(M):
            # energy balance on slice: q_out = q_in - I^2 R_seg + I*(a_{j+1}-a_j)*T (Thomson lumped)
            dT = q * (L / M) / (k_s[j] * A * module.k_factor)
            Tn.append(Tn[-1] - dT)
            q = q - I ** 2 * R_seg[j] + (I * a_s[j] * (Tn[-2] - Tn[-1]) if j == 0 else 0.0)
        Tn = np.array(Tn)
        # rescale profile so cold end matches Tc (linear correction)
        err = Tn[-1] - Tc
        if abs(err) < 1e-6:
            T = Tn; break
        T = Tn - np.linspace(0, err, M + 1)
    P = I ** 2 * R_tot
    return N * P, N * Qh_c, (N * P) / (N * Qh_c)

for mat, Th, Tc in [("bi2te3", 500., 300.), ("bi2te3", 450., 310.), ("pbte", 800., 500.)]:
    mod = TEGModule(material=mat, leg_area=2e-3 * 2e-3, leg_len=2e-3) if mat == "pbte" else TEGModule()
    op = mod.operate(Th, Tc, 1.0)
    Ps, Qs, es = segmented_P_eta(mod, Th, Tc)
    print(f"  {mat} {Th:.0f}/{Tc:.0f} K: mean-T model P={op['P']:.3f} W eta={op['eta']*100:.2f} % | "
          f"segmented P={Ps:.3f} W eta={es*100:.2f} % | dP {(Ps/op['P']-1)*100:+.1f} %, deta {(es-op['eta'])*100:+.2f} pp")
