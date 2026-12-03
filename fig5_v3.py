import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 3.8))
# (a) verified A+B front: union of candidates, all FULL fidelity, bottoming v3
W = [12.88, 12.25, 12.16]; E = [12.26, 13.3, 13.9]
a1.plot(W, E, "o-", color="#33506e", ms=8)
a1.annotate("max power\n12.88 kW", (12.88, 12.26), textcoords="offset points", xytext=(-64, 10), fontsize=8)
a1.annotate("12.25 kW", (12.25, 13.3), textcoords="offset points", xytext=(-16, 8), fontsize=8)
a1.annotate("max $\\eta_{ext}$\n13.9 %", (12.16, 13.9), textcoords="offset points", xytext=(8, 2), fontsize=8)
a1.set_xlabel("total power (kW)"); a1.set_ylabel("$\\eta_{ext}$ (%)")
a1.set_title("(a) Verified A+B Pareto front (full fidelity)", fontsize=9); a1.grid(alpha=.3)
# (b) Sobol, 99%-feasible tight box
names = ["$N_B$", "$p_{mean}$", "$T_{stack}$", "$f$", "$T_h$", "$\\Delta T_{int}$"]
S1 = [0.40, 0.38, 0.06, 0.03, 0.01, 0.00]; S1e = [0.11, 0.10, 0.03, 0.03, 0.01, 0.01]
ST = [0.49, 0.45, 0.06, 0.06, 0.01, 0.01]
x = np.arange(len(names)); w = 0.38
a2.bar(x - w/2, S1, w, yerr=S1e, capsize=3, label="S1", color="#33506e")
a2.bar(x + w/2, ST, w, label="ST", color="#7aa5c4")
a2.set_xticks(x); a2.set_xticklabels(names)
a2.set_ylabel("Sobol index"); a2.set_title("(b) Sensitivity of A+B power (99%-feasible box)", fontsize=9)
a2.legend(fontsize=8); a2.grid(axis="y", alpha=.3)
plt.tight_layout(); plt.savefig("step5_v3.png", dpi=140, bbox_inches="tight")
print("saved step5_v3.png (3-point front, tight-box Sobol)")
