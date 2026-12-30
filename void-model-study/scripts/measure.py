"""Turn one finished void run into one small table: results/void/<run>.csv

Columns: strain, stresses, temperature, energy, atom counts from LAMMPS, and the
void volume measured from the saved atom positions."""
import json

import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree

from common import RESULTS

GRID = 1.0       # A, spacing of the test points
CORE = 3.0       # A, a point this far from every atom is inside the void
SKIN = CORE - 1.43   # A, grow back to one atom radius from the atom centres


def read_frame(path):
    with open(path) as f:
        L = [next(f) for _ in range(9)]
        box = np.array([[float(x) for x in l.split()[:2]] for l in L[5:8]])
        d = np.loadtxt(f)
    return int(L[1]), box, d[:, 1:4], d[:, 4].astype(int)


def void_volume(box, xyz):
    """Volume (A^3) of the empty space, from a grid of test points."""
    L = box[:, 1] - box[:, 0]
    p = np.mod(xyz - box[:, 0], L)
    p = np.where(p >= L, 0.0, p)
    n = np.round(L / GRID).astype(int)
    h = L / n
    g = np.stack(np.meshgrid(*[(np.arange(k) + 0.5) * s for k, s in zip(n, h)], indexing="ij"), -1)
    d, _ = cKDTree(p, boxsize=L).query(g.reshape(-1, 3), distance_upper_bound=CORE)
    core = np.isinf(d).reshape(n)
    if not core.any():
        return 0.0
    return float((distance_transform_edt(~core, sampling=h) <= SKIN).sum() * h.prod())


def measure_run(run, folder, minutes=None):
    c = np.loadtxt(folder / "curve.txt")
    rate = run["rate"]
    steps, vols, slabs = [], [], {}
    keep = str(run["seed"]) == "11137" and run["group"] != "rate"     # pictures: first seed only
    for f in sorted(folder.glob("frame.*.dump")):
        s, box, xyz, cna = read_frame(f)
        steps.append(s)
        vols.append(void_volume(box, xyz))
        e = s * 0.002 * rate
        if keep and abs(e * 100 - round(e * 100)) < 1e-6:      # one slice at every 1 % strain
            m = abs(xyz[:, 2] - box[2].mean()) < 4.1
            slabs[f"e{round(e * 100):02d}"] = np.column_stack([xyz[m], cna[m]]).astype(np.float32)
    v = np.interp(c[:, 0], np.array(steps) * 0.002 * rate, vols)
    if slabs:
        (RESULTS / "slices").mkdir(parents=True, exist_ok=True)
        np.savez_compressed(RESULTS / "slices" / f"{run['id']}.npz", **slabs)
    d = RESULTS / "void"
    d.mkdir(parents=True, exist_ok=True)
    info = {k: run[k] for k in run}
    if minutes:
        info["minutes"] = round(minutes, 1)
    tmp = d / f"{run['id']}.tmp"
    np.savetxt(tmp, np.column_stack([c, v]), delimiter=",", comments="# ",
               fmt=["%.5f", "%.4f", "%.4f", "%.4f", "%.1f", "%.6f", "%d", "%d", "%.0f"],
               header=json.dumps(info) + "\nstrain,syy_GPa,sxx_GPa,szz_GPa,T_K,pe_eV_per_atom,n_fcc,n_hcp,void_volume_A3")
    tmp.replace(d / f"{run['id']}.csv")
