"""One look for every figure: 2400 x 1350 pixels, closed boxes, no gridlines, strong colors.

A color always means the same thing: every model has its own color, 10 K is blue,
300 K is red, slip is magenta, edited shear stress is green, edited tension is navy,
the original simulation is violet.
"""
import logging

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import Polygon

INK, SOFT, BAND, PALE = "#14213d", "#5c6784", "#eef3fb", "#c3cde0"
COLD, HOT = "#1668e3", "#f4502c"
ORIGINAL = "#7b3ff2"                                      # the original simulation
SLIP, SHEAR, TENSION = "#c4147e", "#0a9d6c", INK
ACCENT = "#2f6fd0"
MODEL = {"zhou2004": "#7d8296", "angelo1995": "#b36ad9", "voterchen1987": "#5b2a86", "liu2004": "#2455c9", "zope2003": "#1a9be0",
         "ercolessi1994": "#0ba39c", "winey2009": "#64ab2e", "mishin1999": "#efa00b", "sturgeon2000": "#f0741a", "mendelev2008": "#e23a2e",
         "zhakhovsky2009": "#a81650", "nitol_rann": INK}
CRYSTAL, BROKEN = "#a9cdf5", "#1d2a4a"                    # atoms: perfect crystal, surface or disorder
STRESS = LinearSegmentedColormap.from_list("stress", ["#0b3c8c", "#3f8ee8", "#c6defa", "#e8ecf3", "#ffd2b8", "#f4682f", "#9c0f1f"])

TOP, BOTTOM, LEFT, RIGHT = .765, .175, .075, .975         # the same frame in every figure
plt.rcParams.update({
    "font.family": ["Inter", "Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 19, "text.color": INK,
    "axes.labelcolor": INK, "axes.edgecolor": INK, "axes.linewidth": 1.8, "axes.labelsize": 20, "axes.labelpad": 8, "axes.grid": False,
    "xtick.color": INK, "ytick.color": INK, "xtick.labelsize": 18, "ytick.labelsize": 18, "xtick.major.size": 6, "ytick.major.size": 6,
    "xtick.major.width": 1.6, "ytick.major.width": 1.6, "ytick.alignment": "center", "lines.solid_capstyle": "round", "lines.dash_capstyle": "round",
})
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # a missing font is not a problem


def new(headline, sub):
    """Empty 16 x 9 inch figure with the message on top."""
    fig = plt.figure(figsize=(16, 9), dpi=150, facecolor="white")
    fig.text(.03, .928, headline, fontsize=29, fontweight="bold", va="baseline")
    fig.text(.03, .876, sub, fontsize=19.5, color=SOFT, va="baseline")
    return fig


def box(fig, x0, x1, letter=None, title="", y0=BOTTOM, y1=TOP, size=22, gap=.022):
    ax = fig.add_axes([x0, y0, x1 - x0, y1 - y0])
    if letter:
        fig.text(x0, y1 + gap, letter, fontsize=size + 1, fontweight="bold", color=ACCENT, va="baseline")
        fig.text(x0 + .021, y1 + gap, title, fontsize=size, fontweight="bold", va="baseline")
    return ax


def save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor="white")          # no cropping: every file has 2400 x 1350 pixels
    plt.close(fig)


def fade(color, t):
    """Mix a color with white: t = 1 is the full color."""
    c = np.array(to_rgb(color))
    return np.asarray(t)[..., None] * c + 1 - np.asarray(t)[..., None]


def glow(ax, x, y, color, base=0, strength=.62, zorder=1):
    """Fill under a curve that fades out toward the axis."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    lim = ax.axis()
    top = y.max()
    im = ax.imshow(fade(color, np.linspace(.03, strength, 256))[:, None], extent=(x.min(), x.max(), base, top), origin="lower", aspect="auto", zorder=zorder)
    im.set_clip_path(Polygon(np.c_[np.r_[x[0], x, x[-1]], np.r_[base, np.maximum(y, base), base]], transform=ax.transData))
    ax.axis(lim)


def bar(ax, y, value, color, height=.62, strong=1.0):
    """Horizontal bar from zero with a color gradient."""
    lim = ax.axis()
    t = np.linspace(.22, 1, 256) * strong
    e = (0, value, y - height / 2, y + height / 2)
    ax.imshow(fade(color, t)[None], extent=e, aspect="auto", zorder=2, interpolation="bilinear")
    ax.axis(lim)


def balls(ax, x, y, z, colors, size, shine=1.0, edge=1.0):
    """Atoms as shaded balls, drawn from the back to the front. The upper ones get a highlight."""
    colors = np.array([to_rgb(c) for c in colors])
    o = np.argsort(z, kind="stable")
    x, y, z, colors = np.asarray(x)[o], np.asarray(y)[o], np.asarray(z)[o], colors[o]
    ax.scatter(x, y, s=size, c=colors, edgecolors=colors * .62, lw=np.sqrt(size) * .07 * edge, rasterized=True)
    up = z > z.max() - 2.6
    d = np.sqrt(size) / 72 * .16
    tr = ax.transData + matplotlib.transforms.ScaledTranslation(-d, d, ax.figure.dpi_scale_trans)
    ax.scatter(x[up], y[up], s=size * .10, c=1 - (1 - colors[up]) * .25, lw=0, alpha=shine, rasterized=True, transform=tr)


def arrow(ax, text, at, to, color=INK, size=18.5, **kw):
    ax.annotate(text, at, to, color=color, fontsize=size, ha=kw.pop("ha", "center"), va=kw.pop("va", "center"), linespacing=1.25,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2, shrinkA=3, shrinkB=4, mutation_scale=18), zorder=9, **kw)


def key(fig, items, y=.032, x=.03, step=None, size=18.5):
    """Row of marker + text under the panels: (marker, color, text, extra marker settings)."""
    ax = fig.add_axes([0, 0, 1, .07])
    ax.set(xlim=(0, 1), ylim=(0, .07))
    ax.axis("off")
    r = fig.canvas.get_renderer()
    for mk, col, text, kw in items:
        if mk == "line":
            ax.plot([x, x + .022], [y, y], color=col, lw=4, **kw)
            tx = x + .029
        elif mk == "range":
            ax.plot([x, x + .026], [y, y], color=col, lw=2.6, solid_capstyle="butt")
            ax.plot([x, x + .026], [y, y], "|", color=col, ms=13, mew=2.6)
            tx = x + .036
        else:
            ax.plot(x + .006, y, mk, ms=kw.pop("ms", 13), color=col, mec=kw.pop("mec", "white"), mew=kw.pop("mew", 1.2), **kw)
            tx = x + .019
        t = ax.text(tx, y, text, va="center", fontsize=size)
        x = tx + t.get_window_extent(r).width / fig.bbox.width + .028
