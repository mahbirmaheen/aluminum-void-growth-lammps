"""Turn the LAMMPS stress-strain output into a CSV, a short summary and a plot.

Usage (from the top folder of the repository):

    python scripts/analyze_stress_strain.py
        Rebuild the tables and plots of both runs in results/.

    python scripts/analyze_stress_strain.py output/stress_strain.txt
        Analyze your own run. The files are written next to the input file.

Stress is positive in tension and is never replaced by its absolute value.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "results" / "original_run"
CORRECTED = ROOT / "results" / "corrected_run"

# In the original input, fix move read the grip speed in lattice units per ps,
# so the real strain is the written strain times the lattice constant.
ORIGINAL_STRAIN_FACTOR = 4.05

BLUE, ORANGE, INK, GRAY = "#257de0", "#f47230", "#191919", "#666666"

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


def new_axes(xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(7.2, 4.6), layout="constrained")
    ax.set_xlabel(xlabel, color=INK, fontsize=12)
    ax.set_ylabel(ylabel, color=INK, fontsize=12)
    ax.tick_params(direction="in", top=True, right=True, colors=INK, labelsize=11)
    return fig, ax


def finish(fig, ax, path):
    ax.set_xlim(left=0)
    fig.savefig(path, dpi=200)
    plt.close(fig)


def label_peak(ax, df, dx=0.0):
    peak = df.loc[df[STRESS].idxmax()]
    ax.annotate(f"{peak[STRESS]:.2f} GPa at {peak[STRAIN]:.1f}%",
                (peak[STRAIN], peak[STRESS]), xytext=(dx, 9),
                textcoords="offset points", ha="right" if peak[STRAIN] > 0.8 * df[STRAIN].max() else "center",
                color=INK, fontsize=10.5)


def plot_run(df, path, title):
    fig, ax = new_axes("Strain (%)", "Average tensile stress, σyy (GPa)")
    ax.plot(df[STRAIN], df[STRESS], color=BLUE, lw=2, label="Average over the atoms")
    if GRIP in df:
        ax.plot(df[STRAIN], df[GRIP], color=ORANGE, lw=1, alpha=0.8, zorder=1,
                label="Force on the grips / area")
        ax.legend(frameon=False, fontsize=10.5)
    label_peak(ax, df)
    low = min(0, df[STRESS].min(), df[GRIP].min() if GRIP in df else 0)
    top = max(df[STRESS].max(), df[GRIP].max() if GRIP in df else 0)
    ax.set_ylim(low - 0.3, top * 1.14)
    ax.set_title(title, color=INK, fontsize=12)
    finish(fig, ax, path)


def plot_comparison(first, second, path):
    fig, ax = new_axes("Strain (%)", "Average tensile stress, σyy (GPa)")
    for df, color, name in ((first, ORANGE, "Original run (shock-loaded, 4×10$^{10}$ s$^{-1}$)"),
                            (second, BLUE, "Corrected run (1×10$^{10}$ s$^{-1}$)")):
        ax.plot(df[STRAIN], df[STRESS], color=color, lw=2, label=name)
    ax.set_ylim(-0.4, max(first[STRESS].max(), second[STRESS].max()) * 1.12)
    ax.legend(frameon=False, fontsize=10.5)
    finish(fig, ax, path)


def analyze(source, folder, title):
    df = load(source)
    df.round(6).to_csv(folder / "stress_strain.csv", index=False)
    table = summarize(df)
    table.to_csv(folder / "summary.csv", index=False)
    plot_run(df, folder / "stress_strain.png", title)
    print(f"\n{title}\n{table.to_string(index=False)}")
    return df


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("datafile", nargs="?", help="stress_strain.txt from your own run")
    args = parser.parse_args()

    if args.datafile:
        source = Path(args.datafile)
        analyze(source, source.parent, "Aluminum with a central void")
        return
    first = analyze(ORIGINAL / "flow_stress_vs_strain.txt", ORIGINAL,
                    "Original run, strain axis corrected")
    second = analyze(CORRECTED / "stress_strain.txt", CORRECTED, "Corrected run")
    plot_comparison(first, second, ROOT / "results" / "comparison.png")


if __name__ == "__main__":
    main()
