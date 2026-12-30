"""Show the shock waves in a run of the ORIGINAL input.

    python scripts/plot_stress_wave.py crack_Al.dump stress_wave.png
        From the dump file. The curves are also saved next to the picture (stress_wave.csv).

    python scripts/plot_stress_wave.py
        Redraw results/original_run/rerun_check/stress_wave.png from the saved curves.

The average sigma_yy is plotted along the pulling direction at a few times.
Atoms within a quarter box length of the void center (along x) are left out.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from plot_style import LEFT, ORIGINAL, SOFT, box, glow, new, save

STEPS = (500, 1000, 2000)
VOLUME = 4.05 ** 3 / 4 * 1.0e4      # atomic volume (A^3) times bar per GPa
SAVED = Path(__file__).resolve().parents[1] / "results" / "original_run" / "rerun_check"
Y, S = "Position along the pull (nm)", "Stress yy (GPa)"


def frames(path, last):
    """Yield step, y limits of the box, and the lines of the atoms."""
    with open(path) as f:
        while f.readline():
            step = int(f.readline())
            f.readline()
            n = int(f.readline())
            f.readline()
            box = [f.readline().split() for _ in range(3)]
            f.readline()
            rows = [f.readline() for _ in range(n)]
            if step > last:
                return
            yield step, float(box[1][0]), float(box[1][1]), rows


def curves(path):
    out = []
    for step, lo, hi, rows in frames(path, max(STEPS)):
        if step not in STEPS:
            continue
        d = np.loadtxt(rows, usecols=(1, 2, 3, 6))
        d = d[(np.abs(d[:, 1] - 0.5) > 0.25) & (d[:, 0] == 1)]
        y = d[:, 2] * (hi - lo)
        edges = np.linspace(y.min(), y.max() + 1e-6, 31)
        which = np.digitize(y, edges) - 1
        mean = [d[which == k, 3].mean() / VOLUME for k in range(30)]
        out.append(pd.DataFrame({"Time (ps)": step / 1000, Y: (edges[1:] + edges[:-1]) / 2 / 10, S: mean}))
    return pd.concat(out)


def picture(df, path):
    fig = new("Two shock waves met in the middle of the crystal", "Original run: the grips started at full speed, 4 times too fast. Stress along the crystal at three times.")
    titles = {.5: "0.5 ps: waves start", 1: "1 ps: waves move in", 2: "2 ps: waves meet"}
    w, gap = .28, .03
    for i, (t, d) in enumerate(df.groupby("Time (ps)")):
        x = LEFT + i * (w + gap)
        ax = box(fig, x, x + w, "abc"[i], titles[t])
        top = d[S].max()
        ax.set(xlim=(0, 25), ylim=(-1, 19.5), xticks=[0, 10, 20], yticks=[0, 5, 10, 15], xlabel="position along the pull (nm)")
        ax.set_ylabel("stress (GPa)") if i == 0 else ax.set_yticklabels([])
        glow(ax, d[Y], d[S], ORIGINAL, strength=.25 + .5 * top / 14)
        ax.plot(d[Y], d[S], color=ORIGINAL, lw=4.6, zorder=4)
        mid = (d[Y].min() + d[Y].max()) / 2
        if t < 2:
            left, right = d[d[Y] < mid], d[d[Y] > mid]
            for part, sign in ((left, 1), (right, -1)):
                p = part.loc[part[S].idxmax()]
                x1 = p[Y] + sign * 5.2 if t < 1 else mid - sign * .9
                ax.annotate("", (x1, p[S] + 1.3), (p[Y], p[S] + 1.3), arrowprops=dict(arrowstyle="-|>", color=ORIGINAL, lw=4, mutation_scale=30, shrinkA=0, shrinkB=0))
        ax.text(.5, .945, f"{top:.1f} GPa", transform=ax.transAxes, ha="center", va="top", color=ORIGINAL, fontsize=32, fontweight="bold")
        ax.text(.5, .855, "highest stress", transform=ax.transAxes, ha="center", va="top", color=SOFT, fontsize=18)
    save(fig, Path(path))


if __name__ == "__main__":
    if len(sys.argv) == 3:
        df = curves(sys.argv[1])
        df.round(4).to_csv(Path(sys.argv[2]).with_name("stress_wave.csv"), index=False)
        picture(df, sys.argv[2])
    else:
        picture(pd.read_csv(SAVED / "stress_wave.csv"), SAVED / "stress_wave.png")
