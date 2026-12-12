"""Sensitivity to the external finish: every wall with the solar absorptance of its bare,
unrendered unit (BARE_ABS), against the rendered base case (absorptance 0.65 for every wall).
Usage: python colour_check.py   (needs energyplus_results.csv from run_ep_all.py in this folder)"""
import csv, os, shutil
from multiprocessing import Pool
import run_ep_all as A, runner
HERE = os.path.dirname(os.path.abspath(__file__))


def go(j):
    city, m = j; um, ut, t, rho, cp, a = A.WALLS[m]; wx, tm = A.CITIES[city]
    r = runner.run(dict(A.CALIBRATED, ground_temp=round(tm + 2.7, 1), wall=A.wall(um, t, rho, cp, A.BARE_ABS[m])), city=wx)
    return city, m, round(r["heat"], 3), round(r["cool"], 3)


if __name__ == "__main__":
    J = [(c, m) for c in A.CITIES for m in A.WALLS if A.BARE_ABS[m] != A.RENDER_ABS]
    with Pool(os.cpu_count()) as P:
        res = P.map(go, J)
    base = {(r["city"], r["material"]): float(r["heating_kwh_m2"]) + float(r["cooling_kwh_m2"])
            for r in csv.DictReader(open(os.path.join(HERE, "energyplus_results.csv"))) if r["u_set"] == "measured"}
    fn = os.path.join(HERE, "energyplus_colour_check.csv")
    with open(fn, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["city", "material", "case", "absorptance", "heating_kwh_m2", "cooling_kwh_m2"])
        for c, m, h, cc in res:
            w.writerow([c, m, "bare", A.BARE_ABS[m], h, cc])
            print(f"{c:12s} {m:26s} rendered {base[(c, m)]:6.1f}  bare {h + cc:6.1f}  effect {h + cc - base[(c, m)]:+6.1f}")
    inp = os.path.join(HERE, "..", "pipeline", "inputs")
    if os.path.isdir(inp):
        shutil.copy(fn, inp)
