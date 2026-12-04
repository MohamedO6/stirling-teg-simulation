import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import system as S

base = S.engine_point(977.0, 310.0)
T_e1 = 1100.0 - base["Q_h"] / 45.0
P_A, n_A, _ = S.exhaust_bottoming(T_e1, 45.0, 430.0)
Ns = (80, 200, 400, 800)
b_curve = [S.config_B(977.0, 4.13e6, S.F_HZ, 300.0, dT_int=6.0, N_mod=n) for n in Ns]
b400 = b_curve[2]
P_Ab, _, _ = S.exhaust_bottoming(1100.0 - b400["engine"]["Q_h"] / 45.0, 45.0, 430.0)

fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.3), dpi=150)
ax = axes[0]
labels = ["BASE", "A", "B (N=400)", "A+B"]
eng = [base["W_net"], base["W_net"], b400["engine"]["W_net"], b400["engine"]["W_net"]]
tegA = [0, P_A, 0, P_Ab]
tegB = [0, 0, b400["P_teg"], b400["P_teg"]]
ax.bar(labels, np.array(eng) / 1000, color="#1a5276", label="Engine net")
ax.bar(labels, np.array(tegA) / 1000, bottom=np.array(eng) / 1000, color="#e67e22", label="TEG-A (exhaust)")
ax.bar(labels, np.array(tegB) / 1000, bottom=(np.array(eng) + np.array(tegA)) / 1000, color="#27ae60", label="TEG-B (cold-end)")
ax.set_ylabel("Power (kW)"); ax.set_title("Reference scenario: 1100 K exhaust, sink 300 K")
ax.legend(fontsize=7.5); ax.grid(alpha=0.3, axis="y")

ax = axes[1]
ax.plot(Ns, [(b["W_tot"] - base["W_net"]) for b in b_curve], "o-", color="#c0392b")
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("Cold-end TEG modules (N)"); ax.set_ylabel("Config B net gain (W)")
ax.set_title("B trade-off: more area, less $\\Delta T$\n(water-cooled sink: always negative)")
ax.grid(alpha=0.3)

ax = axes[2]
approaches = (10.0, 25.0, 40.0, 55.0)
G = np.zeros((len(approaches), 3))
for i, appr in enumerate(approaches):
    bb = S.engine_point(977.0, 300.0 + appr, fast=True)
    for j, n in enumerate((200, 400, 800)):
        b = S.config_B(977.0, 4.13e6, S.F_HZ, 300.0, dT_int=4.0, N_mod=n, fast=True)
        G[i, j] = b["W_tot"] - bb["W_net"]
im = ax.imshow(G, cmap="RdYlGn", aspect="auto", vmin=-1000, vmax=1000)
ax.set_xticks(range(3), ["200", "400", "800"]); ax.set_yticks(range(4), ["10 K", "25 K", "40 K", "55 K"])
ax.set_xlabel("Modules"); ax.set_ylabel("Baseline cooler approach")
ax.set_title("B regime map: net gain (W)\n(positive = hot-climate air cooling)")
for i in range(4):
    for j in range(3):
        ax.text(j, i, f"{G[i,j]:+.0f}", ha="center", va="center", fontsize=8)
fig.colorbar(im, ax=ax, shrink=0.85)
fig.tight_layout(); fig.savefig("step4_system.png")
print("saved step4_system.png")
print(f"BASE {base['W_net']:.0f} W | A +{P_A:.0f} W | B400 net {b400['W_tot']-base['W_net']:+.0f} W | A+B {(b400['W_tot']+P_Ab):.0f} W")
