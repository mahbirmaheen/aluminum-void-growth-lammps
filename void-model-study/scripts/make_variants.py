"""Make edited copies of the Mishin 1999 aluminum model in which ONE property is
changed and the rest of the crystal stays the same. This is the controlled test:
if the void reacts, that one property is the reason.

How it works (EAM energy = sum of F(rho) + 1/2 sum of phi(r)):

* "usf" copies: a smooth bump is added to phi(r) between 3.05 and 3.85 A. A
  perfect FCC crystal has no neighbours at these distances (its shells are at
  2.86 and 4.05 A), and neither has a stacking fault or a cut surface. Only
  atoms that slide past each other get there, so the bump changes the barrier
  for slip (the unstable stacking fault energy) and nothing else at 0 K.

* "surf" copies: a smooth bump is added to F(rho) for electron densities that
  occur only at surfaces. The perfect crystal, also when stretched, has a higher
  density, so only the surface energy changes.

* "drive" copies (added later, see PLAN.md): a small bump between 2.87 and
  3.33 A changes how fast shear stress builds up when the crystal is stretched.
  The slip barrier is then set back to its old value with the "usf" bump. The
  unstretched crystal at 0 K has no neighbours there, so its lattice constant and
  elastic constants stay the same.

* "tension" copies (added last, see PLAN.md): a bump of F(rho) between 0.80 and
  1.00 of the bulk density. A stretched crystal is there, so its tension changes,
  while the shear stress hardly does. The slip barrier is set back again.

These copies are test tools. They are not better models of real aluminum.
"""
import json
import sys

import numpy as np

from common import ROOT, RESULTS, models
import properties as P

BASE = "mishin1999"
R0, RH = 3.45, 0.40                 # centre and half width of the phi bump, A
T0, TH = 0.90, 0.098                # F bump of the "tension" copies, bulk density = 1
Q0, QH = 3.10, 0.23                 # same for the "drive" copies, A
D0, DH = 0.62, 0.22                 # same for F, in units of the bulk density


def read_setfl(path):
    L = path.read_text(encoding="utf-8").split("\n")
    nrho, drho, nr, dr, cut = L[4].split()
    head = L[:6]
    v = np.array(" ".join(L[6:]).split(), float)
    nrho, nr = int(nrho), int(nr)
    return head, float(drho), float(dr), v[:nrho].copy(), v[nrho:nrho+nr].copy(), v[nrho+nr:nrho+2*nr].copy()


def write_setfl(path, head, F, rho, z2r, note):
    head = [note, "Edited copy of Al99.eam.alloy (Mishin et al. 1999, CDDL 1.0). A test tool,",
            "not a model of real aluminum. Made by scripts/make_variants.py"] + head[3:]
    out = "\n".join(head)
    for t in (F, rho, z2r):
        out += "\n" + "\n".join(" ".join(f"{x:.16E}" for x in t[i:i+5]) for i in range(0, len(t), 5))
    path.write_text(out + "\n", encoding="utf-8", newline="\n")


def bump(x, c, h):
    u = (x - c) / h
    return np.where(abs(u) < 1, (1 - np.minimum(u * u, 1)) ** 3, 0.0)


def bulk_density(rho, dr, a):
    """Host electron density of the perfect crystal."""
    g = np.arange(-3, 4)
    s = [(i, j, k) for i in g for j in g for k in g]
    p = np.array([np.add(c, b) for c in s for b in ((0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5))]) * a
    d = np.linalg.norm(p, axis=1)
    d = d[(d > .1) & (d < dr * (len(rho) - 1))]
    return float(np.interp(d, np.arange(len(rho)) * dr, rho).sum())


def build(name, dphi, dF, dq=0.0, dt=0.0):
    head, drho, dr, F, rho, z2r = read_setfl(ROOT / "potentials" / "Al99.eam.alloy")
    r = np.arange(len(z2r)) * dr
    d = np.arange(len(F)) * drho
    db = bulk_density(rho, dr, 4.05)
    z2r += (dphi * bump(r, R0, RH) + dq * bump(r, Q0, QH)) * r
    F += dF * bump(d / db, D0, DH) + dt * bump(d / db, T0, TH)
    f = ROOT / "potentials" / "variants" / f"{name}.eam.alloy"
    f.parent.mkdir(exist_ok=True)
    write_setfl(f, head, F, rho, z2r, f"{name}: phi bump {dphi:+.6f} eV at {R0} A, F bump {dF:+.6f} eV at {D0} of the bulk density, phi bump {dq:+.6f} eV at {Q0} A, F bump {dt:+.6f} eV at {T0}")
    m = json.loads((ROOT / "models.json").read_text(encoding="utf-8"))
    m[name] = {"kind": "variant", "label": name, "pair_style": "eam/alloy",
               "file": f"potentials/variants/{name}.eam.alloy", "element": "Al",
               "base": BASE, "dphi": dphi, "dF": dF, "dq": dq, "dt": dt}
    (ROOT / "models.json").write_text(json.dumps(m, indent=1), encoding="utf-8")


def measure(name, what):
    a, e = P.bulk(name)
    if what == "usf":
        return P.fault_numbers(name, a, np.diag([1, 1.05, 1]), "tmp")["usf"]
    s = P.surfaces(name, a, e)
    return sum(s.values()) / 3


def solve(name, what, target):
    """Find the bump height that gives the target value (secant method)."""
    mk = (lambda x: build(name, x, 0.0)) if what == "usf" else (lambda x: build(name, 0.0, x))
    x0, x1 = 0.0, 0.003 if what == "usf" else 0.05
    mk(x0); y0 = measure(name, what)
    mk(x1); y1 = measure(name, what)
    for _ in range(8):
        x2 = x1 + (target - y1) * (x1 - x0) / (y1 - y0)
        x0, y0, x1 = x1, y1, x2
        mk(x1); y1 = measure(name, what)
        if abs(y1 - target) < 0.005 * target:
            break
    print(f"{name}: height {x1:+.6f} eV, {what} {y1:.1f} mJ/m^2 (target {target})", flush=True)


def shear5(name):
    a, _ = P.bulk(name)
    S = P.cold_stress(name, a, [np.diag([1, 1.05, 1])], "d5")[0][1]
    return S[1, 1] - S[0, 0]


def solve_drive(name, target, barrier):
    """Find two bump heights: shear stress = target, slip barrier unchanged."""
    x = np.array([0.0, 0.0])                       # usf bump, drive bump

    def g(x):
        build(name, x[0], 0.0, x[1])
        return np.array([measure(name, "usf") - barrier, 100 * (shear5(name) - target)])

    y = g(x)
    for _ in range(8):
        J = np.array([(g(x + d) - y) / d.sum() for d in np.diag([1e-3, 5e-4])]).T
        x = x - np.linalg.solve(J, y)
        y = g(x)
        if abs(y[0]) < 0.6 and abs(y[1]) < 1:
            break
    print(f"{name}: heights {x[0]:+.6f} and {x[1]:+.6f} eV, shear stress {shear5(name):.3f} GPa, barrier {y[0] + barrier:.1f} mJ/m^2", flush=True)


def stress5(name):
    a, _ = P.bulk(name)
    S = P.cold_stress(name, a, [np.diag([1, 1.05, 1])], "d5")[0][1]
    return S[1, 1], S[1, 1] - S[0, 0]


def solve_tension(name, target, barrier):
    """Find bump heights: tension = target, slip barrier unchanged."""
    x = np.array([0.0, 0.0])

    def g(x):
        build(name, x[0], 0.0, 0.0, x[1])
        return np.array([measure(name, "usf") - barrier, 100 * (stress5(name)[0] - target)])

    y = g(x)
    for _ in range(8):
        J = np.array([(g(x + d) - y) / d.sum() for d in np.diag([1e-3, 3e-3])]).T
        x = x - np.linalg.solve(J, y)
        y = g(x)
        if abs(y[0]) < 0.6 and abs(y[1]) < 1:
            break
    t, d = stress5(name)
    print(f"{name}: heights {x[0]:+.6f} and {x[1]:+.6f} eV, tension {t:.3f}, shear {d:.3f} GPa, barrier {y[0] + barrier:.1f} mJ/m^2", flush=True)


TENSION = {"tension_43": 4.3, "tension_63": 6.3}
DRIVE = {"drive_16": 1.6, "drive_20": 2.0, "drive_31": 3.1}
TARGETS = {"usf": {"usf_105": 105, "usf_145": 145, "usf_170": 170, "usf_195": 195},
           "surf": {"surf_0700": 700, "surf_1150": 1150, "surf_1350": 1350}}

if __name__ == "__main__":
    for what, t in TARGETS.items():
        for name, target in t.items():
            if name not in models() or "--force" in sys.argv:
                solve(name, what, target)
    for name, target in DRIVE.items():
        if name not in models() or "--force" in sys.argv:
            solve_drive(name, target, 121.97)
    for name, target in TENSION.items():
        if name not in models() or "--force" in sys.argv:
            solve_tension(name, target, 121.97)
