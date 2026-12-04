"""Segmented-leg TEG solver, rewritten in review round 8 (sections 2 and 5).

Formulation (couple level, properties used consistently):
- Property tables: alpha is the COUPLE Seebeck coefficient [V/K]; rho and k
  are PER-LEG values (teg.TEGModule.rk multiplies rho and k by 2 legs).
- Both legs share one temperature profile T(x) (symmetric split
  alpha_p = +alpha_c/2, alpha_n = -alpha_c/2 -- stated assumption).
- Per-leg energy equation (x: hot -> cold, J = I/A):
      d/dx( k dT/dx ) + rho J^2 - tau J dT/dx = 0,  tau = T d(alpha_c/2)/dT
  solved as a boundary-value problem (finite volumes, Thomas algorithm,
  Picard iteration on properties and on the operating current).
- Hot/cold heat fluxes are computed INDEPENDENTLY from the face gradients
  and junction Peltier terms; the balance residual Qh - Qc - P is reported
  (it is a numerical-error measure for the ideal device).
- Mesh study and explicit convergence flags are built in.
"""
import numpy as np
import teg
from teg import TEGModule, props


def _thomas(a, b, c, d):
    n = len(d)
    cp = np.zeros(n); dp = np.zeros(n)
    cp[0] = c[0] / b[0]; dp[0] = d[0] / b[0]
    for i in range(1, n):
        m = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / m if i < n - 1 else 0.0
        dp[i] = (d[i] - a[i] * dp[i - 1]) / m
    x = np.zeros(n); x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def _dalphadT(T, material):
    h = 2.0
    return (props(T + h, material)[0] - props(T - h, material)[0]) / (2 * h)


def seg_solve(module, Th, Tc, load_ratio=1.0, M=80, tol=1e-10, max_iter=500):
    """Returns dict: P, Qh, Qc (module W), eta, balance_W, rel_balance,
    converged, iterations, I, Voc, R. Raises on nonphysical input."""
    if not (Th > Tc > 0):
        raise ValueError(f"nonphysical junction temperatures {Th}/{Tc}")
    N, A, L = module.N, module.A, module.L
    mat = module.material
    h = L / M
    T = np.linspace(Th, Tc, M + 1)
    I = module.operate(Th, Tc, load_ratio)["I"]      # mean-T model as seed
    converged, it = False, 0
    for it in range(1, max_iter + 1):
        J = I / A
        Tm = 0.5 * (T[:-1] + T[1:])
        a_c = np.array([props(t, mat)[0] for t in Tm])
        rho = np.array([props(t, mat)[1] for t in Tm])
        k_s = np.array([props(t, mat)[2] for t in Tm])
        tau = np.array([t * _dalphadT(t, mat) / 2.0 for t in Tm])   # per leg
        # face conductivities (harmonic-style at nodes from slice values)
        kf = np.empty(M + 1); kf[1:M] = 0.5 * (k_s[:-1] + k_s[1:])
        kf[0], kf[M] = k_s[0], k_s[-1]
        # assemble for interior nodes 1..M-1 (slice index j = i-1/2 left, i+1/2 right)
        n = M - 1
        aa = np.zeros(n); bb = np.zeros(n); cc = np.zeros(n); dd = np.zeros(n)
        for i in range(1, M):
            kl, kr = kf[i - 1], kf[i]           # ~k at faces i-1/2, i+1/2 via node faces
            kl, kr = k_s[i - 1], k_s[i]
            Ti = T[i]
            rho_i = 0.5 * (rho[i - 1] + rho[i])
            tau_i = 0.5 * (tau[i - 1] + tau[i])
            # d/dx(k dT/dx) ~ (kr(T_{i+1}-T_i) - kl(T_i-T_{i-1}))/h^2
            # Thomson: -tau J (T_{i+1}-T_{i-1})/(2h); Joule: +rho J^2
            aa[i - 1] = -(kl / h ** 2 + tau_i * J / (2 * h))
            cc[i - 1] = -(kr / h ** 2 - tau_i * J / (2 * h))
            bb[i - 1] = (kl + kr) / h ** 2
            dd[i - 1] = rho_i * J ** 2
        dd[0] += (k_s[0] / h ** 2 + tau[0] * J / (2 * h)) * Th * 0 + (k_s[0] / h ** 2) * Th + (tau[0] * J / (2 * h)) * Th
        # NOTE: boundary contributions: node 1 sees T_0 = Th through aa term:
        dd[0] = rho[0] * J ** 2 - aa[0] * Th
        dd[-1] = rho[-1] * J ** 2 - cc[-1] * Tc
        Tn = np.empty(M + 1); Tn[0], Tn[M] = Th, Tc
        Tn[1:M] = _thomas(aa, bb, cc, dd)
        # electrical state from the new profile
        Voc_c = np.sum(a_c * (Tn[:-1] - Tn[1:]))
        R_c = np.sum(2 * rho * h / A)
        R_mod = N * R_c * module.r_factor
        Voc = N * Voc_c
        I_new = Voc / (R_mod * (1 + load_ratio))
        dT = np.max(np.abs(Tn - T)); T = Tn
        dI = abs(I_new - I); I = I_new
        if dT < tol and dI < 1e-12:
            converged = True
            break
    Tm = 0.5 * (T[:-1] + T[1:])
    a_c = np.array([props(t, mat)[0] for t in Tm])
    rho = np.array([props(t, mat)[1] for t in Tm])
    k_s = np.array([props(t, mat)[2] for t in Tm])
    Voc_c = np.sum(a_c * (T[:-1] - T[1:]))
    R_c = np.sum(2 * rho * h / A)
    R_mod = N * R_c * module.r_factor
    Voc = N * Voc_c
    P = I ** 2 * R_mod * load_ratio
    a_h = props(Th, mat)[0]; a_cl = props(Tc, mat)[0]
    k_h = props(Th, mat)[2]; k_cl = props(Tc, mat)[2]
    # independent face fluxes, per couple (Peltier + conduction into leg pair)
    Qh_c = a_h * I * Th + 2 * k_h * A * (T[0] - T[1]) / h * module.k_factor
    Qc_c = a_cl * I * Tc + 2 * k_cl * A * (T[M - 1] - T[M]) / h * module.k_factor
    Qh, Qc = N * Qh_c, N * Qc_c
    bal = Qh - Qc - P
    eta = P / Qh
    eta_carnot = 1 - Tc / Th
    return dict(P=P, Qh=Qh, Qc=Qc, eta=eta, balance_W=bal,
                rel_balance=bal / Qh if Qh else np.nan,
                converged=converged, iterations=it, I=I, Voc=Voc, R=R_mod,
                eta_carnot=eta_carnot, eta_below_carnot=bool(eta < eta_carnot))


def seg_module(module, Th, Tc, load_ratio=1.0, M=80):
    """Backward-compatible wrapper: returns (P, Qh, eta)."""
    r = seg_solve(module, Th, Tc, load_ratio, M=M)
    return r["P"], r["Qh"], r["eta"]


if __name__ == "__main__":
    print("=== mesh study + balance, ideal device (factors 1.0) ===")
    for mat, Th, Tc, kw in [("bi2te3", 500., 300., {}),
                            ("bi2te3", 450., 310., {}),
                            ("pbte", 800., 500., dict(leg_area=2e-3 * 2e-3, leg_len=2e-3))]:
        mod = TEGModule(material=mat, r_factor=1.0, k_factor=1.0, **kw)
        op = mod.operate(Th, Tc, 1.0)
        for M in (20, 40, 80, 160):
            r = seg_solve(mod, Th, Tc, 1.0, M=M)
            print(f"  {mat} {Th:.0f}/{Tc:.0f} M={M:3d}: P={r['P']:.4f} W eta={r['eta']*100:.3f} % "
                  f"balance={r['balance_W']:+.2e} W ({r['rel_balance']:+.1e}) conv={r['converged']} "
                  f"eta<Carnot={r['eta_below_carnot']}")
        print(f"    mean-T model: P={op['P']:.4f} W eta={op['eta']*100:.3f} %  "
              f"-> segmented/mean-T dP {(r['P']/op['P']-1)*100:+.2f} %")
    print("=== standard module (r=1.15, k=1.05) ===")
    mod = TEGModule()
    r = seg_solve(mod, 500., 300., 1.0, M=80)
    print(f"  P={r['P']:.4f} W eta={r['eta']*100:.3f} % balance={r['balance_W']:+.2e} W "
          f"({r['rel_balance']:+.1e}) conv={r['converged']}")
