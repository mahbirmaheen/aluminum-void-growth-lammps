"""Show the stress waves in a run of the ORIGINAL input.

    python scripts/plot_stress_wave.py crack_Al.dump stress_wave.png

The average sigma_yy is plotted along the pulling direction at a few times.
Atoms within a quarter box length of the void center (along x) are left out.
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

STEPS = (500, 1000, 2000)
COLORS = ("#84b9f3", "#257de0", "#0e3d7e")
VOLUME = 4.05 ** 3 / 4 * 1.0e4      # atomic volume (A^3) times bar per GPa


def frames(path, last):
    """Yield step, y limits of the box, and columns type, xs, ys, stress_yy."""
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


fig, ax = plt.subplots(figsize=(7.2, 4.6), layout="constrained")
for step, lo, hi, rows in frames(sys.argv[1], max(STEPS)):
    if step not in STEPS:
        continue
    d = np.loadtxt(rows, usecols=(1, 2, 3, 6))
    d = d[(np.abs(d[:, 1] - 0.5) > 0.25) & (d[:, 0] == 1)]
    y = d[:, 2] * (hi - lo)
    edges = np.linspace(y.min(), y.max() + 1e-6, 31)
    which = np.digitize(y, edges) - 1
    mean = [d[which == k, 3].mean() / VOLUME for k in range(30)]
    ax.plot((edges[1:] + edges[:-1]) / 2 / 10, mean, lw=2,
            color=COLORS[STEPS.index(step)], label=f"{step / 1000:g} ps")
ax.set_xlabel("Position along the pulling direction, y (nm)", fontsize=12)
ax.set_ylabel("Average σyy (GPa), tension +", fontsize=12)
ax.tick_params(direction="in", top=True, right=True, labelsize=11)
ax.legend(frameon=False, fontsize=11, title="Time after the grips start")
fig.savefig(sys.argv[2], dpi=200)
