"""V8 figures from the corrected pipeline (values traceable to system2.py,
losses.py, sobol3.py and ai_layer3_results.json runs of 2026-12-04)."""
import numpy as np, json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Fig 1 - validation ladder with brake-equivalent band
fig, ax = plt.subplots(figsize=(6.4, 3.4))
labels = ["Adiabatic\ncore", "Loss model\n(corrected)", "Experiment\n(brake)"]
vals = [7.68, 5.16, 3.96]
ax.bar(labels, vals, color=["#7aa6c2", "#2e6f9e", "#c25e7a"], width=0.55)
ax.fill_between([-0.4, 1.4], 3.56, 4.34, color="#2e6f9e", alpha=0.15)
ax.annotate("brake-equivalent band\n(drive eff. 0.69–0.84)", xy=(1, 4.34), xytext=(0.1, 6.4),
            fontsize=7.5, color="#2e6f9e")
for i, v in enumerate(vals):
    ax.text(i, v + 0.15, f"{v:.2f} kW", ha="center", fontsize=9)
ax.set_ylabel("Power (kW)"); ax.set_ylim(0, 8.6)
ax.set_title("GPU-3 benchmark: model ladder vs experiment (977/288 K, 4.13 MPa, 41.7 Hz)", fontsize=9)
fig.tight_layout(); fig.savefig("step2_ladder.png", dpi=200); plt.close(fig)

# Fig 2 - reference configurations + B regime map
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.4))
ax = axes[0]
cfgs = ["BASE", "A", "B (N=800)", "A+B"]
vals = [4.56, 10.26, 4.24, 10.00]
ax.bar(cfgs, vals, color=["#7aa6c2", "#3f9e4d", "#c25e7a", "#7a9e3f"], width=0.58)
for i, v in enumerate(vals):
    ax.text(i, v + 0.2, f"{v:.2f}", ha="center", fontsize=9)
ax.set_ylabel("Total power (kW)"); ax.set_ylim(0, 11.8)
ax.set_title("Reference point (water cooling): total power by configuration", fontsize=9)
ax = axes[1]
scen = ["Water\n300 K", "Air mild\n305 K", "Air hot\n315 K"]
g200 = [-886, -832, -770]; g400 = [-524, -490, -452]; g800 = [-327, -306, -282]
x = np.arange(3)
ax.bar(x - 0.22, g200, 0.22, label="N=200"); ax.bar(x, g400, 0.22, label="N=400")
ax.bar(x + 0.22, g800, 0.22, label="N=800")
ax.axhline(0, color="k", lw=0.8); ax.set_xticks(x); ax.set_xticklabels(scen, fontsize=8)
ax.set_ylabel("Config B net gain (W)"); ax.legend(fontsize=8)
ax.set_title("Config B net gain vs BASE, same cooling (all negative)", fontsize=9)
fig.tight_layout(); fig.savefig("step4_v2.png", dpi=200); plt.close(fig)

# Fig 3 - Pareto front + Sobol (needs ai_layer3_results.json)
try:
    R = json.load(open("ai_layer3_results.json"))
    front = R["front"]
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.4))
    ax = axes[0]
    W = [f[0] / 1000 for f in front]; E = [f[1] * 100 for f in front]
    ax.plot(W, E, "o-", color="#2e6f9e")
    for w, e in zip(W, E):
        ax.annotate(f"{w:.2f} kW", (w, e), textcoords="offset points", xytext=(4, 4), fontsize=8)
    ax.set_xlabel("Total power, A+B (kW)"); ax.set_ylabel("Extracted-heat efficiency (%)")
    ax.set_title("Verified Pareto front (full fidelity)", fontsize=9)
    ax = axes[1]
    names = ["p", "NB", "f", "Ts", "Th", "dT"]
    S1 = [0.53, 0.23, 0.10, 0.08, 0.00, 0.00]; ST = [0.56, 0.27, 0.12, 0.09, 0.00, 0.00]
    x = np.arange(len(names))
    ax.bar(x - 0.18, S1, 0.36, label="S1"); ax.bar(x + 0.18, ST, 0.36, label="ST")
    ax.set_xticks(x); ax.set_xticklabels(names); ax.legend(fontsize=8)
    ax.set_title("Sobol indices, W(A+B), tight box", fontsize=9)
    fig.tight_layout(); fig.savefig("step5_v3.png", dpi=200); plt.close(fig)
    print("fig3 done")
except FileNotFoundError:
    print("fig3 waiting on ai_layer3_results.json")
print("figs 1-2 done")
