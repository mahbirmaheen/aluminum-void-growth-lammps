"""Tables, statistics and figures from the finished runs.

Reads  results/void/*.csv and results/properties/*.json
Writes results/outcomes.csv      one line per run
       results/by_model.csv      mean and seed spread per model
       results/correlations.csv  nine properties against three outcomes
       results/summary.json      every number quoted in the report
       results/figures/*.png
"""
import csv
import json

import numpy as np
from scipy.stats import f as f_dist, rankdata, t as t_dist

from common import RESULTS, models

PROPS = {   # the nine properties fixed in PLAN.md: key -> (name, unit)
    "usf_uni5": ("Slip barrier at 5 % strain (unstable stacking fault)", "mJ/m²"),
    "isf_uni5": ("Stacking fault energy at 5 % strain", "mJ/m²"),
    "tau_uni5": ("Highest slip resistance at 5 % strain", "GPa"),
    "surf": ("Surface energy", "mJ/m²"),
    "G111": ("Shear modulus on the slip plane", "GPa"),
    "d5": ("Shear stress in the perfect crystal at 5 % strain", "GPa"),
    "s5": ("Tensile stress in the perfect crystal at 5 % strain", "GPa"),
    "Evac": ("Vacancy formation energy", "eV"),
    "ratio": ("Slip resistance divided by shear stress", ""),
}
OUTCOMES = {"growth_strain": "Growth strain", "yield_strain": "Yield strain", "peak_stress": "Peak stress"}


def load_run(path):
    with open(path, encoding="utf-8") as fh:
        info = json.loads(fh.readline()[2:])
    d = np.loadtxt(path, delimiter=",")
    return info, dict(zip("e syy sxx szz T pe fcc hcp vol".split(), d.T))


def smooth(y, n):
    return np.convolve(y, np.ones(n) / n, "valid")


def crossing(x, y, level):
    """First x at which y passes level and stays above it for three points."""
    up = y >= level
    for i in range(1, len(y) - 2):
        if up[i] and up[i+1] and up[i+2]:
            return float(np.interp(level, [y[i-1], y[i]], [x[i-1], x[i]])) if y[i-1] < level else float(x[i])
    return float("nan")


def outcomes(info, d):
    fe = np.arange(0, d["e"][-1] + 1e-9, 0.0025)         # strains of the saved frames
    v = np.interp(fe, d["e"], d["vol"])
    v0 = v[:3].mean()
    o = {"v0": float(v0)}
    if v0 < 100:                      # the void closed by itself before the pull
        o.update({k: float("nan") for k in ("growth_strain", "growth14", "growth20", "yield_strain", "max_shear",
                                            "peak_stress", "peak_strain", "growth_stress")}, yield_at_end=False, peak_at_end=False)
        return o
    for name, k in (("growth_strain", 1.5), ("growth14", 1.4), ("growth20", 2.0)):
        o[name] = 100 * crossing(fe, v / v0, k)
    n = 11
    shear = smooth(d["syy"] - (d["sxx"] + d["szz"]) / 2, n)
    es = d["e"][n//2:-(n//2)]
    i = int(np.argmax(shear))
    lo, hi = max(i - 12, 0), min(i + 13, len(es))
    p = np.polyfit(es[lo:hi] - es[i], shear[lo:hi], 2)
    top = es[i] - p[1] / (2 * p[0]) if p[0] < 0 else es[i]
    o["yield_strain"] = 100 * float(np.clip(top, es[lo], es[hi-1]))
    o["yield_at_end"] = bool(i > len(es) - 6)
    o["max_shear"] = float(shear[i])
    s = smooth(d["syy"], n)
    o["peak_stress"] = float(s.max())
    o["peak_at_end"] = bool(np.argmax(s) > len(s) - 6)
    o["peak_strain"] = 100 * float(es[np.argmax(s)])
    o["growth_stress"] = float(np.interp(o["growth_strain"] / 100, es, s)) if np.isfinite(o["growth_strain"]) else float("nan")
    return o


def edge_shear(along, across, nu=0.33):
    """Highest shear stress at the side of a round hole in an elastic body that
    carries the stress "along" the pull and "across" it (Goodier 1933, isotropic).
    Not in the first plan: added after the tension copies (PLAN.md, change 6)."""
    d = 2 * (7 - 5 * nu)
    pull = (27 - 15 * nu) / d * along + (-(3 + 15 * nu) + (15 * nu - 3)) / d * across
    return pull / 2


def properties():
    P = {}
    for k in models():
        f = RESULTS / "properties" / f"{k}.json"
        if f.exists():
            p = json.loads(f.read_text(encoding="utf-8"))
            p["ratio"] = p["tau_uni5"] / p["d5"]
            p["edge"] = edge_shear(p["s5"], p["s5"] - p["d5"])
            p["ratio_edge"] = p["tau_uni5"] / p["edge"]
            P[k] = p
    return P


def spearman(x, y):
    rx, ry = rankdata(x), rankdata(y)
    return float(np.corrcoef(rx, ry)[0, 1])


def correlations(P, M, keys, n_perm=20000, seed=1):
    """Spearman rank correlation of every property with every outcome.
    p_all: chance of a value this large in ANY of the nine properties if
    the outcome had nothing to do with them (permutation test)."""
    rng = np.random.default_rng(seed)
    X = np.array([rankdata([P[k][q] for k in keys]) for q in PROPS])
    X = (X - X.mean(1, keepdims=True)) / X.std(1, keepdims=True)
    rows = []
    for o in OUTCOMES:
        y = rankdata([M[k][o] for k in keys])
        y = (y - y.mean()) / y.std()
        r = X @ y / len(y)
        perm = np.array([X @ rng.permutation(y) / len(y) for _ in range(n_perm)])
        top = abs(perm).max(1)
        for q, ri, pi in zip(PROPS, r, perm.T):
            loo = [spearman([P[k][q] for k in keys if k != out], [M[k][o] for k in keys if k != out]) for out in keys]
            rows.append(dict(outcome=o, property=q, rho=float(ri), p_one=float((abs(pi) >= abs(ri) - 1e-9).mean()),
                             p_all=float((top >= abs(ri) - 1e-9).mean()), loo_min=min(loo), loo_max=max(loo)))
    return rows


def seed_against_model(runs, keys, o):
    """Spread between seeds and between models (one-way analysis of variance)."""
    g = [np.array([r[o] for r in runs if r["model"] == k]) for k in keys]
    n, N = len(g), sum(map(len, g))
    within = sum(((x - x.mean()) ** 2).sum() for x in g) / (N - n)
    all_ = np.concatenate(g)
    between = sum(len(x) * (x.mean() - all_.mean()) ** 2 for x in g) / (n - 1)
    F = between / within
    return dict(seed_sd=float(within ** .5), model_sd=float(np.std([x.mean() for x in g], ddof=1)),
                lowest=float(min(x.mean() for x in g)), highest=float(max(x.mean() for x in g)),
                F=float(F), p=float(f_dist.sf(F, n - 1, N - n)))


def line(x, y):
    """Straight line with a 95 % interval for the slope."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    b, a = np.polyfit(x, y, 1)
    res = y - a - b * x
    se = (res @ res / (n - 2) / ((x - x.mean()) ** 2).sum()) ** .5
    h = t_dist.ppf(.975, n - 2) * se
    return dict(slope=float(b), low=float(b - h), high=float(b + h), intercept=float(a), n=n)


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.5g}" if isinstance(v, float) else v) for k, v in r.items()})


def compute():
    P = properties()
    runs, curves = [], {}
    for f in sorted((RESULTS / "void").glob("*.csv")):
        info, d = load_run(f)
        runs.append(dict(run=info["id"], group=info["group"], model=info["model"], seed=info["seed"], n=info["n"],
                         rate=info["rate"], **outcomes(info, d)))
        curves[info["id"]] = d
    write(RESULTS / "outcomes.csv", runs)
    main = [r for r in runs if r["group"] in ("models", "edited")]
    M = {}
    for k in dict.fromkeys(r["model"] for r in main):
        m = [r for r in main if r["model"] == k]
        M[k] = {"model": k, "seeds": len(m)}
        for o in [*OUTCOMES, "growth14", "growth20", "growth_stress", "max_shear", "peak_strain", "v0"]:
            v = np.array([r[o] for r in m])
            M[k][o] = float(np.mean(v))
            M[k][o + "_sd"] = float(np.std(v, ddof=1)) if len(v) > 1 else 0.0
    write(RESULTS / "by_model.csv", list(M.values()))
    # PLAN.md, change 1: compare only models that keep at least 90 % of the void
    # at rest (measured against the parent model, box size taken into account)
    for k in M:
        M[k]["void_kept"] = M[k]["v0"] / M["mishin1999"]["v0"] * (P["mishin1999"]["a300"] / P[k]["a300"]) ** 3
    allpub = [k for k in models("published") if k in M]
    pub = [k for k in allpub if M[k]["void_kept"] >= 0.9]
    var = [k for k in models("variant") if k in M]
    S = {"published": pub, "all_published": allpub, "edited": var, "n_runs": len(runs),
         "void_kept": {k: M[k]["void_kept"] for k in allpub}}
    S["spread"] = {o: seed_against_model([r for r in runs if r["group"] == "models"], pub, o) for o in [*OUTCOMES, "growth_stress"]}
    C = correlations(P, M, pub)
    write(RESULTS / "correlations.csv", C)
    S["correlations"] = C
    S["correlations_with_zhou"] = correlations(P, M, [k for k in allpub if k in pub or k == "zhou2004"])
    for name, o in (("growth14", "growth14"), ("growth20", "growth20")):
        S[f"rho_{name}"] = {q: spearman([P[k][q] for k in pub], [M[k][o] for k in pub]) for q in PROPS}
    # does the choice of 5 % strain matter?
    f = RESULTS / "strain_series.json"
    if f.exists():
        R = json.loads(f.read_text(encoding="utf-8"))
        v = {str(e): spearman([R[k]["tau"][i] / R[k]["shear"][i] for k in pub], [M[k]["growth_strain"] for k in pub])
             for i, e in enumerate(R[pub[0]]["strain"])}
        S["strain_choice"] = {"rho": v, "lowest": min(v.values()), "highest": max(v.values())}
    # effect of one property at a time, from the edited models (single runs, not means)
    S["effect"] = {}
    for fam, q in (("usf", "usf_uni5"), ("surf", "surf"), ("drive", "d5")):
        rr = [r for r in main if r["model"] == "mishin1999" or r["model"].startswith(fam + "_")]
        if len({r["model"] for r in rr}) < 3:
            continue
        S["effect"][q] = {o: line([P[r["model"]][q] for r in rr], [r[o] for r in rr]) for o in [*OUTCOMES, "growth_stress", "growth14", "growth20"]}
    # the same line for all edited copies against the ratio
    rr = [r for r in main if r["model"] == "mishin1999" or r["model"].startswith(("usf_", "drive_"))]
    S["ratio_edited"] = {"rho": spearman([P[k]["ratio"] for k in dict.fromkeys(r["model"] for r in rr)],
                                         [M[k]["growth_strain"] for k in dict.fromkeys(r["model"] for r in rr)])}
    # the 10 K series: all published models keep the void there (one seed each)
    cold = [r for r in runs if r["group"] == "cold"]
    K = {r["model"]: r for r in cold}
    if K:
        kp = [k for k in models("published") if k in K]
        S["cold"] = {"published": kp, "values": {k: {o: K[k][o] for o in [*OUTCOMES, "v0", "max_shear"]} for k in K},
                     "correlations": correlations(P, K, kp), "effect": {}}
        for fam, q in (("usf", "usf_uni5"), ("surf", "surf"), ("drive", "d5"), ("tension", "s5")):
            ks = [k for k in K if k == "mishin1999" or k.startswith(fam + "_")]
            if len(ks) >= 3:
                S["cold"]["effect"][q] = {o: line([P[k][q] for k in ks], [K[k][o] for k in ks]) for o in OUTCOMES}
        # one curve? A line in log(ratio) is fitted to the slip-barrier copies only
        # and then used to predict every other model
        ks = [k for k in K if k == "mishin1999" or k.startswith("usf_")]
        for name, q in (("curve", "ratio"), ("curve_edge", "ratio_edge")):
            if len(ks) < 4:
                break
            L = line([np.log(P[k][q]) for k in ks], [K[k]["growth_strain"] for k in ks])
            pred = {k: L["intercept"] + L["slope"] * float(np.log(P[k][q])) for k in K}
            def rms(names):
                return float(np.sqrt(np.mean([(pred[k] - K[k]["growth_strain"]) ** 2 for k in names]))) if names else None
            others = [k for k in kp if k != "mishin1999"]
            S["cold"][name] = dict(fit=L, predicted=pred, rms_barrier=rms(ks), rms_drive=rms([k for k in K if k.startswith("drive_")]),
                                   rms_tension=rms([k for k in K if k.startswith("tension_")]), rms_published=rms(others),
                                   rms_published_without_mendelev=rms([k for k in others if k != "mendelev2008"]),
                                   sd_published=float(np.std([K[k]["growth_strain"] for k in others], ddof=1)),
                                   rho=spearman([P[k][q] for k in kp], [K[k]["growth_strain"] for k in kp]))
        both = [k for k in pub if k in K]
        S["cold"]["rho_300K_10K"] = {o: spearman([M[k][o] for k in both], [K[k][o] for k in both]) for o in OUTCOMES}
        write(RESULTS / "correlations_10K.csv", S["cold"]["correlations"])
    small = {r["model"]: r for r in runs if r["group"] == "network"}
    S["small_box"] = {k: {o: r[o] for o in OUTCOMES} for k, r in small.items()}
    # checks
    def pair(group, tag, o):
        out = {}
        for r in runs:
            if r["group"] == group and tag in r["run"]:
                out[r["model"]] = r[o]
        return out
    S["checks"] = {f"{g}_{t}": {o: pair(g, t, o) for o in OUTCOMES} for g, t in (("rate", "1e10"), ("rate", "1e9"), ("box", "n40"))}
    ks = [k for k in pub if k in S["checks"]["rate_1e10"]["growth_strain"]]
    if len(ks) > 3:
        S["checks"]["rho_rate"] = {o: spearman([M[k][o] for k in ks], [S["checks"]["rate_1e10"][o][k] for k in ks]) for o in OUTCOMES}
        both = [k for k in pub if k in S["small_box"]]
        S["checks"]["rho_small_box"] = {o: spearman([M[k][o] for k in both], [S["small_box"][k][o] for k in both]) for o in OUTCOMES}
    (RESULTS / "summary.json").write_text(json.dumps(S, indent=1), encoding="utf-8")
    return P, M, S, runs, curves


def main():
    P, M, S, runs, curves = compute()
    print(f"{len(runs)} runs, {len(S['published'])} published and {len(S['edited'])} edited models")
    for o, s in S["spread"].items():
        print(f"{o:14s} models {s['lowest']:.2f} to {s['highest']:.2f}, spread between models {s['model_sd']:.3f}, between seeds {s['seed_sd']:.3f}")
    for c in S["correlations"]:
        print(f"{c['outcome']:14s} {c['property']:10s} rho {c['rho']:+.2f}  p {c['p_one']:.3f}  corrected {c['p_all']:.3f}  leave-one-out {c['loo_min']:+.2f} to {c['loo_max']:+.2f}")
    for c in S.get("cold", {}).get("correlations", []):
        print(f"10 K {c['outcome']:14s} {c['property']:10s} rho {c['rho']:+.2f}  p {c['p_one']:.3f}  corrected {c['p_all']:.3f}  leave-one-out {c['loo_min']:+.2f} to {c['loo_max']:+.2f}")
    import figures
    figures.make_all(P, M, S, runs, curves)


if __name__ == "__main__":
    main()
