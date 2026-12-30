"""Draw the atoms at chosen strains from the dump file of simulation/input_Al.lmp.

    pip install ovito
    python scripts/plot_snapshots.py output/void_Al.dump output/snapshots.png

Looking down the z axis at one unit cell of thickness in the middle of the box:
  top row     sigma_yy of each atom, averaged with its neighbors
  bottom row  local structure from OVITO's common neighbor analysis:
              FCC crystal, HCP (stacking fault or twin), or other (defects,
              void surfaces)
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from ovito.io import import_file
from ovito.modifiers import CommonNeighborAnalysisModifier
from scipy.spatial import cKDTree

parser = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("dump")
parser.add_argument("picture")
parser.add_argument("--strain", type=float, nargs="+", default=[0, 5, 10, 15],
                    help="strain levels to draw, in percent")
parser.add_argument("--rate", type=float, default=0.01, help="strain rate, 1/ps")
parser.add_argument("--dt", type=float, default=0.001, help="time step, ps")
args = parser.parse_args()

CUTOFF = 5.0    # A, neighbors used when averaging the per-atom stress
LIMIT = 12      # GPa, end of the color scale
COLORS = {1: "#b9d9b9", 2: "#ec4647"}   # OVITO type ids: 1 = FCC, 2 = HCP
OTHER = "#4a4a4a"

pipeline = import_file(args.dump)
pipeline.modifiers.append(CommonNeighborAnalysisModifier())

frames = {}
for i in range(pipeline.source.num_frames):
    step = pipeline.source.compute(i).attributes["Timestep"]
    frames[round(100 * step * args.dt * args.rate, 6)] = i
missing = [s for s in args.strain if s not in frames]
if missing:
    raise SystemExit(f"No snapshot at {missing} %. Available: {sorted(frames)}")

n = len(args.strain)
data = pipeline.compute(frames[max(args.strain)])
lx, ly = data.cell[0, 0], data.cell[1, 1]
fig, axes = plt.subplots(2, n, figsize=(4.6 * n, 2 * 4.6 * ly / lx + 0.9),
                         squeeze=False, layout="constrained")
size = (4.6 * 72 / lx * 3.1) ** 2       # marker area for atoms 3.1 A wide

for column, strain in enumerate(args.strain):
    data = pipeline.compute(frames[strain])
    pos = np.array(data.particles.positions)
    syy = np.array(data.particles["v_syy"])
    kind = np.array(data.particles["Structure Type"])
    lz = data.cell[2, 2]
    zmid = data.cell[2, 3] + lz / 2
    near = np.abs(pos[:, 2] - zmid) < 2.1 + CUTOFF
    show = np.abs(pos[:, 2] - zmid) < 2.1
    tree = cKDTree(pos[near])
    groups = tree.query_ball_point(pos[show], CUTOFF)
    values = syy[near]
    mean = np.array([values[g].mean() for g in groups])
    x = pos[show, 0]
    y = pos[show, 1] - (data.cell[1, 3] + data.cell[1, 1] / 2)

    a, b = axes[:, column]
    dots = a.scatter(x, y, c=mean, s=size, cmap="RdBu_r", vmin=-LIMIT, vmax=LIMIT,
                     linewidths=0, rasterized=True)
    b.scatter(x, y, c=[COLORS.get(k, OTHER) for k in kind[show]], s=size,
              linewidths=0, rasterized=True)
    a.set_title(f"{strain:g}% strain", fontsize=13)
    for ax in (a, b):
        ax.set(xlim=(0, lx), ylim=(-ly / 2 - 3, ly / 2 + 3), aspect="equal",
               xticks=[], yticks=[])

bar = fig.colorbar(dots, ax=axes[0], pad=0.01, aspect=12)
bar.set_label("σyy (GPa), tension +", fontsize=12)
fig.legend(handles=[
    Line2D([], [], marker="o", ls="", ms=9, color=c, label=t) for c, t in
    ((COLORS[1], "FCC crystal"), (COLORS[2], "HCP (stacking fault or twin)"),
     (OTHER, "Other (defect or surface)"))],
    loc="outside lower center", ncol=3, frameon=False, fontsize=12)
fig.savefig(args.picture, dpi=130)
print("wrote", args.picture)
