"""Run the whole study: python run_study.py <step>

  check        find LAMMPS and show the settings
  test         one tiny run through every step (a few minutes)
  list         show all runs and which are finished
  properties   properties of every model at 0 K, and lattice constants at 300 K
  void         the void simulations (many hours); add a group name to run only
               that group, for example: python run_study.py void models
  analyze      tables, statistics and figures from the finished runs
  all          properties, void, analyze

Finished runs are skipped, so you can stop with Ctrl+C and start again later.
To stop without losing work, make an empty file called STOP in this folder: the
runs that are going will finish and no new ones start.
Settings (LAMMPS path, cores) are in settings.json. Works on Windows and Linux.
"""
import json
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent / "scripts"))
from common import RESULTS, ROOT, RUNS, find_lammps, lammps_command, model_file, models, run_lammps, settings  # noqa: E402
from plan import all_runs  # noqa: E402

lock = threading.Lock()


def say(text):
    with lock:
        print(time.strftime("%H:%M "), text, flush=True)


def is_done(run):
    return (RESULTS / "void" / f"{run['id']}.csv").exists()


def one_run(run, a300, keep=False):
    """Run one void simulation, measure the void, keep the small result file."""
    from measure import measure_run
    out = RUNS / run["id"]
    if out.exists():
        shutil.rmtree(out)                  # an unfinished earlier attempt
    out.mkdir(parents=True)
    v = {k: run[k] for k in ("n", "r", "T", "rate", "maxstrain", "seed", "teq", "dstrain", "dframe") if k in run}
    v.update(modelfile=model_file(run["model"]), a=f"{lattice(run, a300):.5f}", out=out.relative_to(ROOT).as_posix())
    t0 = time.time()
    run_lammps("inputs/void.in", v)
    measure_run(run, out, minutes=(time.time() - t0) / 60)
    if not keep:
        for f in out.glob("frame.*.dump"):
            f.unlink()
    return (time.time() - t0) / 60


def lattice(run, a300):
    """Lattice constant at the temperature of the run (straight line, 0 to 300 K)."""
    f = RESULTS / "properties" / f"{run['model']}.json"
    T = run.get("T", 300)
    if T == 300:
        return a300[run["model"]]
    a0 = json.loads(f.read_text(encoding="utf-8"))["a0"]
    return a0 + (a300[run["model"]] - a0) * T / 300


def lattice_constants():
    d = {}
    for k in models():
        f = RESULTS / "properties" / f"{k}.json"
        if f.exists():
            d[k] = json.loads(f.read_text(encoding="utf-8"))["a300"]
    return d


def run_void(groups=None):
    todo = [r for r in all_runs() if not is_done(r) and (not groups or r["group"] in groups)]
    a300 = lattice_constants()
    missing = sorted({r["model"] for r in todo} - set(a300))
    if missing:
        sys.exit("Run 'python run_study.py properties' first. No lattice constant for: " + ", ".join(missing))
    say(f"{len(todo)} void runs to do, {settings()['runs_at_once']} at a time")

    def job(r):
        if (ROOT / "STOP").exists():
            return
        try:
            say(f"done {r['id']} in {one_run(r, a300):.1f} min")
        except Exception as e:                       # one bad run must not stop the rest
            say(f"FAILED {r['id']}: {e}")

    with ThreadPoolExecutor(settings()["runs_at_once"]) as ex:
        list(ex.map(job, todo))


def test():
    """Small box, few steps: shows that everything works on this machine."""
    import properties
    find_lammps()
    key = "mishin1999"
    a, e = properties.bulk(key)
    say(f"Mishin 1999: lattice constant {a:.4f} A (should be 4.0500), energy {e:.4f} eV per atom (should be -3.3600)")
    ok = abs(a - 4.05) < 1e-3 and abs(e + 3.36) < 1e-3
    run = dict(id="test", group="test", model=key, seed=1, n=10, r=2.0, rate=0.01, maxstrain=0.1, teq=1.0)
    minutes = one_run(run, {key: 4.0647})
    f = RESULTS / "void" / "test.csv"
    last = f.read_text(encoding="utf-8").strip().splitlines()[-1]
    f.unlink()
    say(f"small void run finished in {minutes:.1f} min, last line: {last}")
    say("TEST PASSED" if ok else "TEST FAILED: the lattice constant or energy is wrong")
    return ok


def main():
    step = sys.argv[1] if len(sys.argv) > 1 else "help"
    if step == "check":
        cmd, n = lammps_command("some_input.in")
        r = subprocess.run([find_lammps(), "-h"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(next((l for l in r.stdout.splitlines() if "LAMMPS" in l or "Massively" in l), "LAMMPS answered, version not found"))
        print("Command:", " ".join(cmd))
        print("Runs at the same time:", settings()["runs_at_once"], "| threads per run:", n)
        if "eam/alloy" not in r.stdout:
            print("WARNING: this LAMMPS has no eam/alloy; it needs the MANYBODY package.")
    elif step == "test":
        sys.exit(0 if test() else 1)
    elif step == "list":
        runs = all_runs()
        for r in runs:
            print("done  " if is_done(r) else "to do ", r["group"].ljust(10), r["id"])
        print(sum(is_done(r) for r in runs), "of", len(runs), "finished")
    elif step == "properties":
        import properties
        properties.run(sys.argv[2:] or None)
    elif step == "void":
        run_void(sys.argv[2:])
    elif step == "analyze":
        import analyze
        analyze.main()
    elif step == "all":
        import properties
        properties.run()
        run_void()
        import analyze
        analyze.main()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
