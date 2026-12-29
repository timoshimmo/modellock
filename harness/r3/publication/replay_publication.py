"""Synthetic R3 controller. Staging, publication and reads run in separate processes."""

from contextlib import closing
import importlib.util
import json
import os
from pathlib import Path
import secrets
import select
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
STORE = HERE / "private_store.py"
R2 = HERE.parents[1] / "r2/authority/trial.py"
spec = importlib.util.spec_from_file_location("receipt_controller", R2)
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)


def call(path, role, **kw):
    command = json.dumps(dict(path=str(path), role=role, **kw))
    return subprocess.run(
        [sys.executable, "-B", str(STORE)],
        input=command,
        text=True,
        capture_output=True,
        timeout=30,
    )


def invoke(path, role, **kw):
    result = call(path, role, **kw)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)


def paused(path, handle, intervene):
    """Wait until a publisher has the old handle, then change authority."""
    with subprocess.Popen(
        [sys.executable, "-B", str(STORE)],
        text=True,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as worker:
        try:
            print(
                json.dumps(
                    dict(
                        path=str(path), role="publish", handle=handle, now=3, pause=True
                    )
                ),
                file=worker.stdin,
                flush=True,
            )
            if (
                not select.select([worker.stdout], [], [], 30)[0]
                or worker.stdout.readline().strip() != "waiting"
            ):
                raise RuntimeError("publisher failed to pause")
            intervene()
            out, _ = worker.communicate("resume\n", timeout=30)
            if worker.returncode:
                raise RuntimeError("publisher failed")
            return json.loads(out)
        finally:
            if worker.poll() is None:
                worker.kill()


def setup(path, req, kind):
    trial.initialize(path, req, kind)
    with trial.write(path) as db:
        db.execute("CREATE TABLE namespace(id TEXT PRIMARY KEY)")
        db.execute("INSERT INTO namespace VALUES(?)", (secrets.token_hex(16),))
        for table, body in [("journal", ""), ("private_object", ",body BLOB NOT NULL")]:
            db.execute(
                f"CREATE TABLE {table}(revision INTEGER PRIMARY KEY, fence INTEGER UNIQUE, ticket TEXT, digest TEXT{body})"
            )


def audit(path):
    with closing(sqlite3.connect(path)) as db:
        rows = {}
        for t in ("receipt", "journal", "private_object"):
            rows[t] = db.execute(
                f"SELECT revision,fence,ticket,digest FROM {t}"
            ).fetchall()
        if rows["journal"] != rows["private_object"] or not set(rows["journal"]) <= set(
            rows["receipt"]
        ):
            raise RuntimeError("unreconciled inventory")
        return {k: len(v) for k, v in rows.items()}


def replay(raw=None):
    entries = trial.load(raw)
    kind = "raw.exr" if raw else "capture.json"
    result = {}
    for case in [
        "plain",
        "revoked",
        "superseded",
        "restart",
        "rollback",
        "expired",
        "revoke-after",
        "before-commit",
        "after-commit",
        "missing",
        "drift",
        "lens",
    ]:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "private.sqlite"
            name = {"lens": "cycles-lens", "plain": "cycles-plain"}.get(
                case, "cycles-finish"
            )
            setup(path, entries[name][0], kind)

            def stage():
                return invoke(path, "stage", raw=str(raw) if raw else None, case=name)

            first = stage()
            handle = first["handle"]
            log = []

            def op(role="publish", now=3):
                return invoke(path, role, handle=handle, now=now)

            if case == "superseded":
                replacement = {}
                log.append(paused(path, handle, lambda: replacement.update(stage())))
                log.append(trial.receive(path, first["response"], 3))
                log.append(op("read"))
                handle = replacement["handle"]
                log.append(trial.receive(path, replacement["response"], 4))
                log.append(op(now=5))
                log.append(invoke(path, "read", handle=first["handle"], now=6))
            else:
                if case != "missing":
                    log.append(trial.receive(path, first["response"], 1))
                if case in ("revoked", "rollback", "restart"):
                    event = "revoke" if case == "revoked" else case
                    log.append(paused(path, handle, lambda: trial.change(path, event)))
                elif case in ("before-commit", "after-commit"):
                    crash = call(path, "publish", handle=handle, now=2, stop=case)
                    if crash.returncode != (73 if case == "before-commit" else 74):
                        raise RuntimeError("unexpected exit")
                    log.extend([crash.returncode, audit(path), op("read")])
                    if case == "before-commit":
                        trial.change(path, "restart")
                    log.append(op())
                elif case == "expired":
                    log.extend([op(now=10), op(now=9)])
                elif case == "drift":
                    with trial.write(path) as db:
                        db.execute("UPDATE stage SET artifact=?", (b"altered",))
                    log.append(op())
                else:
                    log.append(op())
                    if case == "revoke-after":
                        log.append(op("read"))
                        trial.change(path, "revoke")
            log.append(op(now=11 if case == "expired" else 7))
            result[case] = dict(
                trace=log,
                read=op("read", now=12 if case == "expired" else 8),
                counts=audit(path),
                delivery="BLOCKED",
            )
    return dict(
        kind=kind,
        scope="single local trust domain",
        trials=result,
        code={p.name: trial.sha(p.read_bytes()) for p in (Path(__file__), STORE, R2)},
        inputs={
            k: trial.sha(entries[k][2])
            for k in ("cycles-plain", "cycles-finish", "cycles-lens")
        },
    )


if __name__ == "__main__":
    os.umask(0o077)
    print(
        json.dumps(
            replay(Path(sys.argv[1]) if len(sys.argv) > 1 else None),
            sort_keys=True,
            indent=2,
        )
    )
