"""The list of void runs. Every run is one line in results/void/."""
from common import ROOT, models

# Standard run: box of 25 unit cells (about 10 nm), void radius 4 cells (1.6 nm),
# strain rate 0.005 /ps = 5e9 /s, 300 K, pulled to 11 % strain.
STD = dict(n=25, r=4.0, rate=0.005, maxstrain=0.11, teq=4.0)


def _run(group, model, seed, tag="", **change):
    r = dict(STD, **change)
    r.update(group=group, model=model, seed=11000 + 137 * seed)
    r["id"] = "_".join(x for x in (group, model, tag, f"s{seed}") if x)
    return r


def all_runs():
    runs = []
    pub, var = list(models("published")), list(models("variant"))
    # 1. every published model with three random seeds (five were planned, see PLAN.md)
    # 2. every edited model with three seeds (its unedited parent is in group 1)
    for s in range(1, 4):
        runs += [_run("models", k, s) for k in pub]
        runs += [_run("edited", k, s, maxstrain=0.13 if k in ("usf_170", "usf_195") else 0.11) for k in var if not k.startswith("tension")]
    # 3. the same void at 10 K, where the 0 K properties are the real ones
    #    (PLAN.md, change 3)
    runs += [_run("cold", k, 1, T=10, maxstrain=0.15, teq=2.0) for k in pub + var]
    # 4. checks: does the order of the models survive another speed or a
    #    larger box?
    runs += [_run("rate", k, 1, "1e10", rate=0.01) for k in pub]
    few = ["mishin1999", "mendelev2008"]
    runs += [_run("rate", k, 1, "1e9", rate=0.001, maxstrain=0.10) for k in few]
    runs += [_run("box", k, 1, "n40", n=40) for k in few]
    # 5. the neural-network model, about 300 times slower than the others, in a
    #    small box, with the other models in the same small box beside it. It is
    #    left out if its file is not there (see potentials/README.md)
    small = dict(n=10, r=2.0, rate=0.01, maxstrain=0.12, teq=2.0)
    net = [k for k in models("machine_learned") if (ROOT / models()[k]["file"]).exists()]
    runs += [_run("network", k, 1, **small) for k in pub + net]
    return runs
