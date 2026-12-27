# Plan, written before the main runs

*Written by Claude (Anthropic), which planned and ran this study at Mahbir's request. "I" below is Claude.*

Fixed on 26 December 2026 after three short pilot runs (Mishin, Mendelev and Zhou models, one seed each, twice the main strain rate, a guessed lattice constant for two of them). The pilots were used to choose the box, the strain range and the way of measuring growth. They are not part of the results.

## Question

Which property of an aluminum model decides when a void starts to grow?

## Runs

1. **Published models.** 11 EAM models of aluminum, 5 random seeds each. Same void, same box in unit cells, each model with its own lattice constant at 300 K.
2. **Edited models.** Copies of the Mishin 1999 model in which only one property is changed: four with another unstable stacking fault energy, three with another surface energy, 3 seeds each. If the property matters, the void must react.
3. **Checks.** Twice the strain rate for every published model; one fifth of the rate and a 4 times larger box for two models.

## Which models are included

Every pure-aluminum EAM model in the OpenKIM 2021 collection that (a) gives an FCC lattice constant within 1 % of 4.05 A at 0 K, (b) gives C11, C12 and C44 within 35 % of the Mishin values, and (c) is not a copy or older version of another one on the list. That leaves nine. Jacobsen 1987 is out by (a) and (b). To get two more, the aluminum parts of two alloy files are included: Voter-Chen (from a Co-Al file) and Angelo (from a Ni-Al-H file). Other alloy files that were looked at are out: Liu 1996 (Al-Mg), Mendelev 2009 (Al-Mg) and Apostol 2011 (Al-Cu) give the same aluminum as a model on the list, and Farkas 1996 (Nb-Ti-Al) and Mishin 2002 (Ni-Al) fail (a) or (b). The alloy files were not all checked.

## What is measured

- **Main outcome: growth strain.** The strain at which the void volume reaches 1.5 times its starting volume. Elastic stretching alone gives about 1.2 to 1.25 at 5 to 6 %. Repeated with 1.4 and 2.0 to see if the choice matters.
- **Second: yield strain.** The strain at which the shear stress, syy - (sxx + szz)/2, is highest. After that the crystal slips faster than it is loaded.
- **Third: peak stress.** The highest syy.

## Which properties are tried

Nine, no more. The first is the main candidate.

1. unstable stacking fault energy at 5 % strain (the state around the void)
2. stable stacking fault energy at 5 % strain
3. highest slip resistance (steepest slope of the fault curve) at 5 % strain
4. surface energy, mean of (111), (100) and (110)
5. shear modulus on the slip plane
6. shear stress in the perfect crystal at 5 % strain
7. tensile stress in the perfect crystal at 5 % strain
8. vacancy formation energy
9. slip resistance divided by shear stress at 5 % strain (3 divided by 6)

## How it is judged

- The spread between models is compared with the spread between seeds first. If the models do not differ more than the seeds, the study stops there.
- Rank correlation (Spearman) over the 11 models, with a permutation test that corrects for having tried 9 properties. The result is also repeated leaving out one model at a time, and without the Zhou model, which was already odd in the pilot.
- The edited models give the effect of one property directly. The question is then whether that effect is large enough to explain the published models.
- A negative or unclear answer is reported as it is.

# Changes after the start

Written on 26 December 2026 at 21:35 UTC, when one run of almost every model was finished, and before any of the runs described here were started.

1. **Two models cannot hold the void.** At 300 K and without any pull, the void closes completely in the Angelo model and shrinks by about a third in the Zhou model. "Volume 1.5 times the start" then means nothing for Angelo and something else for Zhou. The main comparison therefore uses only models that keep at least 90 % of the cut void after the rest. Results with Zhou are shown as a check. The closing itself is reported as a result.
2. **A third family of edited models ("drive").** The first runs suggest that the slip barrier alone does not order the published models, but that property 9, slip resistance divided by shear stress, may. To test this directly, three more copies of Mishin 1999 are made. They keep the slip barrier at 122 mJ/m2 and change only how much shear stress the crystal builds up when stretched (1.6, 2.0 and 3.1 GPa at 5 % strain; the parent has 2.4). Three seeds each.
   **Prediction before the runs:** if the ratio is what counts, less shear stress must delay growth and more must bring it forward. Read off the slip-barrier family (one seed), the growth strains should be about 8.4 % for 1.6 GPa, about 8.1 % for 2.0 GPa, and below 6.9 % for 3.1 GPa. If the slip barrier alone counts, all three stay near 7.7 %.
   A fourth copy (3.8 GPa) was made and dropped before any void run, because its fault curve had an unphysical dip in the middle.
3. **The same test at 10 K.** Written at 22:58 UTC, after the first seed of the three "drive" runs and before any run at 10 K. The "drive" copies did not do what change 2 predicted: growth strains of 7.8, 7.7 and 7.6 % instead of 8.4, 8.1 and below 6.9 %. The reason is at least partly the test itself. At 0 K the three copies differ as intended (1.6, 2.0, 3.1 GPa of shear stress at 5 % strain), but in the runs at 300 K they carry almost the same stress (1.9, 2.0, 2.2 GPa), because the heat motion of the atoms smears out the narrow bump. The slip-barrier copies also carry somewhat different stresses at 300 K (1.7 to 2.3 GPa). So "only one property changed" is true at 0 K and only roughly true at 300 K.
   The clean version of the test is a cold crystal. Every model, published and edited, is therefore run once more at 10 K, one seed each, up to 15 % strain. One seed is enough because the first two seeds at 300 K differ by only about 0.05 % strain.
   **Predictions before the runs:** (a) if slip resistance divided by shear stress decides, then drive_16 grows clearly later and drive_31 clearly earlier than the parent, and the ratio orders the published models; (b) if only the slip barrier decides, the drive copies stay with the parent and the barrier orders the published models; (c) the Angelo and Zhou models keep their void at 10 K if heat is what lets them close it.
4. **Three seeds instead of five** for the published models at 300 K, to make room for change 3. The seed spread is about a tenth of the model spread, so this costs little.
5. **A last family of edited models ("tension").** Written on 27 December 2026 at 01:00 UTC, after the 10 K runs of all other models and before any run described here. Result so far: at 10 K the drive copies did what (a) in change 3 predicted (10.1 % for 1.6 GPa, 7.4 % for 3.1 GPa, parent 8.3 %). But these copies change the tension along the pull together with the shear stress (3.9 and 6.6 GPa instead of 5.3), so they cannot say which of the two counts. Two more copies keep the slip barrier (122 mJ/m2), the slip resistance and the shear stress (2.3 to 2.4 GPa) and change only the tension: 4.3 and 6.3 GPa at 5 % strain. One run each at 10 K.
   **Prediction before the runs:** if only shear stress counts, both stay near the parent (8.3 %). If tension counts as well, tension_43 grows later and tension_63 earlier. In the theory of elasticity the stress at the surface of a round hole depends strongly on the tension, so I expect the second.
6. **A second version of the ratio.** Written on 27 December 2026 at 01:21 UTC, after the tension copies had finished. They behaved as expected in change 5: 9.0 % for 4.3 GPa and 7.5 % for 6.3 GPa (parent 8.3 %). Tension counts as well as shear, so property 9 is incomplete. The shear stress at the side of a round hole in an elastic body contains both. The ratio of slip resistance to that stress is therefore shown next to the planned one. It has no fitted number in it, but it was chosen after seeing the results and must be read that way.
