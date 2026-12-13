#!/usr/bin/env python3
"""Figure 3 of the article: the tested walls, their measurement and their properties.

(a) Photograph of each unit, with its plan section drawn to scale below
    (thickness as sold, cores schematic).
(b) One test wall instrumented in the two-room chamber.
(c) Thermal transmittance against areal heat capacity, with the expanded
    uncertainty (k = 2) of each measured U, and the insulated benchmark.

The photographs are from the measurement campaign of the companion study
(Garcia Kerdan et al., Buildings 2026, 16(18):3731, CC BY 4.0).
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
from PIL import Image, ImageOps                # noqa: E402
import style_nat as S                          # noqa: E402

DST = os.path.normpath(os.path.join(HERE, "..", "figures"))
os.makedirs(DST, exist_ok=True)
A = os.path.join(HERE, "assets")

INS = "Insulated concrete"
UNITS = ["Concrete (ref.)", "Adobe-type block", "Volcanic stone (recinto)", "Tepetate ashlar",
         "SBC block (solid)", "SBC block (hollow)"]
PHOTO = {"Concrete (ref.)": "mat/concreto.jpg", "Adobe-type block": "mat/adobe.jpg",
         "Volcanic stone (recinto)": "mat/recinto.jpg", "Tepetate ashlar": "mat/tepetate.jpg",
         "SBC block (solid)": "mat/sbc_solid.jpg", "SBC block (hollow)": "mat/sbc_hollow.jpg"}
NAME = {"Concrete (ref.)": "Concrete (ref.)", "Adobe-type block": "Earth block",
        "Volcanic stone (recinto)": "Volcanic stone", "Tepetate ashlar": "Tepetate ashlar",
        "SBC block (solid)": "SBC solid", "SBC block (hollow)": "SBC hollow", INS: "Insulated concrete"}
COL = {"Concrete (ref.)": S.MATCOL["Concrete"], "Adobe-type block": S.MATCOL["Adobe"],
       "Volcanic stone (recinto)": S.MATCOL["Volcanic stone"], "Tepetate ashlar": S.MATCOL["Tepetate"],
       "SBC block (solid)": S.MATCOL["SBC solid"], "SBC block (hollow)": "#b9a26a", INS: "#3b5266"}
MARK = {"Concrete (ref.)": "s", "Adobe-type block": "o", "Volcanic stone (recinto)": "D",
        "Tepetate ashlar": "^", "SBC block (solid)": "v", "SBC block (hollow)": "P", INS: "h"}
HOLLOW = {"Adobe-type block": 2, "SBC block (hollow)": 2}   # number of cores (schematic)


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


def photo(path, aspect):
    im = ImageOps.exif_transpose(Image.open(os.path.join(A, path))).convert("RGB")
    w = 900
    return ImageOps.fit(im, (w, round(w / aspect)), Image.LANCZOS, centering=(0.5, 0.5))


def section(ax, m, t, L=0.40):
    """Plan section: length along x, thickness along y, to a common scale."""
    ax.add_patch(Rectangle((0, 0), L, t, fc=COL[m], ec=S.INK, lw=0.6))
    if m in HOLLOW:
        n, sh, web = HOLLOW[m], (0.028 if t < 0.14 else 0.032), 0.035
        cl = (L - (n + 1) * web) / n
        for i in range(n):
            ax.add_patch(Rectangle((web + i * (cl + web), sh), cl, t - 2 * sh, fc="white", ec=S.INK, lw=0.5))
    ax.set_xlim(-0.01, L + 0.01); ax.set_ylim(-0.01, 0.21); ax.set_aspect("equal", anchor="C")
    ax.axis("off")


def make():
    S.apply()
    P = props()
    fig = plt.figure(figsize=(7.2, 5.3))
    outer = fig.add_gridspec(2, 1, height_ratios=[1.42, 2.6], hspace=0.30)
    gs = outer[0].subgridspec(2, 6, height_ratios=[0.80, 0.56], hspace=0.10, wspace=0.08)

    # ---------- (a) photographs and to-scale plan sections ----------
    for j, m in enumerate(UNITS):
        ap = fig.add_subplot(gs[0, j])
        ap.imshow(photo(PHOTO[m], 4 / 3)); ap.set_xticks([]); ap.set_yticks([])
        for s_ in ap.spines.values():
            s_.set_edgecolor("#b9b9b9"); s_.set_linewidth(0.6)
        ap.set_title(NAME[m], fontsize=9, pad=3, loc="center")
        if j == 0:
            S.panel(ap, "a", x=-0.06, y=1.10)
        asec = fig.add_subplot(gs[1, j])
        section(asec, m, P[m]["t"])
        asec.text(0.20, -0.02, f"{round(P[m]['t'] * 1000):d} mm", ha="center", va="top", fontsize=8, color=S.MUT)

    # ---------- (b) instrumented test wall in the chamber ----------
    gb = outer[1].subgridspec(1, 2, width_ratios=[1.0, 2.35], wspace=0.30)
    ab = fig.add_subplot(gb[0, 0])
    im = photo("04_muro_instrumentado_tabique.jpg", 0.75)
    ab.imshow(im); ab.set_xticks([]); ab.set_yticks([]); ab.set_anchor("N")
    for s_ in ab.spines.values():
        s_.set_edgecolor("#b9b9b9"); s_.set_linewidth(0.6)
    W, H = im.size
    # positions of the two heat-flux plates in the photograph (fractions of width, height)
    plates = [(0.263, 0.312), (0.408, 0.640)]
    box = dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.92)
    for px, py in plates:
        ab.annotate("", xy=(px * W + 0.035 * W, py * H), xytext=(0.80 * W, 0.47 * H),
                    arrowprops=dict(arrowstyle="-", lw=0.7, color="white", shrinkA=0, shrinkB=0))
    ab.text(0.80 * W, 0.47 * H, "heat-flux\nplates", ha="center", va="center", fontsize=8, bbox=box,
            linespacing=0.95)
    ab.text(0.5 * W, 0.965 * H, "test wall, ~1 m²", ha="center", va="bottom", fontsize=8, bbox=box)
    S.panel(ab, "b", x=-0.06, y=1.02)

    # ---------- (c) transmittance against areal heat capacity ----------
    ac = fig.add_subplot(gb[0, 1])
    off = {"Concrete (ref.)": (-16, -9, "right"), "Adobe-type block": (9, 0, "left"),
           "Volcanic stone (recinto)": (9, 0, "left"), "Tepetate ashlar": (-10, 9, "right"),
           "SBC block (solid)": (10, -8, "left"), "SBC block (hollow)": (-22, 12, "right"),
           INS: (9, 0, "left")}
    for m in UNITS + [INS]:
        p = P[m]; filled = m != INS
        ac.errorbar(p["kappa"], p["U"], yerr=2 * p["u"] * p["U"], fmt="none", ecolor=COL[m], elinewidth=0.9,
                    capsize=2.2, zorder=2)
        ac.scatter(p["kappa"], p["U"], s=34, marker=MARK[m], color=COL[m] if filled else "white",
                   edgecolor=S.INK if filled else COL[m], lw=0.6 if filled else 1.3, zorder=3)
        dx, dy, ha = off[m]
        lab = "Insulated concrete\n(calculated)" if m == INS else NAME[m]
        ac.annotate(lab, xy=(p["kappa"], p["U"]), xytext=(dx, dy), textcoords="offset points", ha=ha,
                    va="center", fontsize=8, linespacing=0.95,
                    arrowprops=dict(arrowstyle="-", lw=0.4, color=S.MUT, shrinkA=0, shrinkB=3.5))
    ac.set_xlabel(r"Areal heat capacity $\kappa$ (kJ m$^{-2}$ K$^{-1}$)")
    ac.set_ylabel(r"Thermal transmittance $U$ (W m$^{-2}$ K$^{-1}$)")
    ac.set_xlim(50, 320); ac.set_ylim(0.6, 3.15)
    S.despine(ac)
    ac.set_title("Tepetate pairs the lowest uninsulated U\nwith the most thermal mass", loc="left", fontsize=9, pad=4)
    S.panel(ac, "c", x=-0.14, y=1.02)
    return fig


if __name__ == "__main__":
    f = make()
    for d in (HERE, DST):
        f.savefig(os.path.join(d, "nat_walls.png"), dpi=400, bbox_inches="tight")
    print("saved nat_walls.png")
