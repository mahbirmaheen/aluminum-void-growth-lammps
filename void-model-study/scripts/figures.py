"""All figures of the study. Style: closed box, no gridlines, one idea per panel."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import RESULTS, models

BLUE, ORANGE, AQUA, GRAY, INK, SOFT = "#257de0", "#f47230", "#00a583", "#b9bec5", "#191919", "#666666"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.labelsize": 11, "axes.edgecolor": INK, "axes.linewidth": 1.0,
    "axes.grid": False, "xtick.direction": "in", "ytick.direction": "in", "legend.frameon": False,
    "legend.fontsize": 10, "figure.dpi": 110, "savefig.dpi": 220, "text.color": INK,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
})
FIG = RESULTS / "figures"


def label(k):
    return models()[k]["label"]


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def place_labels(ax, pts, size=9.5, line=None):
    """Put a name beside each point; try eight places and keep the first free one."""
    fig = ax.figure
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    box = ax.get_window_extent()
    px = [ax.transData.transform((x, y)) for x, y, _ in pts]
    used = [matplotlib.transforms.Bbox.from_bounds(a - 7, b - 7, 14, 14) for a, b in px]
    if line is not None:                 # keep names off a drawn line as well
        for a, b in ax.transData.transform(np.column_stack(line)):
            used.append(matplotlib.transforms.Bbox.from_bounds(a - 3, b - 3, 6, 6))
    spots = [(9, 0, "left", "center"), (-9, 0, "right", "center"), (0, 9, "center", "bottom"), (0, -9, "center", "top"),
             (8, 8, "left", "bottom"), (8, -8, "left", "top"), (-8, 8, "right", "bottom"), (-8, -8, "right", "top"),
             (0, 20, "center", "bottom"), (0, -20, "center", "top"), (14, 18, "left", "bottom"), (14, -18, "left", "top")]
    for (x, y, name) in pts:
        for dx, dy, ha, va in spots:
            if not name:
                break
            t = ax.annotate(name, (x, y), (dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=size, color=INK)
            b = t.get_window_extent(rend)
            inside = b.x0 > box.x0 + 3 and b.x1 < box.x1 - 3 and b.y0 > box.y0 + 3 and b.y1 < box.y1 - 3
            if inside and not any(b.overlaps(u) for u in used):
                used.append(b)
                break
            t.remove()
        else:
            print("no free place for the label", name)


# ---- what the simulation shows -------------------------------------------
def fig_slices(M):
    f = RESULTS / "slices" / "models_mishin1999_s1.npz"
    if not f.exists():
        return
    z = np.load(f)
    want = [k for k in ("e00", "e06", "e08", "e10") if k in z]
    fig, axs = plt.subplots(1, len(want), figsize=(3.1 * len(want), 3.9), constrained_layout=True)
    for ax, k in zip(axs, want):
        a = z[k]
        a = a[np.argsort(a[:, 2])]
        c, s = a[:, 3].astype(int), 3.2
        for m, col in ((c == 1, "#c9d8ea"), ((c != 1) & (c != 2), "#33363b"), (c == 2, ORANGE)):
            ax.scatter(a[m, 0] / 10, a[m, 1] / 10, s=s, c=col, lw=0)
        ax.set_aspect("equal")
        ax.set_xlim(a[:, 0].min() / 10, a[:, 0].max() / 10)
        ax.set_ylim(a[:, 1].min() / 10, a[:, 1].max() / 10)
        ax.set_title(f"{int(k[1:])} % strain")
        ax.set_xlabel("x (nm)")
    axs[0].set_ylabel("y, pulling direction (nm)")
    h = [plt.Line2D([], [], marker="o", ls="", ms=7, color=c) for c in ("#c9d8ea", "#33363b", ORANGE)]
    fig.legend(h, ["perfect crystal", "void surface or disordered", "stacking fault"], loc="outside lower center", ncol=3)
    save(fig, "fig1_void_growth")


# ---- curves of all published models --------------------------------------
def fig_curves(S, curves):
    pub = S["published"]
    e = np.arange(0.0005, 0.1096, 0.0005)
    show = {"mishin1999": BLUE, "mendelev2008": ORANGE, "voterchen1987": AQUA}
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.3), constrained_layout=True)
    for k in sorted(pub, key=lambda k: k in show):
        c = [v for r, v in curves.items() if r.startswith(f"models_{k}_s")]
        s = np.mean([np.interp(e, d["e"], np.convolve(d["syy"], np.ones(5) / 5, "same")) for d in c], 0)
        v = np.mean([np.interp(e, d["e"], d["vol"]) / d["vol"][:3].mean() for d in c], 0)
        col, lw, zo = show.get(k, GRAY), 2.2 if k in show else 1.3, 3 if k in show else 1
        axs[0].plot(100 * e[2:-3], s[2:-3], color=col, lw=lw, zorder=zo)
        axs[1].plot(100 * e, v, color=col, lw=lw, zorder=zo)
    axs[1].axhline(1.5, color=INK, lw=1, ls=(0, (4, 3)))
    axs[1].text(0.4, 1.56, "growth strain is read here (1.5 times)", fontsize=9.5, color=INK)
    axs[0].set(xlabel="strain (%)", ylabel="tensile stress (GPa)", title="a  Stress", xlim=(0, 11), ylim=(0, None))
    axs[1].set(xlabel="strain (%)", ylabel="void volume / starting volume", title="b  Void volume", xlim=(0, 11), ylim=(0.8, 5))
    h = [plt.Line2D([], [], color=c, lw=2.2) for c in show.values()] + [plt.Line2D([], [], color=GRAY, lw=1.5)]
    fig.legend(h, [label(k) for k in show] + [f"the other {len(pub) - 3} models"], loc="outside lower center", ncol=4)
    save(fig, "fig3_curves")


# ---- models against seeds ------------------------------------------------
def fig_spread(M, S, runs):
    pub = sorted(S["published"], key=lambda k: M[k]["growth_strain"])
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.6), sharey=True, constrained_layout=True)
    for ax, o, t, u in ((axs[0], "growth_strain", "a  When the void grows", "growth strain (%)"),
                        (axs[1], "peak_stress", "b  Highest stress", "peak stress (GPa)")):
        for i, k in enumerate(pub):
            v = [r[o] for r in runs if r["group"] == "models" and r["model"] == k]
            ax.plot(v, [i] * len(v), "o", ms=6, color=GRAY, mec="white", mew=.6)
            ax.plot(M[k][o], i, "o", ms=9, color=BLUE, mec="white", mew=1)
        ax.set(title=t, xlabel=u, ylim=(-.6, len(pub) - .4))
    axs[0].set_yticks(range(len(pub)), [label(k) for k in pub])
    for ax in axs:
        ax.tick_params(axis="y", length=0)
    h = [plt.Line2D([], [], marker="o", ls="", ms=m, color=c) for m, c in ((9, BLUE), (6, GRAY))]
    fig.legend(h, ["mean of the seeds", "one seed"], loc="outside lower center", ncol=2)
    save(fig, "fig4_models_and_seeds")


# ---- fault curves --------------------------------------------------------
def fig_fault(P):
    x = np.linspace(0, 1, 21)
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.3), sharey=True, constrained_layout=True)
    for k in models("published"):
        if k != "mishin1999" and k in P:
            axs[0].plot(x, P[k]["curve_uni5"], color=GRAY, lw=1.3)
    for ax in axs:
        ax.plot(x, P["mishin1999"]["curve_uni5"], color=BLUE, lw=2.4)
    for k in models("variant"):
        if k.startswith("usf") and k in P:
            axs[1].plot(x, P[k]["curve_uni5"], color=ORANGE, lw=1.6)
            axs[1].annotate(f"{P[k]['usf_uni5']:.0f}", (x[int(np.argmax(P[k]['curve_uni5'][:-3]))], P[k]["usf_uni5"]), (0, 4 if P[k]["usf_uni5"] > 120 else -15),
                            textcoords="offset points", ha="center", fontsize=9.5)
    axs[0].set(title="a  Published models", ylabel="fault energy at 5 % strain (mJ/m²)", xlabel="slip (0 = perfect, 1 = stacking fault)", xlim=(0, 1))
    axs[1].set(title="b  Edited copies of Mishin 1999", xlabel="slip (0 = perfect, 1 = stacking fault)", xlim=(0, 1), ylim=(-30, 220))
    h = [plt.Line2D([], [], color=c, lw=w) for c, w in ((BLUE, 2.4), (GRAY, 1.5), (ORANGE, 1.8))]
    fig.legend(h, ["Mishin 1999", "other published models", "edited slip barrier (peak value shown)"], loc="outside lower center", ncol=3)
    save(fig, "fig2_slip_barrier")


# ---- the controlled test -------------------------------------------------
def fig_edited(P, M, S, runs):
    fig, axs = plt.subplots(2, 2, figsize=(10.4, 8.2), sharey=True, constrained_layout=True)
    axs = axs.ravel()
    for ax, fam, q, t, xl in ((axs[0], "usf_", "usf_uni5", "a  Slip barrier edited", "slip barrier at 5 % strain (mJ/m²)"),
                              (axs[1], "drive_", "d5", "b  Shear stress edited (tension follows)", "shear stress at 5 % strain, 0 K (GPa)"),
                              (axs[2], "tension_", "s5", "c  Only the tension edited", "tension at 5 % strain, 0 K (GPa)"),
                              (axs[3], "surf_", "surf", "d  Surface energy edited", "surface energy (mJ/m²)")):
        for groups, col, mk in ((("cold",), BLUE, "o"), (("models", "edited"), ORANGE, "D")):
            rr = [r for r in runs if r["group"] in groups and (r["model"] == "mishin1999" or r["model"].startswith(fam))]
            ks = sorted({r["model"] for r in rr}, key=lambda k: P[k][q])
            if len(ks) < 2:
                continue
            y = [np.mean([r["growth_strain"] for r in rr if r["model"] == k]) for k in ks]
            ax.plot([P[k][q] for k in ks], y, color=col, lw=1.6, zorder=1)
            ax.plot([P[k][q] for k in ks], y, mk, ms=8, color=col, mec="white", mew=.9, zorder=2)
            if "mishin1999" in ks:
                ax.plot(P["mishin1999"][q], y[ks.index("mishin1999")], mk, ms=8.5, mfc="white", mec=col, mew=2, zorder=3)
        ax.set(title=t, xlabel=xl)
        ax.margins(x=.09, y=.1)
    axs[0].set_ylabel("growth strain (%)")
    axs[2].set_ylabel("growth strain (%)")
    h = [plt.Line2D([], [], marker="o", color=BLUE, ms=8), plt.Line2D([], [], marker="D", color=ORANGE, ms=8),
         plt.Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=INK, mew=2)]
    fig.legend(h, ["10 K (clean test)", "300 K (heat blurs the edits)", "Mishin 1999, unedited"], loc="outside lower center", ncol=3)
    save(fig, "fig7_edited_models")


# ---- published models: barrier alone, and barrier against load -----------
def fig_published(P, M, S, runs):
    K = {r["model"]: r for r in runs if r["group"] == "cold"}
    pub = [k for k in models("published") if k in K]
    if len(pub) < 4:
        return
    fig, axs = plt.subplots(1, 2, figsize=(11.8, 5.2), sharey=True, constrained_layout=True)
    y = [K[k]["growth_strain"] for k in pub]
    for ax, q, a, name in ((axs[0], "usf_uni5", "a", "slip barrier at 5 % strain (mJ/m²)"),
                           (axs[1], "ratio", "b", "slip resistance / shear stress at 5 % strain")):
        x = [P[k][q] for k in pub]
        ax.plot(x, y, "o", ms=8.5, color=BLUE, mec="white", mew=.9)
        if q == "ratio":
            ax.set_xscale("log")
            ax.set_xlim(.45, 3.6)
            ax.set_xticks([.5, 1, 2, 3], ["0.5", "1", "2", "3"])
            ax.minorticks_off()
        else:
            ax.set_xlim(-12, 205)
        ax.set_ylim(min(y) - .5, max(y) + .5)
        c = next(c for c in S["cold"]["correlations"] if c["outcome"] == "growth_strain" and c["property"] == q)
        ax.set(xlabel=name, title=f"{a}  Rank correlation {c['rho']:+.2f}")
    axs[0].set_ylabel("growth strain at 10 K (%)")
    fig.canvas.draw()
    for ax, q in zip(axs, ("usf_uni5", "ratio")):
        place_labels(ax, [(P[k][q], K[k]["growth_strain"], label(k)) for k in pub], 9)
    save(fig, "fig6_published_models")


# ---- nine properties -----------------------------------------------------
def fig_nine(S):
    from analyze import PROPS
    cold = {c["property"]: c for c in S.get("cold", {}).get("correlations", []) if c["outcome"] == "growth_strain"}
    hot = {c["property"]: c for c in S["correlations"] if c["outcome"] == "growth_strain"}
    order = sorted(hot, key=lambda q: abs((cold or hot)[q]["rho"]))
    fig, ax = plt.subplots(figsize=(9.8, 5.2), constrained_layout=True)
    for i, q in enumerate(order):
        for d, col, mk, dy in ((cold, BLUE, "o", .17), (hot, ORANGE, "D", -.17)):
            if q in d:
                ax.plot([d[q]["loo_min"], d[q]["loo_max"]], [i + dy] * 2, color=GRAY, lw=4.5, solid_capstyle="round", zorder=1)
                ax.plot(d[q]["rho"], i + dy, mk, ms=8, color=col, mec="white", mew=1, zorder=2)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(range(len(order)), [PROPS[q][0] for q in order])
    ax.tick_params(axis="y", length=0)
    ax.set(xlim=(-1, 1), ylim=(-.6, len(order) - .4), xlabel="rank correlation with the growth strain")
    h = [plt.Line2D([], [], marker="o", ls="", ms=8, color=BLUE), plt.Line2D([], [], marker="D", ls="", ms=8, color=ORANGE), plt.Line2D([], [], color=GRAY, lw=5)]
    fig.legend(h, [f"10 K, {len(S.get('cold', {}).get('published', []))} models", f"300 K, {len(S['published'])} models", "range when one model is left out"], loc="outside lower center", ncol=3)
    save(fig, "fig5_nine_properties")


# ---- one curve for edited and published models ---------------------------
def fig_one_curve(P, S, runs):
    if "curve" not in S.get("cold", {}):
        return
    K = {r["model"]: r["growth_strain"] for r in runs if r["group"] == "cold"}
    fig, axs = plt.subplots(1, 2, figsize=(13.2, 6.2), sharey=True, constrained_layout=True)
    fam = {"pub": ([k for k in K if models()[k]["kind"] == "published"], BLUE, "o", 8.5), "usf": ([k for k in K if k.startswith("usf_")], ORANGE, "D", 7.5),
           "drive": ([k for k in K if k.startswith("drive_")], AQUA, "s", 8), "tension": ([k for k in K if k.startswith("tension_")], INK, "^", 9)}
    for ax, q, c, lim, tick, t, xl in (
            (axs[0], "ratio", "curve", (.45, 3.4), (.5, .7, 1, 1.5, 2, 3), "a  Ratio from the plan", "slip resistance / shear stress of the crystal"),
            (axs[1], "ratio_edge", "curve_edge", (.115, 1.0), (.15, .2, .3, .4, .6, .8), "b  Ratio with the stress at the edge of the void", "slip resistance / shear stress at the edge of a round void")):
        L = S["cold"][c]["fit"]
        g = np.geomspace(*lim, 400)
        ln = L["intercept"] + L["slope"] * np.log(g)
        ax.plot(g, ln, color=INK, lw=1.3, zorder=0)
        for ks, col, mk, m in fam.values():
            ax.plot([P[k][q] for k in ks], [K[k] for k in ks], mk, ms=m, color=col, mec="white", mew=1)
        ax.set_xscale("log")
        ax.set_xticks(tick, [f"{v:g}" for v in tick])
        ax.minorticks_off()
        ax.set(xlim=lim, ylim=(4.9, 11.2), xlabel=xl, title=t)
    axs[0].set_ylabel("growth strain at 10 K (%)")
    fig.canvas.draw()
    for ax, q, c in ((axs[0], "ratio", "curve"), (axs[1], "ratio_edge", "curve_edge")):
        g = np.geomspace(*ax.get_xlim(), 500)
        L = S["cold"][c]["fit"]
        ln = L["intercept"] + L["slope"] * np.log(g)
        ok = (ln > 4.9) & (ln < 11.2)
        names = [(P[k][q], K[k], label(k)) for k in fam["pub"][0]] + [(P[k][q], K[k], "") for f in ("usf", "drive", "tension") for k in fam[f][0]]
        place_labels(ax, names, 9, (g[ok], ln[ok]))
    h = [plt.Line2D([], [], marker=mk, ls="", ms=8, color=c) for _, c, mk, _ in fam.values()] + [plt.Line2D([], [], color=INK, lw=1.3)]
    fig.legend(h, ["published models", "slip barrier edited", "shear stress edited", "only tension edited", "line through the slip-barrier copies"], loc="outside lower center", ncol=5)
    save(fig, "fig8_one_curve")


# ---- checks --------------------------------------------------------------
def fig_checks(M, S):
    c = S["checks"]["rate_1e10"]["growth_strain"]
    if len(c) < 3:
        return
    ks = sorted((k for k in c if k in S["published"]), key=lambda k: M[k]["growth_strain"])
    slow, big = S["checks"]["rate_1e9"]["growth_strain"], S["checks"]["box_n40"]["growth_strain"]
    fig, ax = plt.subplots(figsize=(8.6, 4.8), constrained_layout=True)
    for i, k in enumerate(ks):
        ax.plot(M[k]["growth_strain"], i, "o", ms=9, color=BLUE, mec="white", mew=1, zorder=3)
        ax.plot(c[k], i, "D", ms=7, color=ORANGE, mec="white", mew=.8)
        if k in slow:
            ax.plot(slow[k], i, "s", ms=7.5, color=AQUA, mec="white", mew=.8)
        if k in big:
            ax.plot(big[k], i, "^", ms=9, color=INK, mec="white", mew=.8, zorder=4)
    ax.set_yticks(range(len(ks)), [label(k) for k in ks])
    ax.tick_params(axis="y", length=0)
    ax.set(xlabel="growth strain (%)", ylim=(-.6, len(ks) - .4))
    h = [plt.Line2D([], [], marker=m, ls="", ms=8, color=x) for m, x in (("o", BLUE), ("D", ORANGE), ("s", AQUA), ("^", INK))]
    fig.legend(h, ["main runs (5 × 10⁹ per s)", "2 times faster", "5 times slower", "4 times larger box"], loc="outside lower center", ncol=4)
    save(fig, "fig9_checks")


def make_all(P, M, S, runs, curves):
    fig_slices(M)
    fig_curves(S, curves)
    fig_spread(M, S, runs)
    fig_fault(P)
    fig_edited(P, M, S, runs)
    fig_published(P, M, S, runs)
    fig_nine(S)
    fig_one_curve(P, S, runs)
    fig_checks(M, S)
    print("figures are in", FIG)
