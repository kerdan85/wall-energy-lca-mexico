#!/usr/bin/env python3
"""Alternative Figure 12: net societal value of each wall, combining the net present cost saving and the avoided
carbon valued at 190 USD/t (social cost of carbon), for the detached and mid-terrace dwelling.
Run in Spyder: runfile('mk_fig_netvalue.py')"""
import os, json, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import style_nat as S; S.apply()
HERE = os.path.dirname(os.path.abspath(__file__)); FX = 19.0; SCC = 190.0
V = json.load(open(os.path.join(HERE, "variants_results.json")))
INS = "Concrete + EPS (insulated)"; CC = "SBC block (solid, city-cast)"
WALLS = [INS, "Tepetate ashlar", "Adobe-type block", CC, "SBC block (solid)", "SBC block (hollow)", "Volcanic stone (recinto)"]
NAME = {INS: "Insulated concrete", "Tepetate ashlar": "Tepetate ashlar", "Adobe-type block": "Earth block", CC: "SBC block (city-cast)",
        "SBC block (solid)": "SBC block (solid)", "SBC block (hollow)": "SBC block (hollow)", "Volcanic stone (recinto)": "Volcanic stone"}
CLIM = ["CDMX", "Warm-subhumid", "Hot-arid"]
CSAVE, CCARB = "#5f7f9a", "#6f8f7f"
fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.6), sharey=True)
y = np.arange(len(WALLS))[::-1]
for k, c in enumerate(CLIM):
    ax = axes[k]
    for yi, m in zip(y, WALLS):
        for v, dy, h, a in (("det", 0.17, 0.32, 1.0), ("mid", -0.19, 0.26, 0.45)):
            d = V["dwelling"][v][c][m]
            cost = -d["dC"] / FX / 1000; carb = SCC * d["dCO2"] / 1000; net = cost + carb
            pos = neg = 0.0
            for val, col in ((cost, CSAVE), (carb, CCARB)):
                left = pos if val >= 0 else neg
                ax.barh(yi + dy, val, left=left, height=h, color=col, alpha=a, lw=0, zorder=3)
                if val >= 0: pos += val
                else: neg += val
            ax.plot(net, yi + dy, marker="|", ms=7 if v == "det" else 5.5, mew=1.6, color=S.INK, zorder=4)
            if v == "det":
                ax.text(max(pos, net) + 0.6 if net >= 0 else min(neg, net) - 0.6, yi + dy, f"{net:+.1f}", fontsize=5.8,
                        va="center", ha="left" if net >= 0 else "right", color=S.INK)
    ax.axvline(0, color=S.INK, lw=0.6, zorder=2)
    ax.set_xlim(-24, 20); ax.xaxis.grid(True, color=S.GRID, lw=0.5, zorder=0)
    ax.set_yticks(y); ax.set_yticklabels([NAME[m] for m in WALLS], fontsize=7.2)
    ax.set_xlabel("Net societal value (k USD per dwelling)", fontsize=7.2)
    S.despine(ax); S.panel(ax, "abc"[k], x=-0.02, y=1.02)
    ax.text(0.5, 1.02, S.CLIMLAB[c].split(" (")[0], transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5)
H = [Patch(fc=CSAVE, label="Net present cost saving"), Patch(fc=CCARB, label="Avoided carbon at 190 USD t$^{-1}$"),
     Line2D([], [], marker="|", ls="none", ms=7, mew=1.6, color=S.INK, label="Net value"),
     Patch(fc="#999999", label="Detached (upper bar)"), Patch(fc="#999999", alpha=0.45, label="Mid-terrace (lower bar)")]
fig.legend(handles=H, loc="lower center", ncol=5, fontsize=6.4, frameon=False, bbox_to_anchor=(0.55, -0.005), handlelength=1.3, columnspacing=1.0)
plt.tight_layout(rect=(0, 0.07, 1, 1)); plt.savefig(os.path.join(HERE, "nat_netvalue.png")); plt.close()
print("net value saved")
