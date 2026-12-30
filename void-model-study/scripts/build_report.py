"""Build the Word report from the results: report/Aluminum_void_study.docx

The numbers in the tables and most numbers in the text are read from results/.
Needs python-docx. Run: python scripts/build_report.py
"""
import json

from analyze import edge_shear
from report_helpers import *  # noqa: F401,F403
from report_helpers import C, M, P, RESULTS, ROOT, S, V, bullets, code, doc, figure, lab, page_number, para, rho, table

ce = C["curve_edge"]
rb, rr, rs = rho("usf_uni5"), rho("ratio"), rho("surf")
hb, hr = rho("usf_uni5", cold=False), rho("ratio", cold=False)
sp, cv = S["spread"]["growth_strain"], C["curve"]
ch = S["checks"]
net = S["small_box"].get("nitol_rann")
pub = C["published"]
f1 = lambda x: f"{float(x):.1f}"
f2 = lambda x: f"{float(x):.2f}"
edge = lambda p: p["tau_uni5"] / edge_shear(p["s5"], p["s5"] - p["d5"])
small = [v["growth_strain"] for k, v in S["small_box"].items() if k != "nitol_rann" and v["growth_strain"] == v["growth_strain"]]
hours = sum(json.loads(f.open(encoding="utf-8").readline()[2:]).get("minutes", 0) for f in (RESULTS / "void").glob("*.csv")) / 60

# =============================================================================
doc.add_heading("What decides when a void starts to grow in aluminum simulations?", 0)
para("A comparison of 11 published interatomic models and 12 edited ones with molecular dynamics")
para("Mahbir Ahmed Maheen, Department of Materials and Metallurgical Engineering, BUET\n30 December 2026. Working report, not peer reviewed. The simulations, the analysis and this draft were made with Claude, an AI model by Anthropic (section 11).")

doc.add_heading("1. The short answer", 1)
para("**A void starts to grow when atom planes at its edge begin to slip. What decides when is how strongly a model resists slip compared with the stress it builds up in the stretched crystal.** The slip barrier alone, which was the first guess, is not enough.")
bullets([
    f"**The models really differ.** At 300 K the void starts to grow between {f1(sp['lowest'])} and {f1(sp['highest'])} % strain, depending only on the model. Changing the random seed moves the result by about {f2(sp['seed_sd'])} % strain.",
    f"**One property on the list orders them best.** Slip resistance divided by shear stress has a rank correlation of {rr['rho']:+.2f} with the start of growth at 10 K and {hr['rho']:+.2f} at 300 K. The slip barrier alone has {rb['rho']:+.2f} and {hb['rho']:+.2f}.",
    f"**A direct test agrees.** One model was edited so that one property changed at a time. At 10 K a higher slip barrier delayed growth (from {f1(V['usf_105'])} to {f1(V['usf_195'])} % strain). More stress at the same barrier brought it forward (from {f1(V['drive_16'])} to {f1(V['drive_31'])} %). Both the shear stress and the tension count.",
    f"**Surface energy matters little.** Almost doubling it moved the start of growth by only {f1(V['surf_1350'] - V['surf_0700'])} % strain at 10 K.",
])
para(f"**How sure is this?** The direct test is strong evidence for the Mishin model it was made with. For the published models the ratio gives the order, not the exact value: growth strains predicted from it are off by about {f1(cv['rms_published'])} % strain, as much as the models differ from each other. Eleven models can show a trend, not a law. The exact strains also depend on how fast the crystal is pulled and on the size of the box, and models that lie close together can change places (section 5.5).")

doc.add_heading("2. Why the question matters", 1)
para("Metals that are pulled very fast, for example by an impact or a laser pulse, often break from the inside. Tiny voids open, grow and join. Computer simulations are used to study this, because it happens in picoseconds and over nanometers.")
para("Every such simulation rests on an interatomic model (also called a potential): a formula that says how strongly atoms attract and repel each other. For aluminum there are more than a dozen. All of them give nearly the right atom spacing and stiffness, so it is easy to think that the choice does not matter. For voids it does, as section 5 shows. Knowing which property is behind the difference tells you what to check before you trust a model.")
para("Earlier work points in this direction. Zhakhovskii and co-workers [1] found that two aluminum models give different spall strengths. Smith and Farkas [2] found that the yield stress of nanocrystals follows the unstable stacking fault energy of six models. Li and Mishin [3] showed that models which look good at rest drift away from quantum-mechanical values when the crystal is under tension, and a void sits in exactly that kind of tension. In the theory of Lubarda and co-workers [4], a void grows by sending out dislocations. The search for this study found no paper that tests which model property decides when this happens in aluminum. It did not include Scopus or Web of Science.")

doc.add_heading("3. Words used in this report", 1)
table("Terms.", ["Term", "Meaning here"], [
    ["Strain", "How much the box has been stretched, in percent of its starting length."],
    ["Shear stress", "The part of the stress that tries to slide atom planes over each other. Here: stress along the pull minus the stress across it."],
    ["Slip barrier", "The energy hill that one atom plane must climb to slide over the next one (unstable stacking fault energy, in mJ/m²)."],
    ["Slip resistance", "The steepest part of that hill. It is the highest shear stress the plane can hold (in GPa)."],
    ["Stacking fault", "The wrong stacking of planes that is left after a partial slip."],
    ["Growth strain", "The strain at which the void has 1.5 times its starting volume. This is the main result of each run."],
    ["Rank correlation", "How well one list puts the models in the same order as another. +1 is the same order, 0 is no relation, -1 is the opposite order."],
], [3.4, 12.8])

doc.add_heading("4. How the study was done", 1)
doc.add_heading("4.1 The simulation", 2)
para("Each run is a cube of perfect aluminum crystal, 25 unit cells (about 10 nm) wide, with one round void of 1.6 nm radius in the middle. That is about 61,400 atoms. The cube repeats in all directions. It rests at constant temperature and is then stretched along y at a steady rate while its width stays fixed. This state is called uniaxial strain, and it is close to what the inside of a metal feels in an impact.")
figure("fig1_void_growth", "A slice through the Mishin 1999 run at 300 K. The void keeps its shape until about 7 % strain. Then slip starts at its sides, the crystal there becomes disordered, and the void grows.")
table("Settings of the main runs.", ["Setting", "Value"], [
    ["Program", "LAMMPS, version 7 February 2024 [5]"],
    ["Box", "25 × 25 × 25 unit cells, repeated in all directions"],
    ["Void", "sphere, radius 4 unit cells (1.6 nm)"],
    ["Crystal directions", "x, y, z along [100], [010], [001]"],
    ["Lattice constant", "each model's own value at the run temperature"],
    ["Temperature", "300 K (main runs) and 10 K (clean test), Nosé-Hoover, damping 0.1 ps"],
    ["Strain rate", "5 × 10⁹ per second"],
    ["Time step", "2 fs"],
    ["Rest before the pull", "4 ps (2 ps at 10 K)"],
    ["Last strain", "11 to 13 % at 300 K, 15 % at 10 K"],
    ["Void volume", "measured on a 0.1 nm grid every 0.25 % strain"],
], [4.6, 11.6])
para("This set-up differs from the original simulation in this repository, which pulls the crystal with two grips. Stretching the whole box evenly removes the grips, their shock waves and the free ends, so that only the model can cause a difference.")

doc.add_heading("4.2 The models", 2)
para("The study uses 11 published models of the embedded-atom type (EAM). They are all the pure-aluminum EAM models in the OpenKIM collection of January 2021 [6] that give the right lattice constant within 1 % and elastic constants within 35 % of the Mishin values, without duplicates, plus the aluminum parts of two alloy files. Table 3 lists the properties that turned out to matter. The calculator was checked first: for Mishin 1999 it gives the published lattice constant (4.05 Å), elastic constants (114, 62 and 32 GPa) and stacking fault energy (147 mJ/m²).")
rows = []
for k in sorted(pub, key=lambda k: P[k]["ratio"]):
    p = P[k]
    hot = M[k]["growth_strain"] if k in S["published"] else None
    rows.append([lab[k], f"{p['usf_uni5']:.0f}", f2(p["tau_uni5"]), f2(p["d5"]), f2(p["ratio"]), f"{p['surf']:.0f}", f1(V[k]), f1(hot) if hot else "void not stable"])
table("The published models, sorted by the ratio. All properties are at 0 K. All but the surface energy are for a crystal stretched by 5 %.",
      ["Model", "Slip barrier (mJ/m²)", "Slip resistance (GPa)", "Shear stress (GPa)", "Ratio", "Surface energy (mJ/m²)", "Growth strain, 10 K (%)", "Growth strain, 300 K (%)"],
      rows, [3.3, 1.8, 2.0, 1.8, 1.4, 1.9, 2.0, 2.2], 9)

doc.add_heading("4.3 The edited models", 2)
para("Published models differ in many properties at once, so a comparison alone cannot prove what causes what. Copies of the Mishin 1999 model were therefore made in which one property at a time was changed. The idea of tuning one property of a model on purpose comes from work on cracks by Rajan, Warner and Curtin [7].")
bullets([
    "**Slip barrier (4 copies).** In a perfect aluminum crystal no two atoms are 3.05 to 3.85 Å apart. Atoms only get there while planes slide over each other. A small, smooth change of the pair energy in this gap changes the slip barrier and, at 0 K, almost nothing else.",
    "**Shear stress (3 copies).** A small change between 2.87 and 3.33 Å changes how fast stress builds up in a stretched crystal. The slip barrier was then set back to its old value. The tension along the pull changes together with the shear stress in these copies.",
    "**Tension only (2 copies).** A change of the embedding energy at the electron densities of a stretched crystal. Slip barrier, slip resistance and shear stress stay the same.",
    "**Surface energy (3 copies).** A change of the embedding energy at the low electron densities that exist only at surfaces.",
])
para("At 0 K the lattice constant and the elastic constants are the same in all copies. The slip barrier at 5 % strain is held to within 1 mJ/m² wherever it was not meant to change. Some other properties shift a little: the stable stacking fault energy by up to 13 mJ/m² in the shear-stress copies, and the vacancy energy by 0.05 eV in the tension copies. The edited copies are test tools, not better models of aluminum.")
figure("fig2_slip_barrier", "The slip barrier. (a) Energy needed to slide one plane over the next in a crystal stretched by 5 %, for all published models. (b) The same for the edited copies. The copy with the lowest barrier (105) also has a dip in the middle, which makes it the least clean of the four.")

doc.add_heading("4.4 How the answer was judged", 2)
para("The plan was written and saved in the repository before the main runs (file PLAN.md). It fixed the main result (the growth strain) and a list of nine properties to try, so that no lucky one could be picked afterwards. A permutation test corrects for having tried nine. Changes made later are listed in the same file with their time and reason. The most important are:")
bullets([
    "**The 10 K runs were added.** The first test with the shear-stress copies at 300 K did not give what had been predicted. The heat motion of the atoms blurs these small edits, so the copies hardly differed in the hot crystal. At 10 K the edits act as designed. The new prediction was saved before these runs started.",
    "**The tension copies were added last,** because the shear-stress copies alone could not show which stress counts. Their prediction was also saved first.",
    "**Two models cannot hold the void at 300 K** (section 5.4), so the 300 K comparison uses nine models. At 10 K all eleven can be used.",
    "**Three random seeds instead of five,** because the seeds turned out to matter very little.",
])

doc.add_heading("5. Results", 1)
doc.add_heading("5.1 The models disagree far more than the random seeds", 2)
para(f"All curves in Figure 3 come from the same void in the same box. Only the model differs. The highest stress ranges from {f1(S['spread']['peak_stress']['lowest'])} to {f1(S['spread']['peak_stress']['highest'])} GPa and the growth strain from {f1(sp['lowest'])} to {f1(sp['highest'])} %. The spread between models (standard deviation {f2(sp['model_sd'])} % strain) is about {sp['model_sd'] / sp['seed_sd']:.0f} times the spread between seeds ({f2(sp['seed_sd'])} %). A result from one model is therefore a statement about that model as much as about aluminum.")
figure("fig3_curves", "All nine models that keep the void at 300 K, mean of the seeds. (a) Stress along the pull. (b) Void volume. Up to about 6 % strain the voids only stretch. Then growth takes off, at a different strain in each model.")
figure("fig4_models_and_seeds", "(a) Growth strain and (b) highest stress at 300 K. Bars: mean of three runs. White dots: the single runs with different random seeds. The two orders are different: a model with a high stress does not have to hold its void longer.")

doc.add_heading("5.2 One property orders the models best", 2)
para(f"Of the nine properties on the list, slip resistance divided by shear stress gives by far the best order. At 10 K its rank correlation with the growth strain is {rr['rho']:+.2f}. The chance that any of nine unrelated properties would do this well is about {100 * rr['p_all']:.0f} %. Leaving out one model at a time keeps the value between {f2(rr['loo_min'])} and {f2(rr['loo_max'])}. At 300 K the value is {hr['rho']:+.2f} (chance about {100 * hr['p_all']:.0f} %).")
figure("fig5_nine_properties", "How well each of the nine properties orders the published models. Blue: 10 K. Red: 300 K. The black ranges show how much the value moves when one model is left out.")
para(f"Surface energy comes second at 10 K ({rs['rho']:+.2f}), but with a minus sign: models with a higher surface energy grow their voids earlier. The edited copies show that surface energy itself has a small effect in the other direction (section 5.3). So this correlation is most likely a side effect of other differences between the models. This is why the edited copies were needed.")
figure("fig6_published_models", "The 11 published models at 10 K. (a) Against the slip barrier alone. Liu 2004 has one of the highest barriers and still grows early, because it also builds up the most shear stress. (b) Against the ratio.")

doc.add_heading("5.3 The direct test", 2)
para("At 10 K the edited copies give a clear picture (Figure 7):")
bullets([
    "**Slip barrier.** The higher it is, the longer the void waits.",
    "**Shear stress, with the tension following it.** The more stress at the same barrier, the sooner the void grows. If the barrier alone counted, all points in panel b would lie at the same height.",
    f"**Tension only.** With 1 GPa less tension at 5 % strain growth starts at {f1(V['tension_43'])} %, with 1 GPa more at {f1(V['tension_63'])} %. The unedited model gives {f1(V['mishin1999'])} %. So tension counts as well, and shear stress alone is not the whole story.",
    "**Surface energy.** Only a small effect.",
])
figure("fig7_edited_models", "Copies of the Mishin 1999 model with one property changed. Blue: 10 K, one run each. Red: 300 K, mean of three seeds. Hollow points: the model before editing. At 300 K heat blurs the edits: the effect of the slip barrier gets smaller, and the effect of the stress almost disappears.")
para("Why would both stresses count? Slip starts at the edge of the void, not far away from it. In an elastic body with a round hole, the shear stress at the side of the hole contains both the shear and the tension of the crystal around it [10]. Figure 8 therefore shows two ratios. The first is the one from the plan. The second uses the stress at the edge of the hole. It contains no fitted number, but it was chosen after seeing the results, so it is an explanation to test and not a confirmed one.")
figure("fig8_one_curve", "Growth strain at 10 K against two versions of the ratio. The line is fitted only to the copies with an edited slip barrier. (a) With the planned ratio the shear-stress copies lie on the line, but the two tension copies do not. (b) With the stress at the edge of the void all edited copies shown here lie near one line. Copies with an edited surface energy are left out.")
para(f"In panel b the copies with an edited stress were not used for the line. The shear-stress copies still lie within about {f1(ce['rms_drive'])} % strain of it, and the tension copies too ({f1(ce['rms_tension'])} %). The published models scatter more, by {f1(ce['rms_published'])} % strain, against {f1(cv['rms_published'])} % in panel a. Their order is a little worse, though (rank correlation {f2(ce['rho'])} against {f2(cv['rho'])}). With 11 models this does not decide between the two versions. In both, the scatter is too large to predict the growth strain of a new model.")

doc.add_heading("5.4 Two models close the void by themselves", 2)
para(f"At 300 K, and before any pull, the void disappears completely in the Angelo 1995 model and loses about {100 * (1 - S['void_kept']['zhou2004']):.0f} % of its volume in the Zhou 2004 model. At 10 K both keep it. Both have a very low slip barrier. The surface of a void this small pulls inward with a pressure of roughly 1 GPa, and in these two models that seems to be enough to make the warm crystal slip and close the hole. They should not be used for small voids at room temperature without a check.")

doc.add_heading("5.5 Checks", 2)
r10 = ch.get("rho_rate", {}).get("growth_strain", float("nan"))
slow, big = ch["rate_1e9"]["growth_strain"], ch["box_n40"]["growth_strain"]
main = {k: float(M[k]["growth_strain"]) for k in ("mishin1999", "mendelev2008")}
items = [f"**Pulling twice as fast** makes the void grow a little later in all nine models but keeps their order (rank correlation {r10:+.2f} with the main runs)."]
if len(slow) == 2:
    items.append(f"**Pulling five times slower** gives {f1(slow['mishin1999'])} % for Mishin (main runs {f1(main['mishin1999'])}) and {f1(slow['mendelev2008'])} % for Mendelev (main runs {f1(main['mendelev2008'])}). The order of the two stays, but the shift is larger than the usual gap between models, and the gap between these two shrinks from {f2(main['mendelev2008'] - main['mishin1999'])} to {f2(slow['mendelev2008'] - slow['mishin1999'])} %. So the growth strains hold only for the rate used here, and the full order was not tested at slower rates.")
if len(big) == 2:
    items.append(f"**A box with four times more atoms** gives {f1(big['mishin1999'])} % for Mishin and {f1(big['mendelev2008'])} % for Mendelev, one run each. The void is then a smaller part of the box. The two models change places, by {f2(big['mishin1999'] - big['mendelev2008'])} % strain. So models that lie close together cannot be ranked for sure.")
items.append(f"**A void half as wide in a small box** (10 unit cells, twice the strain rate) starts to grow later, at {f1(min(small))} to {f1(max(small))} %, and changes part of the order (rank correlation {ch['rho_small_box']['growth_strain']:+.2f} with the main runs). The order found here should not be carried over to much smaller voids.")
items.append(f"**The strain at which the properties are calculated** (5 % in the plan) is not critical. Any choice from 2 to 8 % keeps the ratio's correlation at 300 K at {S['strain_choice']['lowest']:.2f} or higher.")
items.append(f"**Another limit for growth** (1.4 or 2 times the starting volume instead of 1.5) gives {S['rho_growth14']['ratio']:+.2f} and {S['rho_growth20']['ratio']:+.2f} at 300 K.")
bullets(items)
if (RESULTS / "figures" / "fig9_checks.png").exists():
    figure("fig9_checks", "Growth strain at 300 K in the main runs and in the checks. The slower pull and the larger box were tested with two models only. In the larger box these two change places.")

doc.add_heading("5.6 A neural-network model and quantum-mechanical values", 2)
r = P["nitol_rann"]
t = f"One machine-learned model could be run here: the neural network for Mg and Al that comes with LAMMPS [8]. It is several hundred times slower than the others, so it was run once, at 300 K and in a much smaller box (10 unit cells, void radius 0.8 nm, twice the main strain rate), next to the other models in the same small box."
if net and net["growth_strain"] == net["growth_strain"]:
    sm = {k: v["growth_strain"] for k, v in S["small_box"].items() if k != "nitol_rann" and v["growth_strain"] == v["growth_strain"]}
    t += f" Its void starts to grow at {f1(net['growth_strain'])} % strain. The other models give {f1(min(sm.values()))} to {f1(max(sm.values()))} % there. The planned ratio would put it before Mishin 1999 ({f2(r['ratio'])} against {f2(P['mishin1999']['ratio'])}), which is wrong. The ratio with the stress at the edge of the void puts it just after ({f2(edge(r))} against {f2(edge(P['mishin1999']))}), which fits. One run cannot settle this."
para(t)
para("Table 4 compares slip barriers with the quantum-mechanical (DFT) values of Li and Mishin [3], who pulled the crystal straight across the slip plane. Liu 2004 comes closest, within about 6 mJ/m² in both columns. That does not make it the best model for voids: it also builds up by far the most shear stress, and no quantum-mechanical value was at hand to check that.")
rows = [["DFT, Li and Mishin 2026", "161", "107"]]
order = sorted([k for k in pub + ["nitol_rann"] if P[k].get("usf_n5") is not None], key=lambda k: abs(P[k]["usf_0"] - 161.1) + abs(P[k]["usf_n5"] - 106.8))
rows += [[lab[k], f"{P[k]['usf_0']:.0f}", f"{P[k]['usf_n5']:.0f}" if P[k]['usf_n5'] > 1 else "none left"] for k in order]
table("Slip barrier (mJ/m²) without load and with 5 GPa of tension across the slip plane, closest models first.", ["Model", "No load", "5 GPa tension"], rows, [6.2, 3.2, 3.6])

doc.add_heading("6. What it means", 1)
bullets([
    "**For choosing a model.** Before a void or spall study, calculate the slip resistance and the stress of the model in the stretched crystal, and compare both with quantum-mechanical values. The atom spacing and the elastic constants at rest say little about voids.",
    "**For reading other papers.** A growth stress or strain from a single model carries an uncertainty from the model that can be much larger than the error bar from the seeds.",
    "**For the physics.** The result fits the picture that voids of this size grow by slip. The void does not grow because new surface is cheap, but because planes start to slide.",
])

doc.add_heading("7. Limits", 1)
bullets([
    "**Eleven models are few,** and some are related to each other (for example, Liu 2004 was built on Ercolessi 1994). The order can show a trend, not a law.",
    f"**Five of the models have almost the same planned ratio** (0.88 to 0.91), yet their growth strains at 10 K differ by {f1(max(V[k] for k in ('mishin1999', 'zope2003', 'sturgeon2000', 'winey2009', 'zhakhovsky2009')) - min(V[k] for k in ('mishin1999', 'zope2003', 'sturgeon2000', 'winey2009', 'zhakhovsky2009')))} % strain. The ratio does not explain their order.",
    "**The direct test was made with one parent model** (Mishin 1999), and the 10 K runs have one seed each.",
    "**The edits are clean at 0 K only.** At 300 K the copies also differ a little in other ways.",
    "**The strain rate is extreme,** as in all simulations of this kind: many orders of magnitude faster than a laboratory tensile test and still faster than most impacts. Slower pulling makes the void grow earlier (section 5.5), so the growth strains are not values for real aluminum.",
    "**One void size, one crystal direction, no grain boundaries or impurities.** Other shapes may behave differently.",
    "**The neural network was run once,** in a small box.",
    "**One paper is unread.** Krasnikov and Mayer (2015) [9] list three aluminum models for nanovoids. The full text could not be opened for this study, so it is not known whether they compare them. Check this before calling any part of this study new.",
])

doc.add_heading("8. What could come next", 1)
bullets([
    "Calculate the shear stress of stretched aluminum with DFT. With it, real aluminum could be placed in Figure 8.",
    "Edit a second model in the same way, for example Mendelev 2008, to see if the rule holds there and why it lies so far off the line.",
    "Test the version with the stress at the edge of the void on new cases, for example another void shape or equal tension in all directions.",
])

doc.add_heading("9. How to run it on Windows with VS Code", 1)
para("The study is started by one Python file, run_study.py. It uses no Linux commands. **It has not been tried on a real Windows PC yet.** What was tested: a Windows build of LAMMPS (7 February 2024) under Wine on Linux gave exactly the same numbers as the Linux build in a small run, and the short test below passed with it.")
bullets([
    "Install Python 3.10 or newer from python.org (tick “Add python.exe to PATH”), Git, VS Code and its Python extension. You need LAMMPS with the MANYBODY package.",
    "In VS Code open a terminal (Terminal, New Terminal) and get the files:",
], "List Number")
code("""git clone https://github.com/mahbirmaheen/aluminum-void-growth-lammps.git
cd aluminum-void-growth-lammps""")
para("Then choose File, Open Folder, and open the folder void-model-study inside it. Open a new terminal there and type:")
code("""python -m venv .venv
.venv\\Scripts\\python -m pip install -r requirements.txt
.venv\\Scripts\\python run_study.py check""")
para("If the check says that LAMMPS was not found, make a file settings.local.json in the same folder with the path of your lmp.exe, using forward slashes. The path below is only an example:")
code("""{ "lammps": "C:/Program Files/LAMMPS 64-bit/bin/lmp.exe", "runs_at_once": 4 }""")
para("Now run the short test. It takes about a minute and ends with TEST PASSED:")
code(""".venv\\Scripts\\python run_study.py test""")
para("After that:")
code(""".venv\\Scripts\\python run_study.py list      (all runs)
.venv\\Scripts\\python run_study.py analyze   (tables and figures)
.venv\\Scripts\\python run_study.py void      (missing runs)""")
para(f"All results are already in the folder, so “void” has nothing to do at first. To repeat a run yourself, delete its file in results/void and start “void” again. One main run takes about 15 to 20 minutes on one processor core. The {len(list((RESULTS / 'void').glob('*.csv')))} runs together took about {hours:.0f} core-hours on the cloud computer. The numbers can differ slightly in the last digits between computers.")

doc.add_heading("10. Where everything is", 1)
table("Folder void-model-study in the repository.", ["Path", "What it holds"], [
    ["run_study.py", "starts everything"],
    ["PLAN.md", "the plan, and every later change with its reason"],
    ["settings.json", "LAMMPS path, runs at the same time, threads"],
    ["inputs/void.in", "the LAMMPS input, with comments"],
    ["models.json, potentials/", "the models, their sources and licences, and the edited copies"],
    ["scripts/", "properties, edited models, measurement, statistics, figures, this report"],
    ["results/void/", "one small table per run"],
    ["results/*.csv", "properties, results per run and per model, correlations"],
    ["results/figures/", "Figures 1 to 9 of this report"],
], [5.2, 11.0])

doc.add_heading("11. Who did what", 1)
para("The simulations were run on a cloud computer with four processor cores, not on Mahbir’s PC. Claude, an AI model by Anthropic, planned the study, wrote the code, ran the simulations, analyzed the results and drafted this report, at Mahbir’s request.")
para("Mahbir made the original simulation of a void in aluminum that this study grew out of, set up the repository and asked for the full study. The original simulation is in the folder first-simulation of the same repository and is shown in section 12.")

doc.add_heading("12. The first simulation", 1)
FIRST = ROOT.parent / "first-simulation" / "results"
one, two = (dict(line.rstrip("\n").split(",") for line in open(FIRST / d / "summary.csv", encoding="utf-8")) for d in ("original_run", "corrected_run"))
para("The study grew out of one simulation by Mahbir: a crystal of 199,690 aluminum atoms with a rectangular void, pulled along y by two moving grips at 300 K. Its input had a unit mistake. LAMMPS read the speed of the grips in lattice units, so the crystal was pulled 4.05 times faster than intended, and the strain written to the file was 4.05 times too small. The input was corrected and run again on a cloud computer. All corrections are listed in first-simulation/CORRECTIONS.md.")
para(f"In the original run the average stress reaches {one['Peak stress (GPa)']} GPa at {one['Strain at peak (%)']} % strain. In the corrected run it reaches {two['Peak stress (GPa)']} GPa at {two['Strain at peak (%)']} %.")
figure(FIRST / "comparison.png", "Average stress along the pull in the original run (strain corrected) and in the corrected run.")
figure(FIRST / "corrected_run" / "stress_strain.png", "The corrected run. (a) Average stress along the pull. (b, c, d) Atoms around the void at 5, 8 and 15 % strain. The stress falls once slip has spread from the corners of the void.")
figure(FIRST / "corrected_run" / "snapshots.png", "The corrected run at 0, 5, 10 and 15 % strain. Top: stress along the pull. Bottom: crystal structure. The crystal directly above and below the void carries almost no stress.")
figure(FIRST / "original_run" / "rerun_check" / "stress_wave.png", "The original input, run again on a cloud computer. The grips started at full speed and sent two shock waves into the crystal. They met in the middle after about 2 ps, which raised the stress there to 13.5 GPa for a moment.")
para("Both runs have one random seed, and they differ in more than the speed: the corrected run also starts smoothly after a rest of 5 ps. They show how much a unit mistake can change a result. They are not a test of the ratio in section 5.")

doc.add_heading("References", 1)
refs = [
    "V. V. Zhakhovskii, N. A. Inogamov, Y. V. Petrov, S. I. Ashitkov, K. Nishihara, Appl. Surf. Sci. 255, 9592 (2009). doi:10.1016/j.apsusc.2009.04.082",
    "L. Smith, D. Farkas, Comput. Mater. Sci. 147, 18 (2018). doi:10.1016/j.commatsci.2018.01.055",
    "Y. Li, Y. Mishin, Acta Mater. 312, 122243 (2026). doi:10.1016/j.actamat.2026.122243",
    "V. A. Lubarda, M. S. Schneider, D. H. Kalantar, B. R. Remington, M. A. Meyers, Acta Mater. 52, 1397 (2004). doi:10.1016/j.actamat.2003.11.022",
    "A. P. Thompson et al., Comput. Phys. Commun. 271, 108171 (2022). doi:10.1016/j.cpc.2021.108171",
    "E. B. Tadmor, R. S. Elliott, J. P. Sethna, R. E. Miller, C. A. Becker, JOM 63 (7), 17 (2011). doi:10.1007/s11837-011-0102-6",
    "V. P. Rajan, D. H. Warner, W. A. Curtin, Modelling Simul. Mater. Sci. Eng. 24, 025005 (2016). doi:10.1088/0965-0393/24/2/025005",
    "File MgAl.rann in the LAMMPS distribution. Method: M. S. Nitol, D. E. Dickel, C. D. Barrett, Comput. Mater. Sci. 188, 110207 (2021).",
    "V. S. Krasnikov, A. E. Mayer, Int. J. Plast. 74, 75 (2015). doi:10.1016/j.ijplas.2015.06.007. Abstract and open sections only.",
    "J. N. Goodier, J. Appl. Mech. 1, 39 (1933). Stress around round holes in an elastic body.",
    "Mishin 1999: Y. Mishin et al., Phys. Rev. B 59, 3393. doi:10.1103/PhysRevB.59.3393",
    "Zope 2003: R. R. Zope, Y. Mishin, Phys. Rev. B 68, 024102. doi:10.1103/PhysRevB.68.024102",
    "Liu 2004: X.-Y. Liu, F. Ercolessi, J. B. Adams, Modelling Simul. Mater. Sci. Eng. 12, 665. doi:10.1088/0965-0393/12/4/007",
    "Winey 2009: J. M. Winey, A. Kubota, Y. M. Gupta, Modelling Simul. Mater. Sci. Eng. 17, 055004. doi:10.1088/0965-0393/17/5/055004; correction 18, 029801 (2010)",
    "Mendelev 2008: M. I. Mendelev et al., Philos. Mag. 88, 1723. doi:10.1080/14786430802206482",
    "Sturgeon 2000: J. B. Sturgeon, B. B. Laird, Phys. Rev. B 62, 14720. doi:10.1103/PhysRevB.62.14720",
    "Zhou 2004: X. W. Zhou, R. A. Johnson, H. N. G. Wadley, Phys. Rev. B 69, 144113. doi:10.1103/PhysRevB.69.144113",
    "Ercolessi 1994: F. Ercolessi, J. B. Adams, Europhys. Lett. 26, 583. doi:10.1209/0295-5075/26/8/005",
    "Voter-Chen 1987: A. F. Voter, S. P. Chen, Mater. Res. Soc. Symp. Proc. 82, 175; file by C. Vailhé, D. Farkas, J. Mater. Res. 12, 2559 (1997)",
    "Angelo 1995: J. E. Angelo, N. R. Moody, M. I. Baskes, Modelling Simul. Mater. Sci. Eng. 3, 289. doi:10.1088/0965-0393/3/3/001",
]
for i, t in enumerate(refs, 1):
    if i == 11:
        para("**Papers behind the aluminum models**").paragraph_format.space_before = 101600
    p = para(f"[{i}]  {t}" if i <= 10 else t)
    p.paragraph_format.space_after = 25400
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = 360000, -360000
    for x in p.runs:
        x.font.size = 120650
para("Zhakhovsky 2009 is the model of reference 1. The full model list with licences is in potentials/README.md.")

out = ROOT / "report"
out.mkdir(exist_ok=True)
page_number()
doc.core_properties.title = "What decides when a void starts to grow in aluminum simulations?"
doc.core_properties.author = "Mahbir Ahmed Maheen"
doc.core_properties.comments = "Simulations, analysis and draft made with Claude (Anthropic)"
doc.save(out / "Aluminum_void_study.docx")
print("saved", out / "Aluminum_void_study.docx")
