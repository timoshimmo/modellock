"""One private FX02 diagnostic. Interrupt a writer around real SQLite commits."""

from contextlib import contextmanager, closing
from hashlib import sha256
import json
from pathlib import Path
import select
import sqlite3
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "r9/detail"
REPORT = "0492531a5219cdc2f0cbd34eeff9780b1c279a2baf01af8b0af674aaed075b27"
PLATE = "ea49ee84b0bbe3b965e8e5fcbfd9e5ce57a53a9aa742414fe0af62924f2b99ca"


def require(ok):
    if not ok:
        raise ValueError("unresolved private observation")


def validate(report, plate):
    require(sha256(report).hexdigest() == REPORT and sha256(plate).hexdigest() == PLATE)
    data = json.loads(report)
    require(
        data["plate"] == PLATE
        and data["approval"] == "PENDING"
        and data["delivery"] == "BLOCKED"
    )


def initialize(path):
    with closing(sqlite3.connect(path)) as db:
        require(db.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",))
        db.executescript("""
        CREATE TABLE policy (id INTEGER PRIMARY KEY CHECK(id=1), state TEXT NOT NULL);
        INSERT INTO policy VALUES(1,'OPEN');
        CREATE TABLE request (id INTEGER PRIMARY KEY CHECK(id=1), receipt TEXT NOT NULL);
        INSERT INTO request VALUES(1,'NONE');
        CREATE TABLE record (id INTEGER PRIMARY KEY CHECK(id=1), report BLOB NOT NULL, plate BLOB NOT NULL);
        CREATE TABLE journal (seq INTEGER PRIMARY KEY, action TEXT NOT NULL UNIQUE);
        """)


@contextmanager
def locked(path):
    # Reject absent files and competing writers, including a pending revocation.
    with closing(
        sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0)
    ) as db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        yield db


def snapshot(db):
    rows = db.execute("SELECT report,plate FROM record").fetchall()
    if rows:
        validate(*rows[0])
    (state,) = db.execute("SELECT state FROM policy WHERE id=1").fetchone()
    log = [row[0] for row in db.execute("SELECT action FROM journal ORDER BY seq")]
    expected = (["index"] if rows else []) + {
        "OPEN": [],
        "STOPPING": ["stop"],
        "REVOKED": ["stop", "revoke"],
    }[state]
    require(log == expected)
    (receipt,) = db.execute("SELECT receipt FROM request WHERE id=1").fetchone()
    require(receipt in ("NONE", REPORT))
    return dict(
        receipt=receipt,
        state=state,
        history=log,
        records=len(rows),
        inspection="PRIVATE_MATCH"
        if rows and state == "OPEN" and receipt == "NONE"
        else "BLOCKED",
        delivery="BLOCKED",
    )


def inspect(path):
    try:
        with locked(path) as db:
            return snapshot(db)
    except (sqlite3.Error, ValueError, TypeError, KeyError):
        return dict(inspection="BLOCKED", delivery="BLOCKED")


def barrier(phase):
    print(phase, flush=True)
    require(input() == "resume")


def apply(path, action, interruptible=False):
    with locked(path) as db:
        prior = snapshot(db)
        if action == "index":
            require(
                prior["state"] == "OPEN"
                and prior["records"] == 0
                and prior["receipt"] == "NONE"
            )
            payload = [
                (SOURCE / name).read_bytes()
                for name in ("evidence.json", "comparison.png")
            ]
            validate(*payload)
            db.execute("INSERT INTO record VALUES(1,?,?)", payload)
        else:
            old, new = {
                "stop": ("OPEN", "STOPPING"),
                "revoke": ("STOPPING", "REVOKED"),
            }[action]
            require(prior["state"] == old)
            db.execute("UPDATE policy SET state=? WHERE id=1", (new,))
        db.execute("INSERT INTO journal(action) VALUES(?)", (action,))
        snapshot(db)
        if interruptible:
            barrier("before")
        db.commit()
        if interruptible:
            barrier("after")


def interrupt(path, action, phase):
    with subprocess.Popen(
        [sys.executable, "-ISB", str(HERE / "trial.py"), str(path), action],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as child:

        def wait_for(marker):
            require(select.select([child.stdout], [], [], 20)[0])
            require(child.stdout.readline(16) == marker)

        try:
            wait_for(b"before\n")
            during = inspect(path)
            require(during == dict(inspection="BLOCKED", delivery="BLOCKED"))
            if phase == "after":
                child.stdin.write(b"resume\n")
                child.stdin.flush()
                wait_for(b"after\n")
            else:
                require(phase == "before")
            observed = inspect(path)
        finally:
            child.kill()
            child.wait(timeout=5)
        require(child.returncode == -9)
    recovered = inspect(path)
    if phase == "after":
        require(observed == recovered)
    return dict(during=during, at_kill=observed, reopened=recovered)


def accept_stop(path):
    """Single immutable operation on the pinned diagnostic. Acknowledge after commit."""
    with locked(path) as db:
        record = snapshot(db)
        if record["receipt"] == "NONE":
            require(record["state"] == "OPEN")
            db.execute("UPDATE request SET receipt=? WHERE id=1", (REPORT,))
        db.commit()
    return REPORT


def recover(path):
    for state, action in (("OPEN", "stop"), ("STOPPING", "revoke")):
        observed = inspect(path)
        require(observed.get("receipt") == REPORT)
        if observed["state"] == state:
            apply(path, action)
    final = inspect(path)
    require(final.get("state") == "REVOKED")
    return final


def acknowledged():
    cases = {}
    for phase in ("before", "after"):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "private.db"
            initialize(path)
            apply(path, "index")
            require(accept_stop(path) == REPORT)
            row = interrupt(path, "stop", phase)
            require(row["reopened"]["inspection"] == "BLOCKED")
            row["final"] = recover(path)
            require(recover(path) == row["final"])
            cases[phase] = row
    return cases


def campaign():
    cases = {}
    for action in ("index", "stop", "revoke"):
        for phase in ("before", "after"):
            with tempfile.TemporaryDirectory() as root:
                path = Path(root) / "lab.sqlite"
                initialize(path)
                if action != "index":
                    apply(path, "index")
                if action == "revoke":
                    apply(path, "stop")
                row = interrupt(path, action, phase)
                recovered = row["reopened"]
                require((action in recovered["history"]) == (phase == "after"))
                require(
                    (recovered["inspection"] == "PRIVATE_MATCH")
                    == ((action, phase) in {("index", "after"), ("stop", "before")})
                )
                if phase == "before":
                    apply(path, action)
                if action == "index":
                    require(inspect(path)["inspection"] == "PRIVATE_MATCH")
                    apply(path, "stop")
                if action != "revoke":
                    apply(path, "revoke")
                try:
                    apply(path, "index")
                except ValueError:
                    row["late_index"] = "BLOCKED"
                else:
                    raise RuntimeError("stale index")
                row["final"] = inspect(path)
                require(
                    row["final"]["state"] == "REVOKED"
                    and row["final"]["records"] == 1
                    and row["final"]["inspection"] == "BLOCKED"
                )
                cases[action + "_" + phase] = row
    return dict(
        report=REPORT,
        plate=PLATE,
        cases=cases,
        acknowledged=acknowledged(),
        delivery="BLOCKED",
    )


if __name__ == "__main__":
    if len(sys.argv) == 3:
        apply(Path(sys.argv[1]), sys.argv[2], True)
    else:
        print(json.dumps(campaign(), sort_keys=True, indent=2))
