"""Draw the atoms at chosen strains from the dump file of simulation/input_Al.lmp.

    python scripts/plot_snapshots.py output/void_Al.dump output/snapshots.png
        Your own run. The atoms in the picture are also saved next to it (atoms.npz).

    python scripts/plot_snapshots.py
        Redraw results/corrected_run/snapshots.png from the saved atoms.

Looking down the z axis at one unit cell of thickness in the middle of the box:
  top      sigma_yy of each atom, averaged with its neighbors
  bottom   crystal structure from common neighbor analysis: perfect (FCC)
           crystal, stacking fault or twin (HCP), or other (defects, surfaces)
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from plot_style import BROKEN, CRYSTAL, INK, SLIP, STRESS, balls, key, new, save, box

CUTOFF = 5.0    # A, neighbors used when averaging the per-atom stress
LIMIT = 12      # GPa, end of the color scale
NAMES = [(CRYSTAL, "perfect crystal"), (BROKEN, "void surface or disorder"), (SLIP, "slipped (stacking fault)")]
CORRECTED = Path(__file__).resolve().parents[1] / "results" / "corrected_run"


def read(path, steps):
    """Return {step: (box, columns x y z syy)} for the wanted steps."""
    out = {}
    with open(path) as f:
        while f.readline():
            step = int(f.readline())
            f.readline()
            n = int(f.readline())
            f.readline()
            box = np.array([f.readline().split()[:2] for _ in range(3)], float)
            f.readline()
            if step in steps:
                out[step] = box, np.loadtxt(f, usecols=(2, 3, 4, 5), max_rows=n)
            else:
                for _ in range(n):
                    f.readline()
    return out


def structure(pos, box, chosen):
    """1 = FCC, 2 = HCP, 0 = other, for the chosen atoms (common neighbor analysis, adaptive cutoff)."""
    size = box[:, 1] - box[:, 0]
    p = pos - box[:, 0]
    period = np.array([size[0], 0, size[2]])                # free surfaces along y
    p[:, [0, 2]] %= size[[0, 2]]
    tree = cKDTree(p, boxsize=period)
    d, nb = tree.query(p[chosen], 13)
    d, nb = d[:, 1:], nb[:, 1:]
    cut = d.mean(1) * (1 + np.sqrt(2)) / 2
    v = p[nb] - p[chosen][:, None]
    v[..., 0] -= size[0] * np.round(v[..., 0] / size[0])
    v[..., 2] -= size[2] * np.round(v[..., 2] / size[2])
    bond = np.linalg.norm(v[:, :, None] - v[:, None], axis=-1) < cut[:, None, None]
    bond[:, range(12), range(12)] = False
    fcc = np.zeros(len(chosen), int)
    hcp = np.zeros(len(chosen), int)
    for i in range(12):
        shared = bond[:, i]                                  # neighbors that atom and neighbor i share
        inner = bond & shared[:, :, None] & shared[:, None]  # bonds among them
        degree = inner.sum(2)
        ok = (shared.sum(1) == 4) & (degree.sum(1) == 4)     # 4 shared, 2 bonds
        fcc += ok & (degree.max(1) == 1)                     # the two bonds are apart: 421
        hcp += ok & (degree.max(1) == 2)                     # the two bonds touch: 422
    near = (d < cut[:, None]).all(1)
    return np.where(near & (fcc == 12), 1, np.where(near & (fcc == 6) & (hcp == 6), 2, 0))


def slice_atoms(box, a):
    """Atoms of the middle slice: x, y (nm from the center), depth (A), averaged stress (GPa), structure."""
    pos, syy = a[:, :3], a[:, 3]
    depth = np.abs(pos[:, 2] - box[2].mean())
    show = np.flatnonzero(depth < 2.1)
    near = depth < 2.1 + CUTOFF
    groups = cKDTree(pos[near]).query_ball_point(pos[show], CUTOFF)
    values = syy[near]
    return dict(x=(pos[show, 0] - box[0].mean()) / 10, y=(pos[show, 1] - box[1].mean()) / 10, z=pos[show, 2] - box[2].mean(),
                stress=np.array([values[g].mean() for g in groups]), kind=structure(pos, box, show))


def frame(ax, view):
    """Set the visible part (half width, half height in nm; None: fill the panel). Return the size of an atom."""
    p = ax.get_position()
    w, h = p.width * 16, p.height * 9
    hx, hy = view
    hy = hy or hx * h / w
    ax.set(xlim=(-hx, hx), ylim=(-hy, hy), aspect="equal")
    ax.set_xticks([])
    ax.set_yticks([])
    return (.29 * w * 72 / (2 * hx)) ** 2                   # 0.29 nm between neighbors


def draw(ax, d, strain, colors, view):
    size = frame(ax, view)
    order = np.argsort(d[f"kind{strain:g}"] != 1, kind="stable")
    balls(ax, d[f"x{strain:g}"][order], d[f"y{strain:g}"][order], d[f"z{strain:g}"][order], colors[order], size, edge=.8)


def draw_structure(ax, d, strain, view):
    kind = d[f"kind{strain:g}"]
    draw(ax, d, strain, np.array([BROKEN, CRYSTAL, SLIP])[kind], view)


def draw_stress(ax, d, strain, view):
    draw(ax, d, strain, STRESS(.5 + d[f"stress{strain:g}"] / (2 * LIMIT))[:, :3], view)


def picture(d, strains, path, headline):
    fig = new(headline, "One slice through the crystal. The grips at the top and the bottom pull it apart along the vertical direction.")
    n, x0, x1, gap = len(strains), .03, .975, .014
    w = (x1 - x0 - gap * (n - 1)) / n
    half = max(np.abs(d[f"y{s:g}"]).max() for s in strains) + .45
    hx = max(np.abs(d[f"x{s:g}"]).max() for s in strains) + .35
    h = w * 16 * half / hx / 9
    top, low = .77, .77 - h - .068
    for i, s in enumerate(strains):
        x = x0 + i * (w + gap)
        draw_stress(box(fig, x, x + w, "abcdefgh"[i], f"{s:g} %: stress", y0=top - h, y1=top, size=20, gap=.016), d, s, (hx, half))
        draw_structure(box(fig, x, x + w, "abcdefgh"[i + n], f"{s:g} %: structure", y0=low - h, y1=low, size=20, gap=.016), d, s, (hx, half))
    y = .145
    ax = fig.add_axes([x0, y - .004, 10 / (2 * hx) * w, .008], facecolor=INK)
    ax.set(xticks=[], yticks=[])
    fig.text(x0 + 10 / (2 * hx) * w + .008, y, "10 nm", fontsize=18.5, va="center")
    cax = fig.add_axes([.50, y - .013, .30, .026])
    cax.imshow(STRESS(np.linspace(0, 1, 256))[None], extent=(-LIMIT, LIMIT, 0, 1), aspect="auto")
    cax.set(yticks=[], xticks=[-LIMIT, 0, LIMIT], xticklabels=[f"−{LIMIT}", "0", f"+{LIMIT} GPa"])
    cax.tick_params(length=4, pad=4, labelsize=17)
    fig.text(.49, y, "stress: pressed together", fontsize=18.5, ha="right", va="center")
    fig.text(.81, y, "pulled apart", fontsize=18.5, va="center")
    key(fig, [("o", c, t, {}) for c, t in NAMES], x=x0)
    save(fig, Path(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dump", nargs="?")
    parser.add_argument("picture", nargs="?")
    parser.add_argument("--strain", type=float, nargs="+", default=[0, 5, 10, 15], help="four strain levels to draw, in percent")
    parser.add_argument("--rate", type=float, default=0.01, help="strain rate, 1/ps")
    parser.add_argument("--dt", type=float, default=0.001, help="time step, ps")
    args = parser.parse_args()

    if args.dump is None:
        picture(np.load(CORRECTED / "atoms.npz"), [0, 5, 10, 15], CORRECTED / "snapshots.png", "Slip bands spread from the void as the crystal is pulled")
        print("wrote", CORRECTED / "snapshots.png")
        return
    out = Path(args.picture or "snapshots.png")
    steps = {s: round(s / 100 / args.rate / args.dt) for s in dict.fromkeys(args.strain + [8])}
    data = read(args.dump, set(steps.values()))
    missing = [s for s in args.strain if steps[s] not in data]
    if missing:
        raise SystemExit(f"No snapshot at {missing} % strain in {args.dump}")
    d = {}
    for s, k in steps.items():
        if k in data:
            part = slice_atoms(*data[k])
            d.update({f"{name}{s:g}": v.astype(np.int8 if name == "kind" else np.float32) for name, v in part.items()})
            kind = part["kind"]
            print(f"{s:g} %: void or defect {np.sum(kind == 0)}, stacking fault {np.sum(kind == 2)}, perfect {np.sum(kind == 1)} atoms in the slice")
    np.savez_compressed(out.with_name("atoms.npz"), **d)
    picture(d, args.strain, out, "The crystal while it is pulled")
    print("wrote", out)


if __name__ == "__main__":
    main()
