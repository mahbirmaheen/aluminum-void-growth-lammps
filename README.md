# Void growth in single-crystal aluminum under fast tension (LAMMPS)

A molecular dynamics simulation of a rectangular void in an FCC aluminum crystal that is pulled along y at 300 K. It follows the average tensile stress, the stress around the void, and how the void grows.

![Atoms at four strain levels](results/corrected_run/snapshots.png)

*Corrected run, looking along z. Top: tensile stress σyy. Bottom: crystal structure; dark atoms are defects and void surfaces.*

> **Correction, December 2026.** In my first version LAMMPS moved the grips 4.05 times faster than I intended, because `fix move` uses lattice units by default. The peak I reported at 2.9% strain was really at 11.7%, and the crystal was shock-loaded. The input is now fixed. Everything that changed, and why, is in [CORRECTIONS.md](CORRECTIONS.md).

## New: how much does the aluminum model matter?

The folder [`void-model-study/`](void-model-study/) compares 11 published aluminum models and 12 edited ones on the same void, and tests which property decides when the void starts to grow. It has its own plan, code, results and a Word report. Those runs were made on a cloud computer with the help of Claude (Anthropic).

## Results

| | Original run | Corrected run |
|---|---|---|
| Input | [`results/original_run/input_Al.lmp`](results/original_run/input_Al.lmp) | [`simulation/input_Al.lmp`](simulation/input_Al.lmp) |
| Strain rate | 4.05 × 10¹⁰ s⁻¹ (I intended 1 × 10¹⁰) | 1 × 10¹⁰ s⁻¹ |
| Loading | Sudden grip start, shock waves | Smooth start after 5 ps at 300 K |
| Peak average stress | 7.38 GPa | 6.14 GPa |
| Strain at the peak | 11.7% | 8.2% |
| Final strain | 40.5% | 15% |
| Stress at final strain | 0.39 GPa | 3.34 GPa |

![Stress-strain curves of both runs](results/comparison.png)

**What the corrected run shows**

- **Elastic part:** the stress rises almost in a straight line at first. The slope between 0.2 and 2% strain is 105 GPa, or 97 GPa if the strain is measured only between the grips. The right value to compare it with is C11, because the box keeps its width. C11 is 114 GPa for this potential in a perfect crystal at 0 K, and the void and the temperature make the sample a little softer.
- **First dislocations:** partial dislocations start at the corners of the void at about 5% strain. By 6% they are clearly growing.
- **Peak:** 6.14 GPa at 8.2% strain. After it, the void grows sideways and the crystal next to it becomes disordered, so the average stress falls.
- **Void shape:** the void goes from about 4 nm to about 15 nm wide at 15% strain. The crystal directly above and below it carries almost no stress, because the void cuts the load path there.
- **No new voids** open away from the main one up to 15% strain. In the original run they did, first at about 16% strain, along the line where the two shock waves met. The shock loading is the likely cause, but the corrected run would have to go further than 15% to be sure.

The two stresses are not defined in exactly the same way. The original one is divided by the whole box, grips included; with the definition of the corrected run its peak would be about 7.9 GPa.

Use the corrected run if you want numbers. The original run is kept, with its pictures and videos, in [`results/original_run/`](results/original_run/).

## Quick start

You need [LAMMPS](https://docs.lammps.org/Install.html) with the MANYBODY package and Python 3.10 or newer. Run everything from the top folder of the repository.

```bash
git clone https://github.com/mahbirmaheen/lammps-aluminum-void-fracture.git
cd lammps-aluminum-void-fracture
pip install -r requirements.txt

# 1. Short test on a small box (about a minute)
lmp -in simulation/input_Al.lmp -var nx 24 -var ny 16 -var nz 3 -var voidx 4 -var voidy 2 -var nequil 500 -var maxstrain 0.05 -var out output/test

# 2. Full run (199,690 atoms, 20,000 steps; about 30 minutes on 4 CPU cores)
mpirun -np 4 lmp -in simulation/input_Al.lmp

# 3. Table, summary and plot of your run
python scripts/analyze_stress_strain.py output/stress_strain.txt

# 4. Pictures of the atoms
python scripts/plot_snapshots.py output/void_Al.dump output/snapshots.png
```

If you don't have LAMMPS, `pip install "lammps[mpi]"` gives you a ready-made `lmp`. On Windows the LAMMPS installer works too; use `mpiexec` in place of `mpirun`.

`python scripts/analyze_stress_strain.py` without a file name rebuilds the tables and plots in `results/`. You can also open `output/void_Al.dump` in [OVITO](https://www.ovito.org/) and color the atoms by `v_syy` or `v_svm`.

## Settings

The settings are at the top of [`simulation/input_Al.lmp`](simulation/input_Al.lmp), and each one can be changed on the command line, for example `-var rate 0.005`.

| Setting | Value |
|---|---|
| Potential | EAM, `Al99.eam.alloy` (Mishin et al. 1999) |
| Box | 100 × 50 × 10 unit cells (406.5 × 203.3 × 40.7 Å), 199,690 atoms |
| Lattice constant | 4.065 Å (zero pressure at 300 K for this potential) |
| Crystal axes | x, y, z along [100], [010], [001] |
| Void | 10 × 5 unit cells, through the full thickness |
| Boundaries | Periodic in x and z, free in y |
| Grips | 5 atom planes at each end, moved at ±1.02 Å/ps |
| Temperature | 300 K, Nosé-Hoover on the x and z velocities, damping 0.1 ps |
| Time step | 1 fs |
| Equilibration / pulling | 5 ps / 15 ps |
| Strain rate / final strain | 1 × 10¹⁰ s⁻¹ / 15% |

**Strain** is the change in length divided by the starting length of the whole sample. The grips are rigid, so the crystal between them is stretched 1.09 times more.

**Stress** is the average σyy between the grips, with the void included in the volume. The force on the grips divided by the cross-section is written out as a second check.

## Folders

```
├── simulation/input_Al.lmp        corrected LAMMPS input
├── potentials/                    aluminum potential and its source
├── scripts/
│   ├── analyze_stress_strain.py   table, summary and stress-strain plots
│   ├── plot_snapshots.py          pictures of the atoms
│   └── plot_stress_wave.py        shock waves in the original run
├── results/
│   ├── comparison.png             both curves in one plot
│   ├── corrected_run/             data, plots and log of the corrected input
│   └── original_run/              first input with its data, pictures, videos
├── void-model-study/              comparison of 23 aluminum models, own README
├── CORRECTIONS.md                 every mistake, why it was wrong, what changed
├── CITATION.cff
├── requirements.txt
└── LICENSE
```

## Limits

- **Strain rate:** 10¹⁰ s⁻¹ is many orders of magnitude faster than a laboratory tensile test. The stresses are far above the strength of real aluminum parts.
- **Uniaxial strain:** the box cannot shrink in x and z, so the sideways stress is tensile too. This helps voids grow and is closer to spall than to a normal tensile test.
- **Size:** the void is about 4 × 2 nm and the periodic box repeats it every 40 nm. The crystal has no grain boundaries, no impurities and no dislocations at the start.
- **One run:** each result comes from one random seed, so there are no error bars.

## References

1. Y. Mishin, D. Farkas, M. J. Mehl, D. A. Papaconstantopoulos, *Phys. Rev. B* 59, 3393 (1999). [doi:10.1103/PhysRevB.59.3393](https://doi.org/10.1103/PhysRevB.59.3393). Potential file from the [NIST Interatomic Potentials Repository](https://www.ctcms.nist.gov/potentials/).
2. A. P. Thompson et al., LAMMPS, *Comput. Phys. Commun.* 271, 108171 (2022). [doi:10.1016/j.cpc.2021.108171](https://doi.org/10.1016/j.cpc.2021.108171)
3. S. Plimpton, *J. Comput. Phys.* 117, 1 (1995). [doi:10.1006/jcph.1995.1039](https://doi.org/10.1006/jcph.1995.1039)
4. A. Stukowski, OVITO, *Model. Simul. Mater. Sci. Eng.* 18, 015012 (2010). [doi:10.1088/0965-0393/18/1/015012](https://doi.org/10.1088/0965-0393/18/1/015012)

## Author and license

**Mahbir Ahmed Maheen** · [LinkedIn](https://linkedin.com/in/mahbirmaheen) · [Email](mailto:mahbirmaheen.mse@gmail.com)

My scripts, text and results are under the [MIT License](LICENSE). The potential file is not mine; see [`potentials/README.md`](potentials/README.md).
