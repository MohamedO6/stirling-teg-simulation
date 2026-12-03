import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

fig = plt.figure(figsize=(11, 3.6))
# (a) schematic
ax = fig.add_axes([0.01, 0.03, 0.40, 0.94]); ax.axis("off")
def box(x, y, w, h, t, fc="#eef2f7"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008",
                                fc=fc, ec="#33506e", lw=1.1))
    ax.text(x + w/2, y + h/2, t, ha="center", va="center", fontsize=7.2)
def arr(x1, y1, x2, y2, t=""):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->",
                                 mutation_scale=9, color="#33506e", lw=1.1))
    if t: ax.text((x1+x2)/2, (y1+y2)/2 + 0.035, t, ha="center", fontsize=6.5)
box(0.02, 0.62, 0.20, 0.16, "Source stream\n1100 K, C=150 W/K")
box(0.30, 0.62, 0.20, 0.16, "Heater HX\nUA = 300 W/K")
box(0.58, 0.62, 0.24, 0.16, "Stirling engine\n(GPU-3 geometry)")
box(0.30, 0.30, 0.20, 0.16, "Config A: TEG\nbottoming (PbTe+Bi$_2$Te$_3$)")
box(0.58, 0.30, 0.24, 0.16, "Stack\nexit $T_{stack}$")
box(0.58, 0.02, 0.24, 0.13, "Cold-side HX (shared)\nUA$_C$ -> ambient")
box(0.30, 0.02, 0.20, 0.13, "Config B: TEG array\nin rejection path")
arr(0.22, 0.70, 0.30, 0.70); arr(0.50, 0.70, 0.58, 0.70)
arr(0.70, 0.62, 0.70, 0.46, "exhaust"); arr(0.58, 0.38, 0.50, 0.38)
arr(0.41, 0.62, 0.41, 0.46, ""); arr(0.70, 0.30, 0.70, 0.15, "$Q_k$")
arr(0.50, 0.085, 0.58, 0.085, "")
ax.text(0.41, 0.52, "heater exit", ha="center", fontsize=6.5)
ax.set_xlim(0, 1); ax.set_ylim(0, 0.85); ax.set_title("(a) System schematic", fontsize=9)
# (b) reference configs
ax2 = fig.add_axes([0.47, 0.18, 0.20, 0.68])
names = ["BASE", "A", "B\n(N=800)", "A+B"]
vals = [5.81, 11.50, 5.43, 11.19]
ax2.bar(names, vals, color=["#7a7a7a", "#2e7d32", "#c62828", "#33506e"])
for i, v in enumerate(vals): ax2.text(i, v + 0.25, f"{v:.2f}", ha="center", fontsize=8)
ax2.set_ylabel("total power (kW)"); ax2.set_title("(b) Reference scenario", fontsize=9); ax2.grid(axis="y", alpha=.3)
# (c) regime map
ax3 = fig.add_axes([0.74, 0.18, 0.24, 0.68])
scen = ["water\n300 K", "air mild\n305 K", "air hot\n315 K"]
g = np.array([[-1034, -610, -381], [-981, -579, -362], [-913, -537, -336]])
x = np.arange(3); w = 0.27
for j, N in enumerate((200, 400, 800)):
    ax3.bar(x + (j - 1) * w, g[:, j], w, label=f"N={N}")
ax3.axhline(0, color="k", lw=0.8)
ax3.set_xticks(x); ax3.set_xticklabels(scen, fontsize=7.5)
ax3.set_ylabel("config B net gain (W)"); ax3.set_title("(c) Regime map, fair cooling", fontsize=9)
ax3.legend(fontsize=7); ax3.grid(axis="y", alpha=.3)
plt.savefig("step4_v2.png", dpi=140, bbox_inches="tight")
print("saved step4_v2.png")
