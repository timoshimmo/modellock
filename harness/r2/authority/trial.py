"""R2. Private single-controller lab only. No publication or live credentials."""

from contextlib import closing, contextmanager
from hashlib import sha256
import gzip
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
BRIDGE = HERE.parents[1] / "remediation/bridge"
spec = importlib.util.spec_from_file_location("bridge_check", BRIDGE / "verify.py")
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)


def sha(data):
    return sha256(data).hexdigest()


def load(raw=None):
    """Check the retained packet. Optionally bind the private EXR bytes as well."""
    packet = json.loads(gzip.decompress((BRIDGE / "observations.json.gz").read_bytes()))
    rows = json.loads((BRIDGE / "results.json").read_bytes())
    base = json.loads(packet["base"])
    controls = {}
    for row in rows:
        req = row["request"]
        name = req["attempt"]
        bridge.validate(req)
        data = packet["captures"][name].encode()
        if (
            sha(data) != req["files"]["capture.json"]
            or sha(packet["base"].encode()) != req["files"]["baseline.json"]
            or sha(packet["manifest"].encode()) != req["manifest"]
            or req["baseline"] != base["baseline"]["id"]
            or req["baseline"] != json.loads(packet["manifest"])["baseline"]
        ):
            raise ValueError("R1 evidence mismatch")
        reply = dict(
            binding=bridge.digest(req),
            **bridge.compare(base, json.loads(data), req["engine"], req["mode"]),
        )
        if reply != row["reply"] or row["delivery"] != "BLOCKED":
            raise ValueError("R1 replay mismatch")
        if raw is not None:
            if bridge.verify(raw / name, req) != reply:
                raise ValueError("R1 private verification mismatch")
            data = (raw / name / "raw.exr").read_bytes()
            if sha(data) != req["files"]["raw.exr"]:
                raise ValueError("EXR drift")
        controls[name] = req, reply, data
    return controls


@contextmanager
def write(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        yield db


def initialize(path, req, artifact="capture.json"):
    # Independently replay the pinned packet, never trust a callback as its own oracle.
    trusted = load().get(req["attempt"])
    if (
        artifact not in ("capture.json", "raw.exr")
        or not trusted
        or bridge.digest(req) != bridge.digest(trusted[0])
    ):
        raise ValueError("unknown R1 scope")
    accepted_digest = trusted[0]["files"][artifact]
    accepted_reply = bridge.digest(trusted[1])
    with write(path) as db:
        db.execute(
            "CREATE TABLE authority(fence INTEGER,revision INTEGER,allowed INTEGER,scope TEXT,clock INTEGER,kind TEXT,expected_artifact TEXT,expected_reply TEXT)"
        )
        db.execute(
            "INSERT INTO authority VALUES(0,1,1,?,0,?,?,?)",
            (bridge.digest(req), artifact, accepted_digest, accepted_reply),
        )
        db.execute(
            "CREATE TABLE stage(fence INTEGER PRIMARY KEY, revision INTEGER, expiry INTEGER, ticket TEXT, artifact BLOB, digest TEXT, expected TEXT)"
        )
        db.execute(
            "CREATE TABLE receipt(revision INTEGER PRIMARY KEY, fence INTEGER UNIQUE, ticket TEXT, digest TEXT)"
        )
        db.execute(
            "CREATE TABLE history(fence INTEGER PRIMARY KEY, event TEXT, revision INTEGER)"
        )


def change(path, event):
    if event not in ("revoke", "rollback", "restart"):
        raise ValueError("unexpected authority event")
    with write(path) as db:
        db.execute(
            "UPDATE authority SET fence=fence+1, revision=revision+?, allowed=allowed AND ?",
            (int(event == "rollback"), int(event == "restart")),
        )
        db.execute(
            "INSERT INTO history SELECT fence,?,revision FROM authority", (event,)
        )


def stage(path, entry, expiry=10):
    req, reply, data = entry
    scope = bridge.digest(req)
    with write(path) as db:
        fence, revision, allowed, current, clock, kind, artifact_hash, reply_hash = (
            db.execute("SELECT * FROM authority").fetchone()
        )
        if not allowed or scope != current or expiry <= clock:
            raise ValueError("inactive authority")
        if type(data) is not bytes or sha(data) != artifact_hash:
            raise ValueError("wrong staged artifact")
        if reply.get("binding") != current or bridge.digest(reply) != reply_hash:
            raise ValueError("wrong staged reply")
        if db.execute("SELECT 1 FROM receipt WHERE revision=?", (revision,)).fetchone():
            raise ValueError("already receipted")
        fence += 1
        ticket = bridge.digest(
            [scope, fence, revision, expiry, kind, artifact_hash, reply_hash]
        )
        db.execute("UPDATE authority SET fence=?", (fence,))
        db.execute("INSERT INTO history VALUES(?,?,?)", (fence, "stage", revision))
        db.execute(
            "INSERT INTO stage VALUES(?,?,?,?,?,?,?)",
            (fence, revision, expiry, ticket, data, artifact_hash, reply_hash),
        )
    return dict(ticket=ticket, reply=reply)


def receive(path, response, now, crash=False):
    """A fresh connection checks authority and staged bytes inside one write transaction."""
    with write(path) as db:
        fence, revision, allowed, scope, clock, kind, artifact_hash, reply_hash = (
            db.execute("SELECT * FROM authority").fetchone()
        )
        if type(now) is not int or now < clock:
            return "clock-invalid"
        db.execute("UPDATE authority SET clock=?", (now,))
        if not allowed:
            return "inactive"
        row = db.execute(
            "SELECT ticket,expiry,artifact,digest,expected FROM stage WHERE fence=? AND revision=?",
            (fence, revision),
        ).fetchone()
        if not row or row[0] != response["ticket"]:
            return "fenced"
        ticket, expiry, data, digest, expected = row
        if now >= expiry:
            return "expired"
        if ticket != bridge.digest(
            [scope, fence, revision, expiry, kind, artifact_hash, reply_hash]
        ):
            return "fenced"
        if sha(data) != artifact_hash or digest != artifact_hash:
            return "artifact-drift"
        reply = response["reply"]
        if (
            expected != reply_hash
            or bridge.digest(reply) != reply_hash
            or any(reply[k] != "MATCH" for k in ("geometry", "camera", "baseColor"))
        ):
            return "inconclusive"
        updated = db.execute(
            "INSERT OR IGNORE INTO receipt VALUES(?,?,?,?)",
            (revision, fence, ticket, digest),
        )
        if not updated.rowcount:
            return "duplicate"
        if crash:
            os._exit(72)  # Hard stop in disposable subprocess before SQLite commit
        return "local-only"


def inspect(path):
    with closing(sqlite3.connect(path)) as db:
        current = db.execute("SELECT fence,revision,allowed FROM authority").fetchone()
        receipts = db.execute("SELECT fence,revision,digest FROM receipt").fetchall()
        return dict(
            history=db.execute("SELECT * FROM history ORDER BY fence").fetchall(),
            receipts=len(receipts),
            current=bool(current[2] and any(r[:2] == current[:2] for r in receipts)),
            delivery="BLOCKED",
        )


def simulate(entries, artifact="capture.json"):
    records = {}
    entry = entries["cycles-finish"]
    for name in [
        *entries,
        "revoke",
        "expiry",
        "supersede",
        "restart",
        "rollback",
        "drift",
        "substitution",
        "crash",
        "wrong_bytes",
        "wrong_reply",
        "false_match",
    ]:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "private.sqlite"
            fixture = entries.get(name, entry)
            if name == "false_match":
                fixture = entries["cycles-lens"]
            initialize(path, fixture[0], artifact)
            if name in ("wrong_bytes", "wrong_reply", "false_match"):
                req, reply, data = fixture
                if name == "wrong_bytes":
                    data = entries["cycles-plain"][2]
                if name == "wrong_reply":
                    reply = entries["cycles-plain"][1]
                if name == "false_match":
                    reply = dict(reply, camera="MATCH")
                try:
                    stage(path, (req, reply, data))
                except ValueError as error:
                    records[name] = dict(outcomes=[str(error)], **inspect(path))
                    continue
                raise RuntimeError("substitution accepted")
            response = stage(path, fixture)
            log = []
            if name == "revoke":
                change(path, "revoke")
            elif name == "supersede":
                newer = stage(path, fixture)
                log.append(receive(path, response, 2))
                response = newer
            elif name == "restart":
                change(path, "restart")
            elif name == "rollback":
                log.append(receive(path, response, 1))
                change(path, "rollback")
            elif name == "drift":
                with write(path) as db:
                    db.execute("UPDATE stage SET artifact=?", (b"altered",))
            elif name == "substitution":
                response["reply"] = entries["cycles-plain"][1]
            elif name == "crash":
                proc = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(Path(__file__).resolve()),
                        "--crash",
                        str(path),
                    ],
                    input=json.dumps(response),
                    text=True,
                    timeout=20,
                )
                if proc.returncode != 72 or inspect(path)["receipts"]:
                    raise RuntimeError("crash trial failed")
                log.append("exit-72-uncommitted")
                change(path, "restart")
            now = 10 if name == "expiry" else 3
            log.append(receive(path, response, now))
            log.append(receive(path, response, now))
            records[name] = dict(outcomes=log, **inspect(path))
    return records


def run(raw=None):
    entries = load(raw)
    return dict(
        source=sha((BRIDGE / "results.json").read_bytes()),
        implementation=sha(Path(__file__).read_bytes()),
        artifact="capture.json" if raw is None else "raw.exr",
        staged={name: sha(row[2]) for name, row in entries.items()},
        trials=simulate(entries, "capture.json" if raw is None else "raw.exr"),
    )


if __name__ == "__main__":
    if sys.argv[1:2] == ["--crash"]:
        receive(Path(sys.argv[2]), json.load(sys.stdin), 1, crash=True)
        raise RuntimeError("did not reach crash point")
    print(
        json.dumps(
            run(Path(sys.argv[1]) if len(sys.argv) > 1 else None),
            sort_keys=True,
            indent=2,
        )
    )
