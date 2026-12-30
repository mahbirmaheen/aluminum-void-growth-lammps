# Aluminum models used in this study

These files were not made for this study. They come from the authors below and are shared through the [OpenKIM repository](https://openkim.org) and the [NIST Interatomic Potentials Repository](https://www.ctcms.nist.gov/potentials/system/Al/). The copies here come unchanged from the OpenKIM model collection of 28 January 2021, as packaged by Ubuntu (`openkim-models`). If you use one, cite its paper and name the repository.

| File | Model | Paper | Licence in OpenKIM |
|---|---|---|---|
| `Al99.eam.alloy` | Mishin 1999 | Phys. Rev. B 59, 3393. doi:10.1103/PhysRevB.59.3393 | CDDL 1.0 |
| `Al03.eam.alloy` | Zope 2003 | Phys. Rev. B 68, 024102. doi:10.1103/PhysRevB.68.024102 | CDDL 1.0 |
| `Al-LEA.eam.alloy` | Liu 2004 | Modelling Simul. Mater. Sci. Eng. 12, 665. doi:10.1088/0965-0393/12/4/007 | public domain |
| `Al_wkg_MSMSE_2009.set` | Winey 2009 | Modelling Simul. Mater. Sci. Eng. 17, 055004. doi:10.1088/0965-0393/17/5/055004, with the correction in 18, 029801 | CDDL 1.0 |
| `Al1.eam.fs` | Mendelev 2008 | Philos. Mag. 88, 1723. doi:10.1080/14786430802206482 | CDDL 1.0 |
| `MDSL.eam.fs` | Sturgeon 2000 | Phys. Rev. B 62, 14720. doi:10.1103/PhysRevB.62.14720 | CDDL 1.0 |
| `Al-2009.eam.alloy` | Zhakhovsky 2009 | Appl. Surf. Sci. 255, 9592. doi:10.1016/j.apsusc.2009.04.082 | public domain |
| `Al_Zhou04.eam.alloy` | Zhou 2004 | Phys. Rev. B 69, 144113. doi:10.1103/PhysRevB.69.144113 | public domain |
| `Al_EA.eam.alloy` | Ercolessi 1994 | Europhys. Lett. 26, 583. doi:10.1209/0295-5075/26/8/005 | CDDL 1.0 |
| `CoAl.eam.alloy` (Al part) | Voter-Chen 1987 | Mater. Res. Soc. Symp. Proc. 82, 175; Co-Al file by Vailhé and Farkas, J. Mater. Res. 12, 2559 (1997) | CDDL 1.0 |
| `NiAlH_jea.eam.alloy` (Al part) | Angelo 1995 | Modelling Simul. Mater. Sci. Eng. 3, 289 | CDDL 1.0 |

**One small fix.** LAMMPS cannot read `Al-2009.eam.alloy` as it is, because line 4 ends with a comment. `Al-2009.fixed.eam.alloy` is the same file without that comment. No number was changed.

**Edited copies.** The files in `variants/` are copies of `Al99.eam.alloy` in which one property was changed on purpose with `scripts/make_variants.py`. They are test tools, not models of real aluminum. Don't use them for anything else. Like their parent, they are under CDDL 1.0.

The full CDDL text is in `LICENSE.CDDL`. The MIT licence of this repository does not cover the files in this folder.

**Neural-network model.** `MgAl.rann` is not copied here. It comes with LAMMPS (folder `potentials`, or `Potentials` on Windows). Copy it into this folder if you want to repeat those runs.
