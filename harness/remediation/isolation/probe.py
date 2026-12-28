"""E02 diagnostic on generated controls only. No parser, external inputs or network."""

import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve()
WORKER = HERE.parents[2] / "lab06/worker.py"
RULE = 'rule LabOnly { strings: $s = "SYNTHETIC_MARKER" condition: $s }'
FRESH_SECONDS = 60


def screen(rules, issued, now, data):
    if issued is None or not 0 <= now - issued < FRESH_SECONDS:
        return "HOLD_FRESHNESS"
    return "HOLD_MARKER" if rules.match(data=data, timeout=1) else "NO_MARKER"


def child(mode):
    if mode == "scan":
        import yara

        rules = yara.compile(source=RULE)
        trials = {}
        for name, issued, body in [
            ("fresh", 41, b"synthetic"),
            ("boundary", 40, b"synthetic"),
            ("expired", 39, b"synthetic"),
            ("future", 101, b"synthetic"),
            ("unknown", None, b"synthetic"),
            ("marker", 41, b"SYNTHETIC_MARKER"),
        ]:
            decision = screen(rules, issued, 100, body)
            if decision == "NO_MARKER":
                Path(name + ".admitted").write_bytes(body)
            trials[name] = decision
        print(
            json.dumps(
                dict(
                    decisions=trials,
                    version=yara.__version__,
                    rule_sha256=hashlib.sha256(RULE.encode()).hexdigest(),
                )
            )
        )
    elif mode == "cap":
        resource.setrlimit(resource.RLIMIT_FSIZE, (1024, 1024))
        signal.signal(signal.SIGXFSZ, signal.SIG_DFL)
        with open("limited.bin", "xb", buffering=0) as f:
            f.write(bytes(1024))
            f.write(b"x")
    elif mode == "sleep":
        Path(f"ready-{os.getpid()}").touch()
        time.sleep(6)
    elif mode == "boundary":
        # Synthetic supervisor-owned sibling within this one disposable root.
        sentinel = Path("../sentinel")
        observed = {"same_uid": os.geteuid() == Path(".lab-control").stat().st_uid}
        try:
            observed["read"] = sentinel.read_bytes() == b"inert"
        except PermissionError:
            observed["read"] = False
        try:
            with sentinel.open("ab") as f:
                f.write(b"-worker")
            observed["write"] = True
        except PermissionError:
            observed["write"] = False
        observed["limits"] = {
            k: resource.getrlimit(getattr(resource, "RLIMIT_" + k))
            for k in ("AS", "CPU", "FSIZE", "NOFILE", "NPROC", "CORE")
        }
        print(json.dumps(observed))
    else:
        raise ValueError(mode)


def launch(folder, mode, group=0):
    env = dict(
        HOME=str(folder),
        TMPDIR=str(folder),
        PATH="/usr/bin:/bin",
        PYTHONPATH=str(Path(os.environ["ML06_DEPS"]).resolve(strict=True)),
    )
    return subprocess.Popen(
        [sys.executable, "-IS", str(WORKER), sys.executable, "-BS", str(HERE), mode],
        env=env,
        cwd=folder,
        process_group=group,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
    )


def once(folder, mode, expected=0):
    proc = launch(folder, mode)
    try:
        out, _ = proc.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        raise
    if proc.returncode != expected:
        raise RuntimeError((mode, proc.returncode))
    return json.loads(out) if out else None


def timeout_probe(folder):
    processes = [launch(folder, "sleep")]
    group = processes[0].pid
    try:
        processes.append(launch(folder, "sleep", group))
        deadline = time.monotonic() + 3
        while not all((folder / f"ready-{p.pid}").exists() for p in processes):
            if time.monotonic() > deadline:
                raise RuntimeError("worker readiness timeout")
            time.sleep(0.01)
        try:
            processes[0].wait(timeout=0.1)
        except subprocess.TimeoutExpired:
            os.killpg(group, signal.SIGKILL)
        else:
            raise RuntimeError("unexpected early exit")
        return [p.wait(timeout=2) for p in processes]
    finally:
        for p in processes:
            if p.poll() is None:
                p.kill()
            p.wait()
            p.stdout.close()


def campaign():
    report = {
        "scope": "R1 E02 synthetic only",
        "worker_sha256": hashlib.sha256(WORKER.read_bytes()).hexdigest(),
        "probe_sha256": hashlib.sha256(HERE.read_bytes()).hexdigest(),
        "python": sys.version.split()[0],
    }
    with tempfile.TemporaryDirectory() as base:
        root = Path(base)
        work = root / "worker"
        work.mkdir(mode=0o700)
        (work / ".lab-control").touch()
        sentinel = root / "sentinel"
        sentinel.write_bytes(b"inert")
        report["scanner"] = once(work, "scan")
        report["scanner"].update(
            synthetic_max_age_s=FRESH_SECONDS,
            staged=sorted(p.name for p in work.glob("*.admitted")),
        )
        once(work, "cap", -signal.SIGXFSZ)
        report["file_cap"] = dict(
            ceiling_bytes=1024,
            attempted_bytes=1025,
            retained_bytes=(work / "limited.bin").stat().st_size,
            termination="SIGXFSZ",
        )
        report["group"] = dict(
            wall_timeout_after_ready_s=0.1, exit_codes=timeout_probe(work)
        )
        boundary = once(work, "boundary")
        boundary["sentinel_changed"] = sentinel.read_bytes() != b"inert"
        boundary["status"] = (
            "FAIL"
            if any(boundary[k] for k in ("read", "write", "sentinel_changed"))
            else "DENIED"
        )
        report["filesystem"] = boundary
        report["scratch_files_before_cleanup"] = len(list(work.iterdir()))
    report["scratch_removed"] = not root.exists()
    report["disposition"] = "BLOCKED"
    return report


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(json.dumps(campaign(), indent=2))
    else:
        if not Path(".lab-control").is_file():
            raise RuntimeError("private harness only")
        child(sys.argv[1])
