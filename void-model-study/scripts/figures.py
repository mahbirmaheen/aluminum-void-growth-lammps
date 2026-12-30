"""All figures of the study, drawn from the saved results. The look is set in plot_style.py."""
import numpy as np

from common import RESULTS, models
from plot_style import (ACCENT, BAND, BOTTOM, BROKEN, COLD, CRYSTAL, HOT, INK, LEFT, MODEL, PALE, RIGHT, SHEAR, SLIP, SOFT, TENSION, TOP,
                        arrow, balls, bar, box, glow, key, new)
from plot_style import save as save_as

FIG = RESULTS / "figures"


def label(k):
    return models()[k]["label"]


def save(fig, name):
    save_as(fig, FIG / f"{name}.png")


def names(fig, x, y0, y1, rows, size=18):
    """Column of colored dots with a name, and a bold value at the right."""
    ax = fig.add_axes([x[0], y0, x[1] - x[0], y1 - y0])
    ax.set(xlim=(0, 1), ylim=(-.5, len(rows) - .5))
    ax.axis("off")
    for i, (col, name, value) in enumerate(rows[::-1]):
        ax.plot(.03, i, "o", ms=12, color=col, clip_on=False)
        ax.text(.115, i, name, va="center", fontsize=size)
        ax.text(1, i, value, va="center", ha="right", fontsize=size, fontweight="bold")
    return ax


# ---- 1: what the simulation shows ----------------------------------------
def fig_slices(curves):
    f = RESULTS / "slices" / "models_mishin1999_s1.npz"
    if not f.exists():
        return
    z, d = np.load(f), curves["models_mishin1999_s1"]
    first = np.interp([0, .0025, .005], d["e"], d["vol"]).mean()          # starting size, as in analyze.py
    fig = new("Slip starts at the edge of the void, and then the void grows", "One slice through the crystal while it is pulled up and down. Mishin 1999 model, 300 K.")
    w, gap = .2175, .025
    text = {"e00": (0, "no pull"), "e06": (6, "only stretched"), "e08": (8, "slip starts"), "e10": (10, "the void grows")}
    for i, (k, (strain, t)) in enumerate(text.items()):
        x0 = .03 + i * (w + gap)
        ax = box(fig, x0, x0 + w, "abcd"[i], f"{strain} %: {t}", y0=.235, y1=TOP + .005, size=21, gap=.018)
        a = z[k]
        x, y, c = (a[:, 0] - 50.8) / 10, (a[:, 1] - 50.8) / 10, a[:, 3].astype(int)
        ax.set(xlim=(-5.25, 5.25), ylim=(-7.35, 7.35), xticks=[], yticks=[])
        s = (.33 / 10.5 * w * 16 * 72) ** 2
        for m, col in ((c == 1, CRYSTAL), ((c != 1) & (c != 2), BROKEN), (c == 2, SLIP)):
            if m.any():
                balls(ax, x[m], y[m], a[m, 2], [col] * int(m.sum()), s)
        if strain:
            for sign in (1, -1):
                for p in (-3, 0, 3):
                    ax.annotate("", (p, sign * 7.05), (p, sign * 5.95), arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.6, mutation_scale=20, shrinkA=0, shrinkB=0))
        ax.text(0, 0, "void", ha="center", va="center", fontsize=21, fontweight="bold", color=SOFT)
        if i == 0:
            ax.plot([-4.9, -2.9], [-6.35, -6.35], color=INK, lw=5, solid_capstyle="butt")
            ax.text(-2.6, -6.38, "2 nm", va="center", fontsize=18)
        size = np.interp(strain / 100, d["e"], d["vol"]) / first
        fig.text(x0 + w / 2, .148, f"{size:.1f}×", fontsize=36, fontweight="bold", ha="center", color=HOT if strain >= 8 else SOFT)
    fig.text(.03, .108, "size of the void compared with the start", fontsize=17.5, color=SOFT)
    key(fig, [("o", CRYSTAL, "perfect crystal", dict(ms=16, mec="#7a96b8")), ("o", BROKEN, "void surface or disorder", dict(ms=16)), ("o", SLIP, "slipped (stacking fault)", dict(ms=16))])
    save(fig, "fig1_void_growth")


# ---- 2: fault curves -----------------------------------------------------
def fig_fault(P):
    x = np.linspace(0, 1, 21)
    pub = sorted((k for k in models("published") if k in P), key=lambda k: -P[k]["usf_uni5"])
    fig = new("Every model puts a different energy hill in the way of slip", "The top of the hill is the slip barrier. Crystal stretched by 5 %, energies in mJ/m².")
    a, b = box(fig, LEFT, .43, "a", "11 published models"), box(fig, .665, RIGHT, "b", "One model, barrier edited")
    for ax in (a, b):
        ax.set(xlim=(0, 1), ylim=(-15, 225), xlabel="how far the atom planes have slid")
        ax.set_xticks([0, .5, 1], ["0", "halfway", "slipped"])
        ax.get_xticklabels()[-1].set_ha("right")
        ax.set_yticks([0, 50, 100, 150, 200])
    a.set_ylabel("energy to slip (mJ/m²)")
    for k in pub[::-1]:
        a.plot(x, P[k]["curve_uni5"], color=MODEL[k], lw=3.4)
    names(fig, (.443, .618), BOTTOM + .01, TOP - .035, [(MODEL[k], label(k), f"{P[k]['usf_uni5']:.0f}") for k in pub], 16.5)
    fig.text(.618, TOP - .012, "barrier", fontsize=16.5, color=SOFT, ha="right")
    m = np.array(P["mishin1999"]["curve_uni5"])
    ed = sorted((k for k in models("variant") if k.startswith("usf") and k in P), key=lambda k: -P[k]["usf_uni5"])
    glow(b, x, P[ed[0]]["curve_uni5"], SLIP, base=-15, strength=.34)
    for k in ed:
        c = np.array(P[k]["curve_uni5"])
        i = int(np.argmax(c[:-3]))
        b.plot(x, c, color=SLIP, lw=3.2, zorder=3)
        low = c[i] < 120
        b.text(x[i] + (.02 if low else 0), c[i] + (-9 if low else 5.5), f"{P[k]['usf_uni5']:.0f}", ha="center", va="top" if low else "bottom", color=SLIP, fontsize=19, fontweight="bold", zorder=5)
    b.plot(x, m, color=MODEL["mishin1999"], lw=5, zorder=4)
    b.text(.5, 108, f"{P['mishin1999']['usf_uni5']:.0f}", ha="center", va="top", color="#a86c00", fontsize=19, fontweight="bold", zorder=5)
    key(fig, [("line", MODEL["mishin1999"], "Mishin 1999, not edited", {}), ("line", SLIP, "edited copies (number: slip barrier)", {})], x=.44)
    save(fig, "fig2_slip_barrier")


# ---- 3: curves of all published models -----------------------------------
def fig_curves(M, S, curves):
    pub = sorted(S["published"], key=lambda k: -M[k]["growth_strain"])
    e = np.arange(0.0005, 0.1096, 0.0005)
    fig = new("The same void grows at a different strain in each model", "Nine published models at 300 K, mean of three runs. Dots: the void has 1.5 times its starting size.")
    a, b = box(fig, LEFT, .38, "a", "Stress in the crystal"), box(fig, .445, .75, "b", "Size of the void")
    a.set(xlim=(0, 11), ylim=(0, 7.5), xlabel="strain (%)", ylabel="stress along the pull (GPa)")
    b.set(xlim=(0, 11), ylim=(0, 5), xlabel="strain (%)", ylabel="void size / starting size")
    for k in pub:
        c = [v for r, v in curves.items() if r.startswith(f"models_{k}_s")]
        s = np.mean([np.interp(e, d["e"], np.convolve(d["syy"], np.ones(5) / 5, "same")) for d in c], 0)
        first = [np.interp([0, .0025, .005], d["e"], d["vol"]).mean() for d in c]          # as in analyze.py
        v = np.mean([np.interp(e, d["e"], d["vol"]) / f for d, f in zip(c, first)], 0)
        a.plot(100 * e[2:-3], s[2:-3], color=MODEL[k], lw=3.6)
        b.plot(100 * e, v, color=MODEL[k], lw=3.6)
        b.plot(M[k]["growth_strain"], 1.5, "o", ms=13, color=MODEL[k], mec="white", mew=2, zorder=6)
    for ax in (a, b):
        ax.set_xticks([0, 2, 4, 6, 8, 10])
    names(fig, (.768, RIGHT), BOTTOM + .02, TOP - .05, [(MODEL[k], label(k), f"{M[k]['growth_strain']:.2f}") for k in pub], 17)
    fig.text(RIGHT, TOP - .02, "growth strain (%)", fontsize=16.5, color=SOFT, ha="right")
    save(fig, "fig3_curves")


# ---- 4: models against seeds ---------------------------------------------
def fig_spread(M, S, runs):
    pub = sorted(S["published"], key=lambda k: M[k]["growth_strain"])
    fig = new("The model matters, the random seed hardly does", "Nine published models at 300 K. Bars: mean of three runs. White dots: the single runs.")
    for (x0, x1), o, l, t, u, lim, tick, unit in (((.165, .55), "growth_strain", "a", "When the void starts to grow", "growth strain (%)", 10, (0, 2, 4, 6, 8), "%"),
                                                  ((.59, RIGHT), "peak_stress", "b", "Highest stress", "highest stress (GPa)", 9.2, (0, 2, 4, 6, 8), "GPa")):
        ax = box(fig, x0, x1, l, t)
        ax.set(xlabel=u, ylim=(-.6, len(pub) - .4), xlim=(0, lim), yticks=[])
        ax.set_xticks(tick)
        for i, k in enumerate(pub):
            v = [r[o] for r in runs if r["group"] == "models" and r["model"] == k]
            bar(ax, i, M[k][o], MODEL[k], .68)
            ax.plot(v, [i] * len(v), "o", ms=7.5, color="white", mec=INK, mew=1.5, zorder=5)
            ax.annotate(f"{M[k][o]:.2f} {unit}", (max(v), i), (14, 0), textcoords="offset points", va="center", fontsize=18, fontweight="bold")
            if l == "a":
                ax.text(-.018, i, label(k), transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=18.5)
    save(fig, "fig4_models_and_seeds")


# ---- 5: nine properties --------------------------------------------------
SHORT = {"ratio": "slip resistance\n/ shear stress", "surf": "surface energy", "tau_uni5": "slip resistance", "usf_uni5": "slip barrier",
         "Evac": "vacancy energy", "isf_uni5": "stacking fault", "s5": "tension", "G111": "shear stiffness", "d5": "shear stress"}


def fig_nine(S):
    cold = {c["property"]: c for c in S.get("cold", {}).get("correlations", []) if c["outcome"] == "growth_strain"}
    hot = {c["property"]: c for c in S["correlations"] if c["outcome"] == "growth_strain"}
    order = sorted(hot, key=lambda q: abs((cold or hot)[q]["rho"]))
    fig = new("Of nine properties, one ratio orders the models best", "Rank correlation with the growth strain: +1 is the same order, 0 is no relation, −1 is the opposite order.")
    for (x0, x1), d, col, l, t in (((.165, .555), cold, COLD, "a", f"10 K, {len(S.get('cold', {}).get('published', []))} models"),
                                   ((.585, RIGHT), hot, HOT, "b", f"300 K, {len(S['published'])} models")):
        ax = box(fig, x0, x1, l, t)
        ax.set(xlim=(-1.42, 1.42), ylim=(-.6, len(order) - .4), xlabel="rank correlation", yticks=[])
        ax.set_xticks([-1, -.5, 0, .5, 1], ["−1", "−0.5", "0", "0.5", "1"])
        for i, q in enumerate(order):
            if l == "a":
                ax.text(-.018, i, SHORT[q], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=18, linespacing=1.05,
                        fontweight="bold" if q == "ratio" else "normal")
            if q not in d:
                continue
            r, lo, hi = d[q]["rho"], d[q]["loo_min"], d[q]["loo_max"]
            bar(ax, i, r, col, .66, 1 if q == "ratio" else .42)
            ax.plot([lo, hi], [i, i], color=INK, lw=2.4, solid_capstyle="butt", zorder=4)
            ax.plot([lo, hi], [i, i], "|", color=INK, ms=11, mew=2.4, zorder=4)
            end = max(hi, r, 0) if r >= 0 else min(lo, r, 0)
            ax.annotate(f"{r:+.2f}".replace("-", "−"), (end, i), (9 if r >= 0 else -9, 0), textcoords="offset points", va="center",
                        ha="left" if r >= 0 else "right", fontsize=20 if q == "ratio" else 17, fontweight="bold" if q == "ratio" else "normal", color=col if q == "ratio" else INK)
    key(fig, [("range", INK, "how far the value moves when any one model is left out", {})], x=.165)
    save(fig, "fig5_nine_properties")


# ---- 6: published models, barrier alone and ratio ------------------------
def tag(ax, pts, where, size=17):
    """Write names at chosen offsets (points); far ones get a thin leader."""
    for k, (x, y) in pts.items():
        dx, dy, ha = where.get(k, (14, 0, "left"))
        far = np.hypot(dx, dy) > 27
        ax.annotate(label(k), (x, y), (dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=size, zorder=8,
                    arrowprops=dict(arrowstyle="-", color=MODEL[k], lw=1.6, shrinkA=1, shrinkB=9) if far else None)


def fig_published(P, M, S, runs):
    K = {r["model"]: r["growth_strain"] for r in runs if r["group"] == "cold"}
    pub = [k for k in models("published") if k in K]
    if len(pub) < 4:
        return
    fig = new("The slip barrier alone is not enough, the ratio gives the order", "The 11 published models at 10 K. Further up means that the void grows later.")
    where = {"usf_uni5": {"mendelev2008": (-14, 0, "right"), "sturgeon2000": (-14, 0, "right"), "angelo1995": (0, 23, "center"), "zhakhovsky2009": (-14, 0, "right"),
                          "zope2003": (-26, -24, "right"), "ercolessi1994": (-24, -46, "center"), "liu2004": (14, 0, "left")},
             "ratio": {"mendelev2008": (-14, 0, "right"), "ercolessi1994": (-14, 0, "right"), "sturgeon2000": (52, 10, "left"), "zope2003": (-4, -46, "center"),
                       "winey2009": (52, -14, "left"), "angelo1995": (0, 23, "center"), "liu2004": (-14, 0, "right")}}
    for (x0, x1), q, l, t, xl in (((LEFT, .505), "usf_uni5", "a", "Slip barrier alone", "slip barrier (mJ/m²)"),
                                  ((.545, RIGHT), "ratio", "b", "Slip resistance / shear stress", "ratio (log scale)")):
        ax = box(fig, x0, x1, l, t)
        c = next(c for c in S["cold"]["correlations"] if c["outcome"] == "growth_strain" and c["property"] == q)
        ax.set(xlabel=xl, ylim=(5.2, 9.5), yticks=[6, 7, 8, 9], xlim=(-8, 222))
        if q == "ratio":
            ax.set(xscale="log", xlim=(.3, 3.7), yticklabels=[])
            ax.set_xticks([.5, 1, 2, 3], ["0.5", "1", "2", "3"])
            ax.minorticks_off()
        else:
            ax.set_ylabel("growth strain at 10 K (%)")
        pts = {k: (P[k][q], K[k]) for k in pub}
        for k, (x, y) in pts.items():
            ax.plot(x, y, "o", ms=17, color=MODEL[k], mec="white", mew=2, zorder=5)
        tag(ax, pts, where[q])
        ax.text(.965, .155, f"{c['rho']:+.2f}", transform=ax.transAxes, ha="right", va="center", fontsize=40, fontweight="bold", color=COLD if q == "ratio" else SOFT)
        ax.text(.965, .06, "rank correlation", transform=ax.transAxes, ha="right", va="center", fontsize=18, color=SOFT)
    save(fig, "fig6_published_models")


# ---- 7: the controlled test ----------------------------------------------
def fig_edited(P, M, S, runs):
    fig = new("Changing one property at a time shows what counts", "Copies of the Mishin 1999 model. Hollow points: the model before editing.")
    w, gap = .2115, .018
    for i, (fam, q, t, verdict, xl, xt, extra) in enumerate((
            ("usf_", "usf_uni5", "Higher slip barrier", "grows later", "slip barrier\n(mJ/m²)", (100, 150, 200), ""),
            ("drive_", "d5", "More shear stress", "grows earlier", "shear stress at\n5 % strain (GPa)", (1.5, 2, 2.5, 3), "at 10 K; tension rises too"),
            ("tension_", "s5", "More tension", "grows earlier", "tension at\n5 % strain (GPa)", (4.5, 5, 5.5, 6), "tested at 10 K only"),
            ("surf_", "surf", "More surface energy", "small effect", "surface energy\n(mJ/m²)", (800, 1000, 1200), ""))):
        x0 = LEFT + i * (w + gap)
        ax = box(fig, x0, x0 + w, "abcd"[i], t, y0=.215, size=21)
        ax.set(ylim=(5.3, 10.8), yticks=[6, 7, 8, 9, 10], xlabel=xl)
        if i:
            ax.set_yticklabels([])
        for groups, col, mk, ls in ((("cold",), COLD, "o", "-"), (("models", "edited"), HOT, "D", (0, (2.2, 1.3)))):
            rr = [r for r in runs if r["group"] in groups and (r["model"] == "mishin1999" or r["model"].startswith(fam))]
            ks = sorted({r["model"] for r in rr}, key=lambda k: P[k][q])
            if len(ks) < 2:
                continue
            x, y = [P[k][q] for k in ks], [np.mean([r["growth_strain"] for r in rr if r["model"] == k]) for k in ks]
            ax.plot(x, y, color=col, lw=4.4, ls=ls, zorder=3)
            ax.plot(x, y, mk, ms=14.5 if mk == "o" else 13, color=col, mec="white", mew=1.8, zorder=4)
            j = ks.index("mishin1999")
            ax.plot(x[j], y[j], mk, ms=14 if mk == "o" else 12.5, mfc="white", mec=col, mew=3.6, zorder=5)
            if mk == "o":
                pad = (max(x) - min(x)) * .13
                ax.set_xlim(min(x) - pad, max(x) + pad)
        ax.set_xticks(xt)
        ax.text(.5, .135, verdict, transform=ax.transAxes, ha="center", va="center", color=COLD if i < 3 else SOFT, fontsize=25, fontweight="bold")
        ax.text(.5, .055, extra, transform=ax.transAxes, ha="center", va="center", color=SOFT, fontsize=16)
        if not i:
            ax.set_ylabel("growth strain (%)")
    key(fig, [("o", COLD, "10 K (clean test)", dict(ms=14)), ("D", HOT, "300 K (heat blurs the edits)", dict(ms=13))], x=LEFT)
    save(fig, "fig7_edited_models")


# ---- 8: one curve for edited and published models ------------------------
def fig_one_curve(P, S, runs):
    if "curve" not in S.get("cold", {}):
        return
    K = {r["model"]: r["growth_strain"] for r in runs if r["group"] == "cold"}
    fam = (("published models", [k for k in K if models()[k]["kind"] == "published"], "#9db2d6", "o", 15),
           ("slip barrier edited", [k for k in K if k.startswith("usf_")], SLIP, "D", 14),
           ("shear stress edited", [k for k in K if k.startswith("drive_")], SHEAR, "s", 14.5),
           ("only tension edited", [k for k in K if k.startswith("tension_")], TENSION, "^", 16.5))
    fig = new("With the stress at the void’s edge, the edited copies fall near one line", "All at 10 K. Line: fit to the slip barrier copies only. Copies with an edited surface energy are left out.")
    note = {"ratio": {"mendelev2008": (-16, 0, "right"), "zhou2004": (15, 0, "left")}, "ratio_edge": {"mendelev2008": (0, -27, "center"), "zhou2004": (0, -27, "center")}}
    for (x0, x1), q, c, lim, tick, l, t, xl in (
            ((LEFT, .505), "ratio", "curve", (.42, 3.6), (.5, 1, 2, 3), "a", "Ratio from the plan", "slip resistance / shear stress (log scale)"),
            ((.545, RIGHT), "ratio_edge", "curve_edge", (.085, 1.45), (.1, .2, .5, 1), "b", "Ratio with the edge stress", "slip resistance / stress at the void edge (log)")):
        ax = box(fig, x0, x1, l, t)
        ax.set(xscale="log", xlim=lim, ylim=(4.8, 11.2), xlabel=xl, yticks=[5, 6, 7, 8, 9, 10, 11])
        ax.set_xticks(tick, [f"{v:g}" for v in tick])
        ax.minorticks_off()
        L = S["cold"][c]["fit"]
        g = np.geomspace(*lim, 400)
        line = L["intercept"] + L["slope"] * np.log(g)
        ax.plot(g, line, color=SLIP, lw=4.5, alpha=.45, zorder=2)
        for _, ks, col, mk, ms in fam:
            ax.plot([P[k][q] for k in ks], [K[k] for k in ks], mk, ms=ms, color=col, mec="white", mew=1.8, zorder=4 if mk != "o" else 3)
        for k, (dx, dy, ha) in note[q].items():
            ax.annotate(label(k), (P[k][q], K[k]), (dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=17, color=SOFT)
        if q == "ratio":
            ax.set_ylabel("growth strain at 10 K (%)")
        else:
            ax.set_yticklabels([])
    key(fig, [(mk, col, n, dict(ms=ms - 1)) for n, _, col, mk, ms in fam], x=LEFT)
    save(fig, "fig8_one_curve")


# ---- 9: checks -----------------------------------------------------------
def fig_checks(M, S):
    c = S["checks"]["rate_1e10"]["growth_strain"]
    if len(c) < 3:
        return
    ks = sorted((k for k in c if k in S["published"]), key=lambda k: M[k]["growth_strain"])
    slow, big = S["checks"]["rate_1e9"]["growth_strain"], S["checks"]["box_n40"]["growth_strain"]
    fig = new("Pulling twice as fast keeps the order of the models", "Slower pulling and a larger box bring growth forward. In the larger box Mishin and Mendelev change places.")
    ax = box(fig, .165, RIGHT)
    fig.text(.165, TOP + .022, "When the void starts to grow, at 300 K", fontsize=22, fontweight="bold")
    ax.set(xlabel="growth strain (%)", ylim=(-.6, len(ks) - .4), xlim=(5.95, 8.75), yticks=[])
    ax.set_xticks([6, 6.5, 7, 7.5, 8, 8.5])
    for i, k in enumerate(ks):
        if i % 2 == 0:
            ax.axhspan(i - .5, i + .5, color=BAND, lw=0, zorder=0)
        ax.text(-.012, i, label(k), transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=18.5)
        for v, mk, ms, fill in ((c.get(k), ">", 17, True), (slow.get(k), "<", 16, False), (big.get(k), "s", 15, False), (M[k]["growth_strain"], "o", 19, True)):
            if v is not None:
                ax.plot(v, i, mk, ms=ms, color=MODEL[k] if fill else "white", mec="white" if fill else MODEL[k], mew=1.8 if fill else 3.4, zorder=4,
                        alpha=.55 if mk == ">" else 1)
    key(fig, [("o", SOFT, "main runs", dict(ms=17)), (">", "#a4abbb", "2 times faster", dict(ms=16)), ("<", "white", "5 times slower", dict(ms=14, mec=SOFT, mew=3)),
              ("s", "white", "box with 4 times more atoms", dict(ms=13, mec=SOFT, mew=3))], x=.165)
    save(fig, "fig9_checks")


def make_all(P, M, S, runs, curves):
    fig_slices(curves)
    fig_fault(P)
    fig_curves(M, S, curves)
    fig_spread(M, S, runs)
    fig_nine(S)
    fig_published(P, M, S, runs)
    fig_edited(P, M, S, runs)
    fig_one_curve(P, S, runs)
    fig_checks(M, S)
    print("figures are in", FIG)
