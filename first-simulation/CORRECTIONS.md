# Corrections to the first version

*File names below are relative to this folder, `first-simulation`. The corrections were made with the help of Claude (Anthropic).*

The first version of this repository had mistakes in the input script, the Python scripts and the README. This page lists each one, why it was wrong and what changed. The original data, pictures and videos are kept unchanged in [`results/original_run/`](results/original_run/).

## The most important one: the strain was 4.05 times too small

The grips were moved with

```
fix  move_top  top_atoms  move  linear  0.0  ${vy_top}  0.0
```

I meant 1.0125 Å/ps. But [`fix move`](https://docs.lammps.org/fix_move.html) reads velocities in **lattice units** unless `units box` is added, so LAMMPS used 1.0125 × 4.05 = 4.10 Å/ps. The strain in the output file was calculated from the intended rate and not from the real grip positions, so nothing showed the difference.

| | First written | Really simulated |
|---|---|---|
| Speed of each grip | 1.01 Å/ps (101 m/s) | 4.10 Å/ps (410 m/s) |
| Strain rate | 1 × 10¹⁰ s⁻¹ | 4.05 × 10¹⁰ s⁻¹ |
| Final strain | 10% | 40.5% |
| Strain at the stress peak | 2.9% | 11.7% |

Three checks agree on this:

- In `top.mp4` the box is 202.5 Å tall at the start and 243.5 Å tall after 5,000 steps. That is 20% strain, where the output file says 5%.
- A rerun of the same input gives the same curve and a final box length that matches 40.5% strain.
- This potential has C11 = 114 GPa. A perfect crystal stretched by 2.9% would carry about 3 GPa, so 7.38 GPa at 2.9% was not possible.

## Input script

| What was there | Why it was wrong | Now |
|---|---|---|
| `fix move` without `units box` | Grips 4.05 times too fast (see above) | `units box` added |
| Grips start at full speed next to a crystal at rest | This sends a tensile shock wave of about 6 GPa from each grip. The two waves meet in the middle after about 2 ps, where the stress doubles to about 13 GPa. The early part of the curve is set by these waves, and they are the likely cause of the extra voids near mid-height | The atoms start on a linear velocity profile between the grips |
| No equilibration before pulling | The temperature fell to about 170 K in the first 0.2 ps and the crystal started under compression | 5 ps at 300 K before pulling |
| Lattice constant 4.05 Å at 300 K | 4.05 Å is the 0 K value of this potential. At 300 K it is 4.065 Å | 4.065 Å |
| Region edges exactly on atom planes | 2,000 atoms were in both the bottom grip and the mobile group, so two fixes moved them (LAMMPS warns about this). The grips also had different thicknesses, 5 and 4 atom planes | Groups cannot overlap; both grips have 5 planes |
| Thermostat acting on x, y and z velocities | It also works against the pulling motion along y | Only the x and z velocities are used for the temperature |
| Comment "sign flip for tension+" | `compute stress/atom` is already positive in tension. The minus sign made tension negative | Minus sign removed |
| Stress divided by the whole box volume | The sum covers only the mobile atoms, but the volume included the grips | Divided by the volume between the grips, void included. The force on the grips is written out as a second, independent stress |
| `fix setforce` on the grips during pulling | It does nothing there, because `fix move` ignores the forces | Removed |
| Comment "20 snapshots (steps 500, 1000, ...)" | Step 0 is also written, so there are 21 | Comment removed |
| Dump with raw stress × volume in scaled coordinates | Hard to read and easy to color by the wrong column | σyy and von Mises stress in GPa, real coordinates |

## Python scripts

| What was there | Why it was wrong | Now |
|---|---|---|
| `np.abs()` on the stress | It turned the first point, which is 0.22 GPa of *compression*, into tension | The sign is kept; tension is positive |
| Fit called "Johnson-Cook inspired" | Johnson-Cook is a different equation, for flow stress against plastic strain, strain rate and temperature. This was a free five-parameter curve that explains nothing about the material | Removed |
| "Elastic slope" of 3.70 GPa/% | That is 370 GPa, over three times the stiffness of aluminum. It came from the wrong strain, and the crystal was not evenly loaded yet | A slope is given only for the corrected run |
| Shading "Elastic/hardening" up to the peak | The first dislocations appear at about 8% strain, before the peak at 11.7%, so that part is not all elastic | Removed |
| `convert.py` wrote the same CSV name as the analysis script with different columns | Running one overwrote the other's file | `convert.py` removed; one script makes everything |

## README

| What it said | Why it was wrong | Now |
|---|---|---|
| Snapshots at 0%, ≈ 2%, 4–6%, 6–8% | They are steps 0, 2,500, 5,000 and 7,500, so 0%, 10%, 20% and 30% strain | Correct strains; the fifth picture (40.5%) is used too |
| Colors show "von Mises / per-atom stress (σ_yy)" | These are two different quantities, and the pictures show neither. The colors match the shear component σyz (correlation 0.99, atom by atom, in the first snapshot) | Labelled as σyz. New pictures show σyy |
| "Green = FCC bulk" | The colors show stress, not crystal structure | Structure is now shown separately |
| "Flow stress" | Flow stress is the stress that keeps plastic flow going. The value here is the average σyy of the sample | "Average tensile stress" |
| "Uniaxial tension" | The box cannot shrink in x and z, so this is uniaxial **strain**. The sideways stress is also tensile, which helps voids grow | Uniaxial strain |
| "Linear hardening during elastic loading" | Hardening is a plastic effect. The elastic part is just elastic loading | Reworded |
| "Necking develops" | The box keeps its width and is periodic, so the sample cannot neck. Only the thin walls between voids get thinner | Removed |
| "Atom removal at the tips" | No atoms are removed; they move | Reworded |
| Secondary voids at "~4–6%" that "coalesce with the primary void" | The first ones open at about 16% strain, after the stress peak. They join each other, but walls to the main void are still there at the end | Corrected |
| "Before complete separation" and "ductile fracture" | The sample never separates; it still carries 0.39 GPa at the end | "Void growth" is used instead |
| Crack and void used for the same thing | The defect is a rectangular void 10 × 5 unit cells wide | "Void" everywhere |
| MIT License for everything | The potential file is not mine | Noted in [`potentials/README.md`](potentials/README.md) |
| No steps for running the files | The first commit had them, but they were deleted | Added back and tested |

What was right: the potential and its reference, the timestep, the unit conversions, the box size, and the claim that dislocations start at the void. A dislocation analysis of the original input's rerun finds the first partial dislocation next to the void at about 8% strain.

## What I did not change

The original results are kept as they were. The corrected results come from a new run of the corrected input, so the numbers in the two folders are not from the same simulation. The comparison is in the [README](README.md#results).
