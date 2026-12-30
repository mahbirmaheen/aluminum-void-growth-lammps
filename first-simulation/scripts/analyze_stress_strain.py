"""Turn the LAMMPS stress-strain output into a CSV, a short summary and a plot.

Usage (from the folder first-simulation):

    python scripts/analyze_stress_strain.py
        Rebuild the tables of both runs, results/comparison.png and
        results/corrected_run/stress_strain.png.

    python scripts/analyze_stress_strain.py output/stress_strain.txt
        Analyze your own run. The files are written next to the input file.

Stress is positive in tension and is never replaced by its absolute value.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from plot_style import ORIGINAL as VIOLET
from plot_style import HOT, INK, LEFT, RIGHT, SOFT, TOP, arrow, box, glow, key, new, save

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "results" / "original_run"
CORRECTED = ROOT / "results" / "corrected_run"

# In the original input, fix move read the grip speed in lattice units per ps,
# so the real strain is the written strain times the lattice constant.
ORIGINAL_STRAIN_FACTOR = 4.05

STRAIN, STRESS, GRIP = "Strain (%)", "Stress yy (GPa)", "Grip stress (GPa)"


def load(path):
    """Read a data file from the original or the corrected input."""
    path = Path(path)
    data = np.loadtxt(path, ndmin=2)
    if data.shape[1] == 3:
        # Original input: step, nominal strain, stress with tension NEGATIVE.
        return pd.DataFrame({
            "Step": data[:, 0].astype(int),
            STRAIN: data[:, 1] * ORIGINAL_STRAIN_FACTOR,
            STRESS: -data[:, 2],
            "Strain as first written (%)": data[:, 1],
        })
    if data.shape[1] == 5:
        # Corrected input: step, strain, virial stress, grip stress, temperature.
        return pd.DataFrame({
            "Step": data[:, 0].astype(int),
            STRAIN: data[:, 1],
            STRESS: data[:, 2],
            GRIP: data[:, 3],
            "Temperature (K)": data[:, 4],
        })
    raise SystemExit(f"{path}: expected 3 or 5 columns, found {data.shape[1]}")


def summarize(df):
    """Values read straight from the curve; nothing is fitted except the slope."""
    peak = df.loc[df[STRESS].idxmax()]
    last = df.iloc[-1]
    rows = [
        ("Peak stress (GPa)", f"{peak[STRESS]:.2f}"),
        ("Strain at peak (%)", f"{peak[STRAIN]:.1f}"),
        ("Step at peak", f"{int(peak['Step'])}"),
        ("Stress at start (GPa)", f"{df[STRESS].iloc[0]:.2f}"),
        ("Final strain (%)", f"{last[STRAIN]:.1f}"),
        ("Stress at final strain (GPa)", f"{last[STRESS]:.2f}"),
    ]
    if GRIP in df:
        # Only the corrected run starts from an equilibrated crystal without a
        # shock wave, so only there does the slope mean a stiffness.
        part = df[(df[STRAIN] >= 0.2) & (df[STRAIN] <= 2.0)]
        if len(part) > 2:
            slope = np.polyfit(part[STRAIN] / 100, part[STRESS], 1)[0]
            rows.append(("Slope from 0.2 to 2% strain (GPa)", f"{slope:.0f}"))
    return pd.DataFrame(rows, columns=["Property", "Value"])


def draw_curve(ax, df, color, strength=.5, ls="-", lw=4.6):
    glow(ax, df[STRAIN], df[STRESS], color, strength=strength)
    ax.plot(df[STRAIN], df[STRESS], color=color, lw=lw, ls=ls, zorder=4)
    peak = df.loc[df[STRESS].idxmax()]
    ax.plot(peak[STRAIN], peak[STRESS], "o", ms=16, color=color, mec="white", mew=2.4, zorder=6)
    return peak[STRAIN], peak[STRESS]


def big_label(ax, x, y, df, color, ha="left"):
    """The highest stress in large type, with its strain below."""
    peak = df.loc[df[STRESS].idxmax()]
    ax.text(x, y, f"{peak[STRESS]:.2f} GPa", color=color, fontsize=34, fontweight="bold", ha=ha, va="bottom", zorder=7)
    ax.text(x, y - .1, f"at {peak[STRAIN]:.1f} % strain", color=SOFT, fontsize=19, ha=ha, va="top", zorder=7)


def plot_run(df, path, headline="Stress in the crystal while it is pulled", atoms=None):
    """One run. atoms: saved atom positions from plot_snapshots.py, drawn beside the curve."""
    peak = df.loc[df[STRESS].idxmax()]
    pictures = [k for k in (5, 8, 15) if atoms and f"x{k}" in atoms]
    fig = new(headline, "One aluminum crystal with a void, pulled at 300 K." + (" Right: the atoms around the void." if pictures else ""))
    ax = box(fig, LEFT, .70 if pictures else RIGHT, "a" if pictures else None, "Stress along the pull")
    if not pictures:
        fig.text(LEFT, TOP + .022, "Stress along the pull", fontsize=22, fontweight="bold")
    end = df[STRAIN].max()
    ax.set(xlim=(0, end * 1.02), ylim=(min(0, df[STRESS].min() * 1.1), df[STRESS].max() * 1.32), xlabel="strain (%)", ylabel="stress (GPa)")
    draw_curve(ax, df, HOT)
    big_label(ax, peak[STRAIN] - end * (.085 if pictures else -.015), peak[STRESS] * 1.13, df, HOT)
    if pictures:
        from plot_snapshots import NAMES, draw_structure
        for k in (5, 15):
            y = np.interp(k, df[STRAIN], df[STRESS])
            ax.plot(k, y, "o", ms=14, color="white", mec=INK, mew=3, zorder=6, clip_on=False)
        y5 = np.interp(5, df[STRAIN], df[STRESS])
        arrow(ax, "first damage at the\nvoid corners", (5, y5), (2.5, 6.3), size=19)
        y15 = np.interp(15, df[STRAIN], df[STRESS])
        arrow(ax, "slip bands have\ncrossed the crystal", (14.96, y15), (13.15, 6.45), size=19)
        h, gap = .156, .061
        for i, k in enumerate(pictures):
            y1 = TOP - i * (h + gap)
            b = box(fig, .735, RIGHT, "bcd"[i], f"{k} %: " + ("first damage", "near the peak", "slip bands")[i], y0=y1 - h, y1=y1, size=20, gap=.022)
            draw_structure(b, atoms, k, view=(13.4, None))
        key(fig, [("o", c, n, {}) for c, n in NAMES], x=.325)
    save(fig, path)


def plot_comparison(first, second, path):
    fig = new("Pulling 4 times too fast raised and delayed the peak", "The same crystal with a void. The original input had a unit error, so the grips moved 4 times as fast as planned.")
    ax = box(fig, LEFT, RIGHT)
    fig.text(LEFT, TOP + .022, "Stress along the pull", fontsize=22, fontweight="bold")
    ax.set(xlim=(0, 41), ylim=(-.45, 9.2), xlabel="strain (%)", ylabel="stress (GPa)")
    x, y = draw_curve(ax, first, VIOLET, strength=.38, ls=(0, (2.4, 1.6)))
    big_label(ax, x + 1.2, y + .55, first, VIOLET)
    x, y = draw_curve(ax, second, HOT, strength=.6)
    big_label(ax, x - 1.6, y + 1.05, second, HOT, ha="right")
    key(fig, [("line", VIOLET, "original run, 4 % strain per picosecond", dict(ls=(0, (1.6, 1.4)), solid_capstyle="butt")), ("line", HOT, "corrected run, 1 % strain per picosecond", {})], x=LEFT)
    save(fig, path)


def tables(source, folder):
    df = load(source)
    df.round(6).to_csv(folder / "stress_strain.csv", index=False)
    table = summarize(df)
    table.to_csv(folder / "summary.csv", index=False)
    print(f"\n{source}\n{table.to_string(index=False)}")
    return df


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("datafile", nargs="?", help="stress_strain.txt from your own run")
    args = parser.parse_args()

    if args.datafile:
        source = Path(args.datafile)
        plot_run(tables(source, source.parent), source.parent / "stress_strain.png")
        return
    first = tables(ORIGINAL / "flow_stress_vs_strain.txt", ORIGINAL)
    second = tables(CORRECTED / "stress_strain.txt", CORRECTED)
    atoms = dict(np.load(CORRECTED / "atoms.npz"))
    plot_run(second, CORRECTED / "stress_strain.png", "Stress peaks at 6.14 GPa, just as slip spreads from the void", atoms)
    plot_comparison(first, second, ROOT / "results" / "comparison.png")


if __name__ == "__main__":
    main()
