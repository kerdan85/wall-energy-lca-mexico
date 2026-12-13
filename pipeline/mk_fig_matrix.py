#!/usr/bin/env python3
"""Alternative Figure 12: decision matrix of carbon and cost verdicts by wall, city and dwelling position.
Run in Spyder: runfile('mk_fig_matrix.py')"""
import os, json, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch
import style_nat as S; S.apply()
HERE = os.path.dirname(os.path.abspath(__file__)); FX = 19.0
R = json.load(open(os.path.join(HERE, "robust_results.json"))); V = json.load(open(os.path.join(HERE, "variants_results.json")))
INS = "Concrete + EPS (insulated)"; CC = "SBC block (solid, city-cast)"
WALLS = ["Adobe-type block", "Tepetate ashlar", INS, CC, "SBC block (solid)", "SBC block (hollow)", "Volcanic stone (recinto)"]
NAME = {"Adobe-type block": "Earth block", "Tepetate ashlar": "Tepetate ashlar", INS: "Insulated concrete", CC: "SBC block (city-cast)",
        "SBC block (solid)": "SBC block (solid)", "SBC block (hollow)": "SBC block (hollow)", "Volcanic stone (recinto)": "Volcanic stone"}
CLIM = ["CDMX", "Warm-subhumid", "Hot-arid"]; CN = {"CDMX": "Mexico City", "Warm-subhumid": "Mérida", "Hot-arid": "Hermosillo"}
COLS = [(c, v) for c in CLIM for v in ("det", "mid")]
WIN, COST, NONE = "#6f8f7f", "#d9c08a", "#b9a7a0"   # win-win, abatement at a cost, no carbon benefit
fig, ax = plt.subplots(figsize=(7.4, 3.9))
for j, (c, v) in enumerate(COLS):
    for i, m in enumerate(WALLS):
        d = V["dwelling"][v][c][m]; t = d["dCO2"]; usd = d["dC"] / FX
        col = NONE if t <= 0.25 else (WIN if usd < 0 else COST)
        robust = (R["MC"][c][m]["pco2"] >= 0.9 or R["MC"][c][m]["pco2"] <= 0.1) if v == "det" else None
        x0, y0 = j + 0.04 + 0.3 * (j // 2), len(WALLS) - 1 - i + 0.06
        ax.add_patch(Rectangle((x0, y0), 0.92, 0.88, fc=col, ec="white", lw=0,
                               alpha=1.0 if (robust is None or robust) else 0.55, hatch=None if (robust is None or robust) else "////"))
        ax.text(x0 + 0.46, y0 + 0.58, (f"{t:+.1f} t" if abs(t) < 1 else f"{t:+.0f} t"), ha="center", va="center", fontsize=7.0, color=S.INK, fontweight="bold")
        ax.text(x0 + 0.46, y0 + 0.27, f"{usd/1000:+.1f}k USD", ha="center", va="center", fontsize=6.0, color=S.INK)
ax.set_xlim(0, len(COLS) + 0.65); ax.set_ylim(0, len(WALLS) + 0.9)
ax.set_yticks([len(WALLS) - 1 - i + 0.5 for i in range(len(WALLS))]); ax.set_yticklabels([NAME[m] for m in WALLS], fontsize=7.4)
ax.set_xticks([j + 0.5 + 0.3 * (j // 2) for j in range(len(COLS))]); ax.set_xticklabels(["Detached", "Mid-terrace"] * 3, fontsize=7)
ax.xaxis.tick_top(); ax.tick_params(length=0)
for k, c in enumerate(CLIM): ax.text(2 * k + 1.0 + 0.3 * k, len(WALLS) + 0.62, CN[c], ha="center", va="center", fontsize=8.5)
for sp in ax.spines.values(): sp.set_visible(False)
H = [Patch(fc=WIN, label="Less carbon, saves money"), Patch(fc=COST, label="Less carbon, costs more"), Patch(fc=NONE, label="No carbon benefit"),
     Patch(fc="white", ec="#888888", hatch="////", label="Sign not robust (detached, 0.1 < P < 0.9)")]
fig.legend(handles=H, loc="lower center", ncol=4, fontsize=6.6, frameon=False, bbox_to_anchor=(0.55, -0.005), handlelength=1.4)
plt.tight_layout(rect=(0, 0.07, 1, 0.97)); plt.savefig(os.path.join(HERE, "nat_matrix.png")); plt.close()
print("matrix saved")
