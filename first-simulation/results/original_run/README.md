# Original run

This is my first run, kept as it was. The input, the data file, the pictures and the videos are unchanged; only their names and folders are new. `stress_strain.csv`, `summary.csv` and `stress_strain.png` were made again with the corrected strain and the correct sign of the stress.

**Read this before using the numbers:**

- The grips moved 4.05 times faster than I intended. The strain column in `flow_stress_vs_strain.txt` has to be multiplied by 4.05 (final strain 40.5%, strain rate 4.05 × 10¹⁰ s⁻¹).
- In that file tension is **negative**.
- The grips started suddenly and sent shock waves through the crystal, so the 7.38 GPa peak is a shock-loading result and not the strength of aluminum in a steady tensile test.
- The two plots in `first_version/` are the ones I first published. Their strain axis is 4.05 times too small, and the first point is shown as tension although it is compression. Use `stress_strain.png` instead.

The reasons are explained in [`CORRECTIONS.md`](../../CORRECTIONS.md).

## Snapshots

View along z, colored by the shear stress component σyz (green is near zero, red and blue are the two signs).

| Step | Strain | File |
|---:|---:|---|
| 0 | 0% | `snapshots/step_00000.png` |
| 2,500 | 10.1% | `snapshots/step_02500.png` |
| 5,000 | 20.3% | `snapshots/step_05000.png` |
| 7,500 | 30.4% | `snapshots/step_07500.png` |
| 10,000 | 40.5% | `snapshots/step_10000.png` |

The videos have 21 frames, one every 500 steps (2% strain). `front.mp4` looks along the pulling direction, so it shows only the outer face of a grip; `top.mp4` is the most useful one.

## Rerun of the same input

`rerun_check/flow_stress_vs_strain.txt` comes from running the same `input_Al.lmp` again on another computer (a cloud machine, 4 processes, LAMMPS 22 Jul 2025). The two curves differ by 0.10 GPa at most, both peak at step 2,900 (7.38 and 7.37 GPa), and the box ends 40.5% longer. With one process instead of four, the first two lines match the original file to the last digit. `rerun_check/stress_wave.png` shows the shock waves in that rerun and was made with `scripts/plot_stress_wave.py`, which also saves the curves in `stress_wave.csv`.

![Stress along the crystal at three times](rerun_check/stress_wave.png)

To run it yourself, start in the top folder of the repository. This way your output cannot overwrite the original data file:

```bash
mkdir -p output/original
cd output/original
LAMMPS_POTENTIALS=../../potentials mpirun -np 4 lmp -in ../../results/original_run/input_Al.lmp
```
