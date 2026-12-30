# When does a void start to grow in aluminum?

Molecular dynamics (LAMMPS) of a nanometer-sized void in an aluminum crystal that is pulled very fast. The same void was tested in 11 published aluminum models and 12 edited copies of one of them, 113 runs in total.

**The question.** Every such simulation depends on an interatomic model, the formula that says how atoms attract and repel each other. Which property of that model decides when the void starts to grow?

**The answer.** A void starts to grow when atom planes at its edge begin to slip. What decides when is how strongly the model resists slip compared with the stress it builds up in the stretched crystal. The energy barrier for slip alone is not enough, and surface energy matters little.

![A void in four steps of the pull](void-model-study/results/figures/fig1_void_growth.png)

*A slice through one run at 300 K (Mishin 1999 model). The void keeps its shape until about 7 % strain. Then slip starts at its sides and the void grows.*

**Read more:** [Word report with all 13 figures](void-model-study/report/Aluminum_void_study.docx) · [study folder](void-model-study/) · [plan, written before the main runs](void-model-study/PLAN.md) · [first simulation](first-simulation/)

## Main results

| Result | Value |
|---|---|
| Growth strain at 300 K, 9 models | 6.3 to 8.0 % |
| Change from random seeds alone | about 0.06 % strain |
| Rank correlation of slip resistance / shear stress with growth strain | +0.88 at 300 K, +0.85 at 10 K |
| Rank correlation of the slip barrier alone | +0.13 at 300 K, +0.56 at 10 K |

*Growth strain: the strain at which the void has 1.5 times its starting volume. Rank correlation: +1 means the same order, 0 means no relation.*

### 1. The models disagree far more than the random seeds

![Growth strain and highest stress of nine models](void-model-study/results/figures/fig4_models_and_seeds.png)

*Bars: mean of three runs. White dots: the single runs. Two of the 11 models cannot keep the void open at 300 K, so nine are compared here. At 10 K all 11 can be used.*

### 2. The slip barrier alone does not order the models, the ratio does

![Growth strain against the slip barrier and against the ratio](void-model-study/results/figures/fig6_published_models.png)

*The 11 published models at 10 K. (a) Against the slip barrier. (b) Against slip resistance divided by shear stress.*

### 3. A direct test agrees

![Copies of one model with one property changed](void-model-study/results/figures/fig7_edited_models.png)

*Copies of the Mishin 1999 model with one property changed at a time. At 10 K (blue) a higher slip barrier delays growth, and more stress brings it forward. Surface energy has only a small effect. At 300 K (red) heat blurs the edits, and the effect of the stress almost disappears.*

## How far to trust it

- **A trend, not a law.** There are only 11 published models. The ratio gives their order, not the exact strain.
- **One parent model.** The direct test used copies of Mishin 1999 only, with one run each at 10 K.
- **Close models can change places.** This happened with the two models tested in a box with four times more atoms.
- **The strains are not values for real aluminum.** The pull is many orders of magnitude faster than a laboratory test, and pulling five times slower brings growth forward by almost 1 % strain.
- **The literature check is not complete.** Scopus was not searched, and one related paper (Krasnikov and Mayer, 2015, [doi:10.1016/j.ijplas.2015.06.007](https://doi.org/10.1016/j.ijplas.2015.06.007)) could not be read in full.

All limits are in section 7 of the report, and all figures of the study are in the [study folder](void-model-study/README.md#all-figures).

## The first simulation

The project began with one simulation of a rectangular void between two moving grips. Its input had a unit mistake that made the pull 4.05 times too fast. Both versions are kept in [`first-simulation/`](first-simulation/), and every correction is explained in [`CORRECTIONS.md`](first-simulation/CORRECTIONS.md).

| | Original run | Corrected run |
|---|---|---|
| Strain rate | 4.05 × 10¹⁰ s⁻¹ (1 × 10¹⁰ intended) | 1 × 10¹⁰ s⁻¹ |
| Peak average stress | 7.38 GPa | 6.14 GPa |
| Strain at the peak | 11.7 % | 8.2 % |

![Stress in the original and the corrected run](first-simulation/results/comparison.png)

![Atoms at four strain levels in the corrected run](first-simulation/results/corrected_run/snapshots.png)

*Corrected run. Top: tensile stress. Bottom: crystal structure; dark atoms are defects and void surfaces.*

## Run it

You need [LAMMPS](https://docs.lammps.org/Install.html) with the MANYBODY package and Python 3.10 or newer.

```
git clone https://github.com/mahbirmaheen/aluminum-void-growth-lammps.git
cd aluminum-void-growth-lammps/void-model-study
python -m pip install -r requirements.txt
python run_study.py test
python run_study.py analyze
```

`test` is a short run that ends with `TEST PASSED` after about a minute. `analyze` rebuilds all tables and figures from the saved results and does not need LAMMPS. The steps for Windows with VS Code are in the [study README](void-model-study/README.md#run-it-on-windows-with-vs-code). They have not been tried on a real Windows PC yet.

## Folders

```
void-model-study/     the study of 23 models: plan, code, models, results, Word report
first-simulation/     the single simulation: corrected input, original input, results, videos
CITATION.cff          how to cite this repository
LICENSE               MIT, for everything except the model files
```

## Who did what

**Mahbir Ahmed Maheen** (Materials and Metallurgical Engineering, BUET) made the original simulation and this repository, and asked for the full study.

**Claude**, an AI model by Anthropic, found and corrected the mistakes in the first simulation, and planned the study, wrote its code, ran it, analyzed the results and drafted the report. The corrected run and all runs of the study were made on cloud computers, not on Mahbir's PC.

Contact: [LinkedIn](https://linkedin.com/in/mahbirmaheen) · [Email](mailto:mahbirmaheen.mse@gmail.com)

## License

The code, text and results are under the [MIT License](LICENSE). The published model files come from their own authors and keep their own licences: see [`void-model-study/potentials/README.md`](void-model-study/potentials/README.md) and [`first-simulation/potentials/README.md`](first-simulation/potentials/README.md).
