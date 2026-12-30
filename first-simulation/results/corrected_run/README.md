# Corrected run

Made with [`simulation/input_Al.lmp`](../../simulation/input_Al.lmp) and its default settings, on a cloud machine with 4 processes (LAMMPS 22 Jul 2025, 29 minutes).

| File | Content |
|---|---|
| `stress_strain.txt` | Output of LAMMPS: step, strain (%), average σyy (GPa), stress from the force on the grips (GPa), temperature (K) |
| `stress_strain.csv`, `summary.csv`, `stress_strain.png` | Made by `scripts/analyze_stress_strain.py` |
| `snapshots.png`, `atoms.npz` | Made by `scripts/plot_snapshots.py`: the picture, and the atoms of the drawn slice at 0, 5, 8, 10 and 15% strain. They come from a second run of the same input, which gave the same stress-strain curve |
| `lammps.log` | Full LAMMPS log |

The dump file with the atom positions (about 150 MB) is not in the repository. Run the input to make it.
