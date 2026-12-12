#!/usr/bin/env python3
"""Write the body rows of every numerical table of the article and its supplement (LaTeX) from
robust_results.json and variants_results.json, so that no table is typed by hand.

Spyder: open this file and press Run (F5) after run_all.py.  Output: ../tables/*.tex
Each file holds the rows between \\midrule and \\bottomrule of one table.
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "robust_results.json")))
V = json.load(open(os.path.join(HERE, "variants_results.json")))
OUT = os.path.normpath(os.path.join(HERE, "..", "tables")); os.makedirs(OUT, exist_ok=True)
FX = 19.0
CLIM = ["CDMX", "Warm-subhumid", "Hot-arid"]
CNAME = {"CDMX": "Mexico City", "Warm-subhumid": "M\\'erida", "Hot-arid": "Hermosillo"}
REF, INS, CC = "Concrete (ref.)", "Concrete + EPS (insulated)", "SBC block (solid, city-cast)"
NAME = {"Concrete (ref.)": "Concrete (ref.)", "Adobe-type block": "Earth block", "Volcanic stone (recinto)": "Volcanic stone",
        "Tepetate ashlar": "Tepetate ashlar", "SBC block (solid)": "SBC block (solid)", "SBC block (hollow)": "SBC block (hollow)",
        CC: "SBC block (solid, city-cast)", INS: "Insulated concrete (benchmark)"}
SHORT = dict(NAME, **{CC: "SBC block (city-cast)", INS: "Insulated concrete"})
MATS = ["Tepetate ashlar", "Adobe-type block", "SBC block (solid)", REF, "SBC block (hollow)", "Volcanic stone (recinto)"]
ALT_ORDER = ["Adobe-type block", "Tepetate ashlar", "Volcanic stone (recinto)", "SBC block (solid)", CC, "SBC block (hollow)", INS]


def s1(v, d=1):
    """signed number in math mode; zero printed without sign"""
    r = round(v, d)
    if r == 0:
        return "$0.0$" if d == 1 else "$0$"
    return f"${r:+.{d}f}$"


def money(v, sign=True):
    r = int(round(v / 10.0)) * 10
    t = f"{abs(r):,}".replace(",", "{,}")
    if r == 0:
        return "$0$"
    return f"$-{t}$" if r < 0 else (f"$+{t}$" if sign else f"${t}$")


def thou(v):
    r = int(round(v))
    return f"{r:,}".replace(",", "{,}")


def write(name, rows):
    with open(os.path.join(OUT, name + ".tex"), "w") as f:
        f.write("\n".join(rows) + "\n")


def by_city(fn, walls_fn):
    rows = []
    for i, c in enumerate(CLIM):
        if i:
            rows.append("\\midrule")
        for j, m in enumerate(walls_fn(c)):
            rows.append((CNAME[c] if j == 0 else "") + " & " + fn(c, m) + " \\\\")
    return rows


def sorted_alt(c, key=lambda c, m: R["BASE"][c][m]["dCO2"]):
    a = [m for m in ALT_ORDER if m != INS]
    return sorted(a, key=lambda m: -key(c, m)) + [INS]


# ---------------- S3: conditioning need and final electricity ----------------
efin = lambda h, c: h + c / 3.0
rows = []
for m in sorted(MATS + [INS], key=lambda m: (m == INS, sum(R["HC"]["CDMX"][m]))):
    cells = []
    for c in CLIM:
        h, cc = R["HC"][c][m]; cells += [f"{h + cc:.1f}", f"{efin(h, cc):.1f}"]
    rows.append(NAME[m] + " & " + " & ".join(cells) + " \\\\")
write("S3_need", rows)

# ---------------- S5: decomposition with MC ----------------
def s5(c, m):
    b = R["BASE"][c][m]; k = R["MC"][c][m]
    lo, hi = round(k["p5"]), round(k["p95"])
    f = lambda x: "0" if x == 0 else f"{x:+d}"
    return f"{NAME[m]} & {s1(b['op'])} & {s1(b['prod'])} & {s1(b['tr'])} & {s1(b['dCO2'])} & ${f(lo)}$ to ${f(hi)}$ & {k['pco2']:.2f}"
write("S5_decomp", by_city(s5, sorted_alt))

# ---------------- S6: 2041-2060 need ----------------
rows = []
for m in sorted(MATS + [INS], key=lambda m: (m == INS, sum(R["HC"]["CDMX"][m]))):
    cells = []
    for c in CLIM:
        cells += [f"{sum(R['HC'][c][m]):.1f}", f"{sum(R['HC2050'][c][m]):.1f}"]
    rows.append(NAME[m] + " & " + " & ".join(cells) + " \\\\")
write("S6_2050", rows)

# ---------------- S7: comfort ----------------
rows = []
order = [REF, INS, "Adobe-type block", "Tepetate ashlar", "SBC block (solid)", "SBC block (hollow)", "Volcanic stone (recinto)"]
for k, lab in (("present", "\\emph{Present climate}"), ("2050", "\\emph{2041--2060 climate (SSP2-4.5)}")):
    if k == "2050":
        rows.append("\\midrule")
    rows.append("\\multicolumn{10}{l}{" + lab + "}\\\\")
    for m in order:
        cells = []
        for c in CLIM:
            d = R["COMFORT"][k][c][m]
            cells += [f"{d['pct_above'] + d['pct_below']:.0f}", thou(d["kh_below"]), thou(d["kh_above"])]
        rows.append(NAME[m] + " & " + " & ".join(cells) + " \\\\")
write("S7_comfort", rows)

# ---------------- S8: cost ----------------
def s8(c, m):
    b = R["BASE"][c][m]; k = R["MC"][c][m]
    return f"{NAME[m]} & {money(b['dcap'] / FX)} & {money(b['ann'] / FX)} & {money(b['dC'] / FX)} & {k['pcost']:.2f} & {k['pww']:.2f}"
write("S8_cost", by_city(s8, lambda c: sorted_alt(c, key=lambda c, m: -R["BASE"][c][m]["dC"])))

# ---------------- S10 and main Table 6: scenarios ----------------
SC = ["base", "grid_decarb", "half_cond", "no_cond", "climate_mid", "climate_2050"]
def s10(c, m):
    return NAME[m] + " & " + " & ".join(s1(R["SCEN"][c][m][k]["dCO2"]) for k in SC)
write("S10_scen", by_city(s10, sorted_alt))
MAINSC = ["base", "grid_decarb", "half_cond", "no_cond", "climate_2050"]
def t6walls(c):
    w = ["Tepetate ashlar", "Adobe-type block", "Volcanic stone (recinto)", CC, INS]
    return sorted([m for m in w if m != INS], key=lambda m: -R["BASE"][c][m]["dCO2"]) + [INS]
write("T6_scen", by_city(lambda c, m: SHORT[m] + " & " + " & ".join(s1(R["SCEN"][c][m][k]["dCO2"]) for k in MAINSC), t6walls))

# ---------------- S11: programme scale ----------------
NP = R["N_PROG"]
rows = []
for m in ["Adobe-type block", "Tepetate ashlar", CC, INS]:
    for v, lab in (("det", "detached"), ("mid", "mid-terrace")):
        cells = []
        for c in CLIM:
            d = V["dwelling"][v][c][m]
            cells += [f"${d['dCO2'] * NP / 1e6:+.0f}$".replace("+-", "-").replace("$+0$", "$0$").replace("$-0$", "$0$"),
                      f"${d['dC'] * NP / FX / 1e9:+.1f}$"]
        rows.append(f"{SHORT[m].replace(' (benchmark)', '')}, {lab} & " + " & ".join(cells) + " \\\\")
write("S11_scale", rows)

# ---------------- S12: dwelling variants ----------------
VV = ["det", "det_slab", "end", "end_w", "mid", "mid_slab"]
S12W = ["Adobe-type block", "Tepetate ashlar", "Volcanic stone (recinto)", "SBC block (solid)", CC, "SBC block (hollow)", INS]
write("S12_offset", by_city(lambda c, m: SHORT[m] + " & " + " & ".join(s1(V["dwelling"][v][c][m]["dCO2"]) for v in VV), lambda c: S12W))
write("S12_cost", by_city(lambda c, m: SHORT[m] + " & " + " & ".join(money(V["dwelling"][v][c][m]["dC"] / FX, sign=False) for v in VV), lambda c: S12W))
rows = []
for v in VV:
    rows.append(V["LABEL"][v] + " & " + " & ".join(f"{V['dwelling'][v]['need'][c][REF]:.1f}" for c in CLIM) + " \\\\")
write("S12_need", rows)

# ---------------- S13: finish and measurement uncertainty ----------------
def s13(c, m):
    b = R["BASE"][c][m]; bare = V["bare"][c][m]; u = V["u10"][c][m]
    return (f"{NAME[m]} & {s1(b['dCO2'])} & {s1(bare['dCO2'])} & {money(bare['dC'] / FX, sign=False)} & "
            f"{u['pco2_5']:.2f} & {u['pco2']:.2f}")
write("S13_finish", by_city(s13, lambda c: S12W))
rows = []
for c in CLIM:
    d = V["cool_paint"][c]
    rows.append(f"{CNAME[c]} & {d['need_ref']:.1f} & {d['need']:.1f} & {s1(d['op_t'])} & {money(d['pv_usd'], sign=False)} \\\\")
write("S13_cool", rows)

# ---------------- S14: LPG ----------------
rows = []
for m in S12W:
    rows.append(SHORT[m] + " & " + s1(R["BASE"]["CDMX"][m]["dCO2"]) + " & " + " & ".join(s1(V["lpg"][e]["CDMX"][m]) for e in ("0.75", "0.85", "0.95")) + " \\\\")
write("S14_lpg", rows)

# ---------------- main Table 4: biogenic ----------------
rows = []
BIO, BD = R["BIO"], R["BIO_DWELLING"]
for m, src in (("SBC block (solid)", "SBC block (solid)"), (CC, "SBC block (solid)"), ("SBC block (hollow)", "SBC block (hollow)")):
    kg = BIO[src]; t = BD[src]
    cells = []
    for c in CLIM:
        b = R["BASE"][c][m]["dCO2"]; cells += [s1(b), s1(b + t[0])]
    rows.append(f"{SHORT[m]} & {kg[0]:.0f} ({kg[1]:.0f}--{kg[2]:.0f}) & {t[0]:.1f} ({t[1]:.1f}--{t[2]:.1f}) & " + " & ".join(cells) + " \\\\")
write("T4_bio", rows)

# ---------------- main Table 5: offset, cost and net value ----------------
SCC = 190.0
def t5(c, m):
    out = []
    for v in ("det", "mid"):
        d = V["dwelling"][v][c][m]; co2 = d["dCO2"]; dc = d["dC"] / FX; val = -dc + SCC * co2
        dag = "$^\\dagger$" if v == "det" and 0.1 < R["MC"][c][m]["pco2"] < 0.9 else ""
        vs = money(val)
        out += [s1(co2) + dag, money(dc), ("\\textbf{" + vs + "}") if round(val / 10) > 0 else vs]
    return SHORT[m] + " & " + " & ".join(out)
def t5walls(c):
    w = ["Adobe-type block", "Tepetate ashlar", INS, CC, "SBC block (solid)", "SBC block (hollow)", "Volcanic stone (recinto)"]
    return w
write("T5_value", by_city(t5, t5walls))

# ---------------- headline numbers for the text ----------------
H = {}
for c in CLIM:
    H[c] = {SHORT[m]: dict(dCO2=round(R["BASE"][c][m]["dCO2"], 1), dC_usd=round(R["BASE"][c][m]["dC"] / FX), P=R["MC"][c][m]["pco2"],
                           Pcost=R["MC"][c][m]["pcost"], Pww=R["MC"][c][m]["pww"], p5=round(R["MC"][c][m]["p5"], 1), p95=round(R["MC"][c][m]["p95"], 1),
                           mid=round(V["dwelling"]["mid"][c][m]["dCO2"], 1), end=round(V["dwelling"]["end"][c][m]["dCO2"], 1),
                           household=round(V["household"][c][m] / FX), bare=round(V["bare"][c][m]["dCO2"], 1))
            for m in R["BASE"][c]}
json.dump(H, open(os.path.join(OUT, "headline.json"), "w"), indent=1)
print("tables written to", OUT)
