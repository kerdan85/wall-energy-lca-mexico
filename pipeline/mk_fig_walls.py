#!/usr/bin/env python3
"""Figure 3 of the article: the six tested walls and the insulated benchmark.

(a) Plan sections drawn to scale (thickness as sold, cores schematic).
(b) Thermal transmittance against areal heat capacity, with the expanded
    uncertainty (k = 2) of each measured U.

Inputs are read from the simulation scripts, so the figure always matches the
model: WALLS (U, thickness, density, specific heat) from energyplus/run_ep_all.py,
the EPS and base-coat layers of the benchmark from energyplus/run_extensions.py and
the relative standard uncertainty of each measured U from robust_results.json.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "energyplus"))
from run_ep_all import WALLS, RSUM            # noqa: E402
from run_extensions import EPS, RENDER        # noqa: E402
import matplotlib.pyplot as plt                # noqa: E402
from matplotlib.patches import Rectangle       # noqa: E402
import style_nat as S                          # noqa: E402

DST = os.path.normpath(os.path.join(HERE, "..", "figures"))
os.makedirs(DST, exist_ok=True)

INS = "Insulated concrete"
NAME = {"Concrete (ref.)": "Concrete\n(ref.)", "Adobe-type block": "Earth\nblock",
        "Volcanic stone (recinto)": "Volcanic\nstone", "Tepetate ashlar": "Tepetate\nashlar",
        "SBC block (solid)": "SBC\nsolid", "SBC block (hollow)": "SBC\nhollow", INS: "Insulated\nconcrete"}
COL = {"Concrete (ref.)": S.MATCOL["Concrete"], "Adobe-type block": S.MATCOL["Adobe"],
       "Volcanic stone (recinto)": S.MATCOL["Volcanic stone"], "Tepetate ashlar": S.MATCOL["Tepetate"],
       "SBC block (solid)": S.MATCOL["SBC solid"], "SBC block (hollow)": "#b9a26a", INS: "#3b5266"}
MARK = {"Concrete (ref.)": "s", "Adobe-type block": "o", "Volcanic stone (recinto)": "D",
        "Tepetate ashlar": "^", "SBC block (solid)": "v", "SBC block (hollow)": "P", INS: "h"}
HOLLOW = {"Adobe-type block": 2, "SBC block (hollow)": 2}   # number of cores (schematic)
ORDER = ["Concrete (ref.)", "Adobe-type block", "Volcanic stone (recinto)", "Tepetate ashlar",
         "SBC block (solid)", "SBC block (hollow)", INS]


def props():
    unc = json.load(open(os.path.join(HERE, "robust_results.json")))
    P = {}
    for m, (Um, Ut, t, rho, cp, a) in WALLS.items():
        P[m] = dict(U=Um, t=t, kappa=t * rho * cp / 1000.0, u=unc["U_UNC"][m])
    c = P["Concrete (ref.)"]
    k_core = c["t"] / (1.0 / c["U"] - RSUM)
    r = RSUM + c["t"] / k_core + EPS[0] / EPS[1] + RENDER[0] / RENDER[1]
    kap = c["kappa"] + sum(l[0] * l[2] * l[3] / 1000.0 for l in (EPS, RENDER))
    P[INS] = dict(U=1.0 / r, t=c["t"] + EPS[0] + RENDER[0], kappa=kap, u=unc["U_UNC_INS"])
    return P


def make():
    S.apply()
    P = props()
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 5.0), gridspec_kw=dict(height_ratios=[1, 1.45], hspace=0.32))

    # ---------- (a) plan sections to scale ----------
    L, gap, x = 0.40, 0.30, 0.0
    for m in ORDER:
        t = P[m]["t"]; col = COL[m]
        core_t = P["Concrete (ref.)"]["t"] if m == INS else t
        a.add_patch(Rectangle((x, 0), core_t, L, fc=col if m != INS else COL["Concrete (ref.)"], ec=S.INK, lw=0.6))
        if m in HOLLOW:
            n, sh, web = HOLLOW[m], 0.028 if t < 0.14 else 0.032, 0.035
            cl = (L - (n + 1) * web) / n
            for i in range(n):
                a.add_patch(Rectangle((x + sh, web + i * (cl + web)), t - 2 * sh, cl, fc="white", ec=S.INK, lw=0.5))
        if m == INS:
            a.add_patch(Rectangle((x + core_t, 0), EPS[0], L, fc="#e8eef4", ec=S.INK, lw=0.6, hatch="....", ))
            a.add_patch(Rectangle((x + core_t + EPS[0], 0), RENDER[0], L, fc=COL[INS], ec=S.INK, lw=0.4))
            a.annotate("EPS", xy=(x + core_t + EPS[0] / 2, L * 0.80), xytext=(x + t + 0.035, L * 0.80),
                       fontsize=8, va="center", ha="left", color=S.INK,
                       arrowprops=dict(arrowstyle="-", lw=0.5, color=S.INK))
        a.text(x + t / 2, -0.035, NAME[m], ha="center", va="top", fontsize=9, linespacing=0.95)
        a.text(x + t / 2, L + 0.02, f"{round(t * 1000):d} mm", ha="center", va="bottom", fontsize=8, color=S.MUT)
        x += t + gap
    a.plot([x - gap - 0.10, x - gap], [-0.215, -0.215], color=S.INK, lw=1.2, solid_capstyle="butt")
    a.text(x - gap - 0.05, -0.23, "100 mm", ha="center", va="top", fontsize=8, color=S.MUT)
    a.set_xlim(-0.06, x - gap + 0.12); a.set_ylim(-0.27, L + 0.07); a.set_aspect("equal")
    a.axis("off")
    a.set_title("Walls as sold, in plan section, to scale", loc="left", fontsize=9, pad=4)
    S.panel(a, "a", x=-0.03, y=1.0)

    # ---------- (b) transmittance against areal heat capacity ----------
    off = {"Concrete (ref.)": (-16, -9, "right"), "Adobe-type block": (9, 0, "left"),
           "Volcanic stone (recinto)": (9, 0, "left"), "Tepetate ashlar": (-10, 8, "right"),
           "SBC block (solid)": (10, -8, "left"), "SBC block (hollow)": (-22, 12, "right"),
           INS: (9, 0, "left")}
    for m in ORDER:
        p = P[m]; filled = m != INS
        b.errorbar(p["kappa"], p["U"], yerr=2 * p["u"] * p["U"], fmt="none", ecolor=COL[m], elinewidth=0.9, capsize=2.2, zorder=2)
        b.scatter(p["kappa"], p["U"], s=34, marker=MARK[m], color=COL[m] if filled else "white",
                  edgecolor=S.INK if filled else COL[m], lw=0.6 if filled else 1.3, zorder=3)
        dx, dy, ha = off[m]
        lab = NAME[m].replace("\n", " ")
        if m == INS:
            lab = "Insulated concrete\n(calculated)"
        b.annotate(lab, xy=(p["kappa"], p["U"]), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center",
                   fontsize=8, linespacing=0.95,
                   arrowprops=dict(arrowstyle="-", lw=0.4, color=S.MUT, shrinkA=0, shrinkB=3.5))
    b.set_xlabel(r"Areal heat capacity $\kappa$ (kJ m$^{-2}$ K$^{-1}$)")
    b.set_ylabel(r"Thermal transmittance $U$ (W m$^{-2}$ K$^{-1}$)")
    b.set_xlim(65, 320); b.set_ylim(0.6, 3.15)
    S.despine(b)
    b.set_title("Tepetate pairs the lowest U of the uninsulated walls with the most thermal mass", loc="left", fontsize=9, pad=4)
    S.panel(b, "b", x=-0.105, y=1.0)
    return fig


if __name__ == "__main__":
    f = make()
    for d in (HERE, DST):
        f.savefig(os.path.join(d, "nat_walls.png"), dpi=400, bbox_inches="tight")
    print("saved nat_walls.png")
