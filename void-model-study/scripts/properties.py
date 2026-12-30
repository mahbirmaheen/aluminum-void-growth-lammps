"""Calculate the properties of each aluminum model that could decide when a
void starts to grow. Everything is at 0 K except the lattice constant at 300 K.

Results: results/properties/<model>.json and results/properties.csv
"""
import csv
import json
import math
import re

import numpy as np

from common import RESULTS, ROOT, model_commands, models, run_lammps

EV_A2 = 16021.766      # eV/A^2 -> mJ/m^2
EV_A3 = 160.21766      # eV/A^3 -> GPa
MASS = 26.9815

HEAD = """units metal
atom_style atomic
boundary p p p
atom_modify map array sort 0 0.0
box tilt large
"""


def _work():
    d = ROOT / "runs" / "properties"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _run(key, name, text):
    """Run one small LAMMPS input and return the lines printed as '@@ ...'."""
    d = _work()
    inp, log = d / f"{key}_{name}.in", d / f"{key}_{name}.log"
    inp.write_text(f"log {log.relative_to(ROOT).as_posix()}\n" + text, encoding="utf-8", newline="\n")
    run_lammps(inp.relative_to(ROOT).as_posix(), threads=1)
    out = [l[3:].split() for l in log.read_text(encoding="utf-8").splitlines() if l.startswith("@@ ")]
    return [[float(x) for x in l] for l in out]


def _pot(key):
    return model_commands(key) + f"mass * {MASS}\nneighbor 1.0 bin\n"


# ---- perfect crystal --------------------------------------------------------
def bulk(key):
    t = HEAD + "lattice fcc 4.05\nregion b block 0 5 0 5 0 5\ncreate_box 1 b\ncreate_atoms 1 box\n" + _pot(key)
    t += "fix r all box/relax iso 0.0 vmax 0.001\nminimize 1e-14 1e-14 2000 20000\nunfix r\nrun 0\n"
    t += 'print "@@ $(lx/5:%.8f) $(pe/atoms:%.8f)"\n'
    a, e = _run(key, "bulk", t)[-1]
    return a, e


def cold_stress(key, a, tensors, name):
    """Stress (GPa, tension positive) and energy per atom of the perfect crystal
    for a list of 3x3 deformation gradients in the cubic axes."""
    t = HEAD
    for i, F in enumerate(tensors):
        cell = 5 * a * np.eye(3) @ F.T
        frac = np.array([[0, 0, 0], [.5, .5, 0], [.5, 0, .5], [0, .5, .5]])
        g = np.array([[i_, j, k] for i_ in range(5) for j in range(5) for k in range(5)], float)
        pos = ((g[:, None] + frac[None]).reshape(-1, 3) / 5) @ cell
        f, Q = write_data(key, f"{name}{i}", cell, pos)
        t += f"clear\n{HEAD}read_data {f}\n{_pot(key)}run 0\n"
        t += 'print "@@ $(pe/atoms:%.10f) $(-pxx/10000:%.8f) $(-pyy/10000:%.8f) $(-pzz/10000:%.8f) $(-pxy/10000:%.8f) $(-pxz/10000:%.8f) $(-pyz/10000:%.8f)"\n'
    rows = _run(key, name, t.replace("run 0\n", "thermo_style custom step pe pxx pyy pzz pxy pxz pyz\nrun 0\n"))
    out = []
    for F, r in zip(tensors, rows):
        S = np.array([[r[1], r[4], r[5]], [r[4], r[2], r[6]], [r[5], r[6], r[3]]])
        _, Q = _lower(5 * a * np.eye(3) @ F.T)
        out.append((r[0], Q @ S @ Q.T))     # back to the cubic axes
    return out


def _lower(cell):
    """Rotate a cell (rows = edge vectors) into LAMMPS' lower-triangular form.
    Returns (lower, Q) with cell = lower @ Q.T"""
    Q, R = np.linalg.qr(cell.T)
    s = np.sign(np.diag(R))
    return (R * s[:, None]).T, Q * s


def write_data(key, name, cell, pos):
    low, Q = _lower(cell)
    p = pos @ Q
    f = _work() / f"{key}_{name}.data"
    L = ["perfect or faulted crystal", "", f"{len(p)} atoms", "1 atom types", "",
         f"0 {low[0,0]:.12f} xlo xhi", f"0 {low[1,1]:.12f} ylo yhi", f"0 {low[2,2]:.12f} zlo zhi",
         f"{low[1,0]:.12f} {low[2,0]:.12f} {low[2,1]:.12f} xy xz yz", "", "Atoms", ""]
    L += [f"{i+1} 1 {x:.10f} {y:.10f} {z:.10f}" for i, (x, y, z) in enumerate(p)]
    f.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return f.relative_to(ROOT).as_posix(), Q


def elastic(key, a, F0=None, name="el"):
    """C11, C12, C44 (GPa) from stress differences around the state F0."""
    F0 = np.eye(3) if F0 is None else F0
    h = 1e-3
    Fs = []
    for s in (+h, -h):
        e = np.eye(3); e[1, 1] += s; Fs.append(e @ F0)
    for s in (+h, -h):
        e = np.eye(3); e[0, 1] = e[1, 0] = s / 2; Fs.append(e @ F0)
    r = [x[1] for x in cold_stress(key, a, Fs, name)]
    c11 = (r[0][1, 1] - r[1][1, 1]) / (2 * h)
    c12 = (r[0][0, 0] - r[1][0, 0]) / (2 * h)
    c44 = (r[2][0, 1] - r[3][0, 1]) / (2 * h)
    return c11, c12, c44


def uniaxial_curve(key, a):
    """Cold stress of the perfect crystal stretched along [010] at fixed width."""
    eps = np.arange(0, 0.4001, 0.01)
    r = cold_stress(key, a, [np.diag([1, 1 + e, 1]) for e in eps], "uni")
    return eps, np.array([x[1][1, 1] for x in r]), np.array([x[1][0, 0] for x in r])


# ---- stacking faults --------------------------------------------------------
N111 = np.array([1, 1, 1]) / math.sqrt(3)


def fault_curve(key, a, F, name, layers=36, slips=None):
    """Energy (mJ/m^2) against slip along the leading partial a/6[11-2] on (111).

    The crystal is first deformed by F and held at that shape. Atoms may move
    only along the plane normal. The box has one fault and no free surface."""
    slips = np.linspace(0, 1, 21) if slips is None else slips
    e1, e2 = a / 2 * np.array([1, -1, 0.]), a / 2 * np.array([0, 1, -1.])
    s, bp = a / 2 * np.array([1, 1, 0.]), a / 6 * np.array([1, 1, -2.])
    m = 3
    c0 = layers * s
    inplane = c0 - c0.dot(N111) * N111        # remove whole in-plane repeats
    k = np.linalg.lstsq(np.array([e1, e2]).T, inplane, rcond=None)[0].round()
    c0 = c0 - k[0] * e1 - k[1] * e2
    pos = np.array([i * e1 + j * e2 + (l + 0.5) * s for l in range(layers) for i in range(m) for j in range(m)])
    t = ""
    for i, f in enumerate(slips):
        cell = np.array([m * e1, m * e2, c0 + f * bp]) @ F.T
        # keep atoms inside the box height: measure them from the box floor
        file, _ = write_data(key, f"{name}{i}", cell, pos @ F.T)
        t += f"clear\n{HEAD}read_data {file}\n{_pot(key)}fix z all setforce 0.0 0.0 NULL\n"
        t += "minimize 1e-14 1e-12 3000 30000\n"
        t += 'print "@@ $(pe:%.10f)"\n'
    E = np.array([r[0] for r in _run(key, name, t)])
    area = np.linalg.norm(np.cross(m * F @ e1, m * F @ e2))
    return slips, (E - E[0]) / area * EV_A2, np.linalg.norm(F @ bp)


def fault_numbers(key, a, F, name):
    x, g, b = fault_curve(key, a, F, name)
    i = int(np.clip(np.argmax(g[:-3]), 1, len(g) - 2))
    p = np.polyfit(x[i-1:i+2], g[i-1:i+2], 2)
    usf = float(np.polyval(p, -p[1] / (2 * p[0])))
    tau = float(np.max(np.gradient(g, x * b)) / 100)       # mJ/m^2/A -> GPa
    return {"usf": usf, "isf": float(g[-1]), "tau": tau, "curve": [float(v) for v in g]}


def normal_strain_for(key, a, target):
    """Strain along [111] at fixed width that gives the wanted normal stress."""
    es = np.arange(0, 0.2001, 0.01)
    r = cold_stress(key, a, [np.eye(3) + e * np.outer(N111, N111) for e in es], "nn")
    s = np.array([N111 @ x[1] @ N111 for x in r])
    top = int(np.argmax(s))
    if s[top] < target:
        return None
    return float(np.interp(target, s[:top+1], es[:top+1]))


# ---- surfaces and vacancy ---------------------------------------------------
def surfaces(key, a, e0):
    spec = {"111": ("orient x 1 -1 0 orient y 1 1 -2 orient z 1 1 1", 4, 3, 8),
            "100": ("", 5, 5, 12),
            "110": ("orient x 0 0 1 orient y 1 -1 0 orient z 1 1 0", 5, 4, 16)}
    t = ""
    for o, nx, ny, nz in spec.values():
        t += f"clear\n{HEAD}lattice fcc {a:.8f} {o}\nregion b block 0 {nx} 0 {ny} 0 {nz}\n"
        t += f"create_box 1 b\ncreate_atoms 1 box\nchange_box all z delta 0 20 units box\n{_pot(key)}"
        t += 'minimize 1e-14 1e-12 5000 50000\nprint "@@ $(pe:%.10f) $(atoms) $(lx*ly:%.10f)"\n'
    return {k: (E - n * e0) / (2 * A) * EV_A2 for k, (E, n, A) in zip(spec, _run(key, "surf", t))}


def vacancy(key, a, e0):
    t = f"{HEAD}lattice fcc {a:.8f}\nregion b block 0 6 0 6 0 6\ncreate_box 1 b\ncreate_atoms 1 box\n{_pot(key)}"
    t += "group v id 1\ndelete_atoms group v compress yes\nminimize 1e-14 1e-12 5000 50000\n"
    t += 'print "@@ $(pe:%.10f) $(atoms)"\n'
    E, n = _run(key, "vac", t)[-1]
    return E - n * e0


# ---- lattice constant at 300 K ----------------------------------------------
def lattice_300(key, a, T=300.0, steps=15000, n=8):
    if models()[key]["kind"] == "machine_learned":      # about 300 times slower
        steps, n = 2500, 4
    t = f"""{HEAD}lattice fcc {a*1.004:.8f}
region b block 0 {n} 0 {n} 0 {n}
create_box 1 b
create_atoms 1 box
{_pot(key)}timestep 0.002
velocity all create {2*T} 4711 mom yes dist gaussian
fix md all npt temp {T} {T} 0.1 iso 0 0 1.0
thermo 1000
run {steps//3}
reset_timestep 0
variable L equal lx/{n}
fix av all ave/time 5 {steps//5} {steps} v_L
run {steps}
print "@@ $(f_av:%.6f)"
"""
    return _run(key, "a300", t)[-1][0]


def all_properties(key):
    a, e = bulk(key)
    p = {"model": key, "a0": a, "Ecoh": -e}
    p["C11"], p["C12"], p["C44"] = elastic(key, a)
    # shear modulus for slip on {111}<112>, and the C' = (C11-C12)/2 shear
    p["G111"] = (p["C11"] - p["C12"] + p["C44"]) / 3
    eps, syy, sxx = uniaxial_curve(key, a)
    i = int(np.argmax(np.diff(syy) < 0)) if np.any(np.diff(syy) < 0) else len(syy) - 1
    p["ideal_stress"], p["ideal_strain"] = float(syy[i]), float(eps[i])
    p["uniaxial_curve"] = [float(x) for x in syy]
    p["s5"] = float(np.interp(0.05, eps, syy))            # tension along the pull
    p["d5"] = float(np.interp(0.05, eps, syy - sxx))      # shear stress (difference)
    s = surfaces(key, a, e)
    p["surf111"], p["surf100"], p["surf110"] = s["111"], s["100"], s["110"]
    p["surf"] = (s["111"] + s["100"] + s["110"]) / 3
    p["Evac"] = vacancy(key, a, e)
    states = {"0": np.eye(3), "uni5": np.diag([1, 1.05, 1])}
    for g in (5, 10):
        en = normal_strain_for(key, a, g)
        if en is not None:
            states[f"n{g}"] = np.eye(3) + en * np.outer(N111, N111)
    for name, F in states.items():
        f = fault_numbers(key, a, F, f"gsf_{name}_")
        for q in ("usf", "isf", "tau"):
            p[f"{q}_{name}"] = f[q]
        p[f"curve_{name}"] = f["curve"]
    p["a300"] = lattice_300(key, a)
    return p


def run(keys=None, force=False):
    d = RESULTS / "properties"
    d.mkdir(parents=True, exist_ok=True)
    keys = [k for k, m in models().items() if m["kind"] != "machine_learned"] if keys is None else keys
    for k in keys:
        f = d / f"{k}.json"
        if f.exists() and not force:
            continue
        print(f"properties: {k}", flush=True)
        f.write_text(json.dumps(all_properties(k), indent=1), encoding="utf-8")
        for old in _work().glob(f"{k}_*"):
            old.unlink()
    table()


def table():
    rows = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((RESULTS / "properties").glob("*.json"))]
    cols = [c for c in rows[0] if "curve" not in c]
    for r in rows:
        cols += [c for c in r if c not in cols and "curve" not in c]
    with open(RESULTS / "properties.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in rows:
            w.writerow([f"{r[c]:.5g}" if isinstance(r.get(c), float) else r.get(c, "") for c in cols])


if __name__ == "__main__":
    import sys
    run(sys.argv[1:] or None, force=len(sys.argv) > 1)
