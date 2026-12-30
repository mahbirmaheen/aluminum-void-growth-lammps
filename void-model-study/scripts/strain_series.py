"""Slip barrier, slip resistance and shear stress of every model at 2 to 8 %
strain (all at 0 K). Used to test whether the answer depends on the choice of
5 % strain made in PLAN.md. Result: results/strain_series.json"""
import json

import numpy as np

import properties as P
from common import RESULTS, models

STRAINS = [0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08]


def run(force=False):
    f = RESULTS / "strain_series.json"
    out = json.loads(f.read_text(encoding="utf-8")) if f.exists() and not force else {}
    for k, m in models().items():
        if k in out or m["kind"] == "machine_learned":
            continue
        a, _ = P.bulk(k)
        S = [x[1] for x in P.cold_stress(k, a, [np.diag([1, 1 + e, 1]) for e in STRAINS], "ser")]
        row = {"strain": STRAINS, "shear": [float(s[1, 1] - s[0, 0]) for s in S], "tension": [float(s[1, 1]) for s in S]}
        for q in ("usf", "isf", "tau"):
            row[q] = []
        for e in STRAINS:
            n = P.fault_numbers(k, a, np.diag([1, 1 + e, 1]), f"ser{round(1000*e)}_")
            for q in ("usf", "isf", "tau"):
                row[q].append(n[q])
        out[k] = row
        f.write_text(json.dumps(out, indent=1), encoding="utf-8")
        for old in P._work().glob(f"{k}_*"):
            old.unlink()
        print("strain series:", k, flush=True)


if __name__ == "__main__":
    run()
