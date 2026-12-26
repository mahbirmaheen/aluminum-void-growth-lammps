# Corrected run

Made with [`simulation/input_Al.lmp`](../../simulation/input_Al.lmp) and its default settings, on a cloud machine with 4 processes (LAMMPS 22 Jul 2025, 29 minutes).

| File | Content |
|---|---|
| `stress_strain.txt` | Output of LAMMPS: step, strain (%), average σyy (GPa), stress from the force on the grips (GPa), temperature (K) |
| `stress_strain.csv`, `summary.csv`, `stress_strain.png` | Made by `scripts/analyze_stress_strain.py` |
| `snapshots.png` | Made by `scripts/plot_snapshots.py` |
| `lammps.log` | Full LAMMPS log |

The dump file with the atom positions (about 150 MB) is not in the repository. Run the input to make it.
