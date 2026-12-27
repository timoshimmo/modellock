"""Run fixed, locally generated inputs only. No model path or upload interface."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable


def digest(data):
    return hashlib.sha256(data).hexdigest()


def execute(work, tool, *args):
    env = dict(PATH="/usr/bin:/bin", HOME=str(work), TMPDIR=str(work),
               LC_ALL="C.UTF-8", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1")
    script = str(ROOT / (tool + ".py"))
    if tool == "fbx":
        command = ["/usr/bin/blender", "-b", "--factory-startup", "--disable-autoexec",
                   "-t", "1", "--python-exit-code", "1", "-P", script, "--"]
    else:
        env["PYTHONPATH"] = str(Path(os.environ["ML06_DEPS"]).resolve(strict=True))
        command = [PYTHON, "-S", script]
    with (work / "worker.log").open("wb") as log:
        with subprocess.Popen([PYTHON, "-IS", str(ROOT / "worker.py"), *command, *args],
                              env=env, cwd=work, stdin=subprocess.DEVNULL, stdout=log,
                              stderr=subprocess.STDOUT, start_new_session=True) as proc:
            try:
                code = proc.wait(timeout=45)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                raise
    if code:
        raise RuntimeError((tool, args, code, (work / "worker.log").read_text()[-1200:]))
    name = tool if not args else ("export" if args[0] == "export" else "import")
    return json.loads((work / (name + ".json")).read_text())


def run_case(tool, family):
    model = "model." + tool
    names = [model]
    if tool == "fbx" and family == "FX02":
        names.append("texture.png")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        source = execute(root, tool, "export", family)
        assets = {name: (root / name).read_bytes() for name in names}
    if any(not 0 < len(b) <= 1 << 20 for b in assets.values()):
        raise ValueError("fixture outside small-probe limits")
    signature = b"ISO-10303-21;" if tool == "ifc" else b"Kaydara FBX Binary"
    if not assets[model].startswith(signature):
        raise ValueError("signature")
    hashes = {name: dict(sha256=digest(b), bytes=len(b)) for name, b in assets.items()}
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        for name, data in assets.items():
            (work / name).write_bytes(data)
        scans = execute(work, "probe")["controls"][2:]
        if {s["id"]: s["sha256"] for s in scans} != {k: v["sha256"] for k, v in hashes.items()}:
            raise ValueError("incomplete marker checks")
    reports = {}
    modes = ["import", "repeat"] + (["missing", "missing_repeat"] if len(names) > 1 else [])
    for mode in modes:
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            inputs = {k: v for k, v in assets.items() if not mode.startswith("missing") or k == model}
            inputs["export.json"] = json.dumps(source).encode()
            for name, data in inputs.items():
                (work / name).write_bytes(data)
                (work / name).chmod(0o400)
            result = execute(work, tool, "missing" if mode.startswith("missing") else "import", family)
            if any((work / k).read_bytes() != v for k, v in inputs.items()):
                raise ValueError("input changed")
            reports[mode] = result
    repeat = reports.pop("repeat")
    if repeat != reports["import"]:
        raise ValueError("non-repeatable observation", tool, family)
    if "missing" in reports and reports.pop("missing_repeat") != reports["missing"]:
        raise ValueError("non-repeatable missing asset observation")
    return dict(source=source, inputs=hashes, marker_checks=scans, attempts=2, identical_reports=True,
                repeat_sha256=digest(json.dumps(repeat, sort_keys=True).encode()), **reports)


def main():
    out = Path(sys.argv[1])
    out.mkdir(mode=0o700, exist_ok=False)
    for tool in ("probe", "screen"):
        with tempfile.TemporaryDirectory() as folder:
            result = execute(Path(folder), tool)
        (out / (tool + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    for tool in ("ifc", "fbx"):
        for family in ("FX01", "FX02"):
            record = run_case(tool, family)
            (out / f"{tool}-{family}.json").write_text(
                json.dumps(record, indent=2, allow_nan=False) + "\n")
    packages = {name: subprocess.check_output(
        ["dpkg-query", "-W", "-f=${Version}", name], text=True)
        for name in ["blender", "blender-data", "libseccomp2"]}
    index = dict(packages=packages, utc=datetime.now(timezone.utc).isoformat(), python=sys.version.split()[0],
                 lab={p.name: digest(p.read_bytes()) for p in sorted(ROOT.glob("*.*"))},
                 observations={p.name: digest(p.read_bytes()) for p in sorted(out.glob("*.json"))})
    (out / "index.json").write_text(json.dumps(index, indent=2) + "\n")


if __name__ == "__main__":
    main()
