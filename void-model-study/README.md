# What decides when a void starts to grow in aluminum simulations?

11 published aluminum models and 12 edited ones, the same void in each, pulled with LAMMPS until it grows.

**The answer.** A void starts to grow when atom planes at its edge begin to slip. What decides when is how strongly a model resists slip compared with the stress it builds up in the stretched crystal. The slip barrier (unstable stacking fault energy) alone is not enough, and surface energy matters little.

![Growth strain against two versions of the ratio](results/figures/fig8_one_curve.png)

*Growth strain at 10 K. The line is fitted only to the copies with an edited slip barrier (magenta). (a) The ratio fixed in the plan. (b) The same with the stress at the edge of the void, chosen after seeing the results. Copies with an edited surface energy are left out.*

| Result | Value |
|---|---|
| Growth strain at 300 K, 9 models | 6.3 to 8.0 % (random seeds move it by about 0.06 %) |
| Ratio (slip resistance / shear stress), rank correlation | +0.88 at 300 K, +0.85 at 10 K |
| Slip barrier alone, rank correlation | +0.13 at 300 K, +0.56 at 10 K |
| Edited copies at 10 K, higher slip barrier | growth moves from 7.6 to 10.2 % strain |
| Edited copies at 10 K, more stress at the same barrier | growth moves from 10.1 to 7.4 % strain |
| Edited copies at 10 K, almost double surface energy | growth moves from 7.9 to 8.6 % strain |

*Growth strain: the strain at which the void has 1.5 times its starting volume.*

**How far to trust it.** The direct test was made with one parent model (Mishin 1999). For the published models the ratio gives the order, not the exact strain. Eleven models can show a trend, not a law. Pulling five times slower brings growth forward by almost 1 % strain, and in a larger box the two models tested change places, so models that lie close together cannot be ranked for sure. All limits are in the report.

The full explanation is in the Word report: [`report/Aluminum_void_study.docx`](report/Aluminum_void_study.docx). The plan, with every later change and its reason, is in [`PLAN.md`](PLAN.md).

## All figures

The figure at the top is Figure 8 of the report. These are the others of the study.

![A slice through one run at 300 K (Mishin 1999). Slip starts at the edge of the void, and then the void grows.](results/figures/fig1_void_growth.png)

*A slice through one run at 300 K (Mishin 1999). Slip starts at the edge of the void, and then the void grows.*

![The slip barrier of the published models (a) and of the edited copies (b).](results/figures/fig2_slip_barrier.png)

*The slip barrier of the published models (a) and of the edited copies (b).*

![Stress and void size at 300 K, mean of three runs per model.](results/figures/fig3_curves.png)

*Stress and void size at 300 K, mean of three runs per model.*

![Growth strain and highest stress at 300 K. White dots are single runs with different random seeds.](results/figures/fig4_models_and_seeds.png)

*Growth strain and highest stress at 300 K. White dots are single runs with different random seeds.*

![How well each of the nine properties orders the models. Black ranges: how far the value moves when any one model is left out.](results/figures/fig5_nine_properties.png)

*How well each of the nine properties orders the models. Black ranges: how far the value moves when any one model is left out.*

![The 11 published models at 10 K, against the slip barrier alone and against the ratio.](results/figures/fig6_published_models.png)

*The 11 published models at 10 K, against the slip barrier alone and against the ratio.*

![Copies of the Mishin 1999 model with one property changed. Blue: 10 K. Red: 300 K.](results/figures/fig7_edited_models.png)

*Copies of the Mishin 1999 model with one property changed. Blue: 10 K. Red: 300 K.*

![Checks at 300 K. In the larger box the two models tested change places.](results/figures/fig9_checks.png)

*Checks at 300 K. In the larger box the two models tested change places.*

## Who did what

The simulations were run on a cloud computer with four processor cores, not on Mahbir's PC. Claude, an AI model by Anthropic, planned the study, wrote the code, ran the simulations, analyzed the results and drafted the report, at Mahbir's request.

Mahbir made the original simulation of a void in aluminum that this study grew out of ([`first-simulation/`](../first-simulation/)), set up this repository and asked for the full study.

## Run it on Windows with VS Code

Not tried on a real Windows PC yet. A Windows build of LAMMPS (7 Feb 2024) under Wine gave the same numbers as the Linux build, and the short test passed with it.

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer (tick "Add python.exe to PATH"), [Git](https://git-scm.com/download/win), [VS Code](https://code.visualstudio.com/) with its Python extension, and [LAMMPS](https://docs.lammps.org/Install_windows.html) with the MANYBODY package.
2. In a VS Code terminal:
   ```
   git clone https://github.com/mahbirmaheen/aluminum-void-growth-lammps.git
   cd aluminum-void-growth-lammps
   ```
3. Choose **File > Open Folder** and open the folder `void-model-study`. In a new terminal:
   ```
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   .venv\Scripts\python run_study.py check
   ```
4. If LAMMPS was not found, make a file `settings.local.json` in this folder with the path of your `lmp.exe`. Use forward slashes. This path is only an example:
   ```json
   { "lammps": "C:/Program Files/LAMMPS 64-bit/bin/lmp.exe", "runs_at_once": 4 }
   ```
5. Run the short test (about a minute). It ends with `TEST PASSED`:
   ```
   .venv\Scripts\python run_study.py test
   ```

On Linux and Mac use `.venv/bin/python` instead.

## Commands

| Command | What it does |
|---|---|
| `python run_study.py list` | shows all runs and which are finished |
| `python run_study.py analyze` | rebuilds tables and figures from the saved results |
| `python run_study.py void` | runs whatever is missing |
| `python run_study.py properties` | calculates properties of models that have none yet |
| `python scripts/build_report.py` | writes the Word report again |

All results are already here, so `void` has nothing to do at first. To repeat a run, delete its file in `results/void` and start `void` again. One main run takes 15 to 20 minutes on one core. `Ctrl+C` stops everything; an empty file called `STOP` lets the current runs finish first. In VS Code the same steps are under **Terminal > Run Task**.

If you want each run to use more than one core, set `threads_per_run` in `settings.json` (needs the OPENMP package). Many runs side by side with one core each is faster.

## Folders

```
run_study.py        starts everything
PLAN.md             the plan and every later change
settings.json       LAMMPS path, runs at once, threads
inputs/void.in      the LAMMPS input, with comments
models.json         the models
potentials/         model files, sources and licences; edited copies in variants/
scripts/            properties, edited models, measurement, statistics, figures, report
results/void/       one small table per run
results/slices/     atom positions of a thin slice, for the pictures
results/figures/    all figures
report/             the Word report
```

The published model files come from their own authors and have their own licences: see [`potentials/README.md`](potentials/README.md).
