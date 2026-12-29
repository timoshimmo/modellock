"""Local E09 sandbox. Only the controller's temporary SQLite namespace is used."""

from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
R2 = HERE.parents[1] / "r2/authority"


def digest(value):
    return sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def access(db, handle, now, operation, stop=None):
    """Serialized commit/read gate. The controller supplies logical time."""
    if type(now) is not int or now < 0:
        return "clock-invalid"
    db.execute("BEGIN IMMEDIATE")
    db.row_factory = sqlite3.Row
    auth = db.execute("SELECT * FROM authority").fetchone()
    if now < auth["clock"]:
        return "clock-invalid"
    db.execute("UPDATE authority SET clock=?", (now,))
    if not auth["allowed"]:
        return "revoked"
    stage = db.execute(
        "SELECT * FROM stage WHERE fence=? AND revision=?",
        (auth["fence"], auth["revision"]),
    ).fetchone()
    namespace = db.execute("SELECT id FROM namespace").fetchone()[0]
    if not stage or handle != [namespace, stage["ticket"]]:
        return "fenced"
    if now >= stage["expiry"]:
        return "expired"
    ticket = digest(
        [
            auth["scope"],
            auth["fence"],
            auth["revision"],
            stage["expiry"],
            auth["kind"],
            auth["expected_artifact"],
            auth["expected_reply"],
        ]
    )
    if ticket != stage["ticket"] or stage["expected"] != auth["expected_reply"]:
        return "binding-mismatch"
    checksum = auth["expected_artifact"]
    if sha256(stage["artifact"]).hexdigest() != checksum or stage["digest"] != checksum:
        return "stage-drift"
    key = (auth["revision"], auth["fence"], ticket, checksum)
    if not db.execute(
        "SELECT 1 FROM receipt WHERE revision=? AND fence=? AND ticket=? AND digest=?",
        key,
    ).fetchone():
        return "missing-receipt"
    obj = db.execute(
        "SELECT body FROM private_object WHERE revision=? AND fence=? AND ticket=? AND digest=?",
        key,
    ).fetchone()
    if obj:
        if sha256(obj[0]).hexdigest() != checksum:
            return "object-drift"
        return "duplicate" if operation == "publish" else "private-read"
    if operation == "read":
        return "absent"
    if operation != "publish":
        raise ValueError("invalid operation")
    db.execute(
        "INSERT INTO private_object VALUES (?,?,?,?,?)", (*key, stage["artifact"])
    )
    if stop == "before-commit":
        os._exit(73)
    db.execute("INSERT INTO journal VALUES (?,?,?,?)", key)
    return "private-insert"


def worker():
    command = json.loads(sys.stdin.readline())
    path = Path(command["path"])
    role = command["role"]
    if role == "stage":
        sys.path.insert(0, str(R2))
        import trial

        raw = command["raw"]
        entry = trial.load(Path(raw) if raw else None)[command["case"]]
        response = trial.stage(path, entry)
        with closing(sqlite3.connect(path)) as db:
            namespace = db.execute("SELECT id FROM namespace").fetchone()[0]
        return dict(handle=[namespace, response["ticket"]], response=response)
    if role not in ("publish", "read"):
        raise ValueError("unknown role")
    if command.get("pause"):
        print("waiting", flush=True)
        if input() != "resume":
            raise ValueError("missing release")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA synchronous=FULL")
        result = access(
            db, command["handle"], command["now"], role, command.get("stop")
        )
    if result == "private-insert" and command.get("stop") == "after-commit":
        os._exit(74)
    return result


if __name__ == "__main__":
    print(json.dumps(worker()))
