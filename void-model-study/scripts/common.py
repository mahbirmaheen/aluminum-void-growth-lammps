"""Shared helpers: settings, model list, and one function that starts LAMMPS.

Works the same on Windows and Linux: no shell commands, only Python's own
subprocess and pathlib. LAMMPS is always started from the void-model-study
folder, so every path inside the LAMMPS inputs is short and relative.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
RUNS = ROOT / "runs"


def settings():
    s = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
    local = ROOT / "settings.local.json"      # your own machine; git ignores it
    if local.exists():
        s.update(json.loads(local.read_text(encoding="utf-8")))
    return s


def models(kind=None):
    m = json.loads((ROOT / "models.json").read_text(encoding="utf-8"))
    return {k: v for k, v in m.items() if kind is None or v["kind"] == kind}


def model_commands(key):
    m = models()[key]
    return f"pair_style {m['pair_style']}\npair_coeff * * {m['file']} {m['element']}\n"


def model_file(key):
    """Write inputs/models/<key>.in (pair_style and pair_coeff) and return it."""
    p = ROOT / "inputs" / "models" / f"{key}.in"
    p.parent.mkdir(parents=True, exist_ok=True)
    text = model_commands(key)
    if not p.exists() or p.read_text(encoding="utf-8") != text:
        p.write_text(text, encoding="utf-8", newline="\n")
    return p.relative_to(ROOT).as_posix()


def find_lammps():
    exe = settings()["lammps"]
    found = shutil.which(exe) or (exe if Path(exe).is_file() else None)
    if not found:
        sys.exit(
            f'LAMMPS was not found as "{exe}".\n'
            "Open settings.json and set \"lammps\" to the full path of lmp.exe,\n"
            'with forward slashes, for example "C:/Program Files/LAMMPS/bin/lmp.exe".'
        )
    return found


def lammps_command(infile, variables=None, threads=None, screen=False):
    s = settings()
    n = int(threads or s["threads_per_run"])
    cmd = [find_lammps(), "-in", str(infile), "-log", "none"]
    if n > 1:
        cmd += ["-sf", "omp", "-pk", "omp", str(n)]
    cmd += [str(x) for x in s.get("lammps_extra_args", [])]
    for k, v in (variables or {}).items():
        cmd += ["-var", k, str(v)]
    if not screen:
        cmd += ["-screen", "none"]
    return cmd, n


def run_lammps(infile, variables=None, threads=None):
    """Run LAMMPS to the end; raise an error with the last log lines if it fails."""
    cmd, n = lammps_command(infile, variables, threads)
    env = dict(os.environ, OMP_NUM_THREADS=str(n))
    r = subprocess.run(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        raise RuntimeError("LAMMPS stopped with an error:\n" + " ".join(cmd) + "\n" + r.stdout[-1500:])
    return r.stdout
