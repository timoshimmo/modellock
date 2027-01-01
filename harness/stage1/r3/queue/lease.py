"""Single pinned synthetic admission. No network, renderer, billing or delivery."""

from contextlib import closing, contextmanager
from dataclasses import dataclass
import json
from pathlib import Path
import sqlite3

from prototype import pipeline
from prototype.jobs import digest, encode, need, sha

HISTORY = Path(__file__).resolve().parents[1] / "run/history.json"
HISTORY_SHA = "afd8c063867626adaf0f6d993a80fe3bd50152982cc97ca6d2ba799c71e8b27a"


def admission():
    data = HISTORY.read_bytes()
    need(sha(data) == HISTORY_SHA, "HISTORY_DRIFT")
    events = json.loads(data)
    event = next(e for e in events if "request" in e)
    report = next(e["report"] for e in events if e["action"] == "render")
    pipeline.match(event["lineage"], report["lineage"])
    pipeline.admit(event["request"])
    job = pipeline.create(event["request"], event["lineage"], event["at"])
    pipeline.match(job["id"], report["job"]["id"])
    return job


@dataclass(frozen=True)
class Lease:
    job: str
    generation: int
    worker: str


def marker(job):
    """Simulate the expected completion message, never a render or a PASS."""
    return digest(["queue-rehearsal/1", job["binding"], pipeline.token(job)])


class Queue:
    def __init__(self, path):
        self.path = path
        self.original = admission()

    def submit(self, request):
        pipeline.match(
            request, {k: self.original[k] for k in pipeline.Request.__annotations__}
        )
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS queue(
                slot INTEGER PRIMARY KEY CHECK(slot=1), job BLOB NOT NULL,
                worker TEXT, deadline INTEGER, tick INTEGER DEFAULT 0)""")
            db.execute("""CREATE TABLE IF NOT EXISTS usage(
                job_id TEXT PRIMARY KEY, generation INTEGER NOT NULL,
                message TEXT NOT NULL, units BLOB NOT NULL)""")
            db.execute(
                "INSERT INTO queue(slot,job) VALUES(1,?) ON CONFLICT DO NOTHING",
                (encode(self.original),),
            )
            return self.read(db)["id"]

    def read(self, db):
        job = json.loads(db.execute("SELECT job FROM queue").fetchone()[0])
        # Rebuild from the pinned admission. Never take the job identity, usage
        # or retry budget from a worker or a mutable snapshot.
        replay = self.original
        for event in job["events"][1:]:
            replay = pipeline.advance(
                replay, event["status"], event["at"], event["reason"]
            )
        pipeline.match(job, replay)
        expected = [self.record(job)] if job["status"] == "COMPLETE" else []
        need(
            db.execute("SELECT * FROM usage").fetchall() == expected, "LEDGER_MISMATCH"
        )
        return job

    @staticmethod
    def record(job):
        return (job["id"], job["attempt"], marker(job), encode(job["usage"]))

    @contextmanager
    def transaction(self):
        with closing(sqlite3.connect(self.path, timeout=3)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            job = self.read(db)
            tick, worker, deadline = db.execute(
                "SELECT tick, worker, deadline FROM queue"
            ).fetchone()
            yield db, job, tick, worker, deadline

    def inspect(self):
        with self.transaction() as (db, job, *_):
            ledger = db.execute("SELECT * FROM usage").fetchall()
            return job, ledger

    def elapse(self, seconds):
        # Only the test coordinator advances this virtual clock.
        need(type(seconds) is int and seconds >= 0, "INVALID_TIME")
        with self.transaction() as (db, *_):
            db.execute("UPDATE queue SET tick=tick+?", (seconds,))

    def advance(self, db, job, tick, status, reason=""):
        updated = pipeline.advance(
            job, status, self.original["events"][0]["at"] + tick, reason
        )
        db.execute("UPDATE queue SET job=?", (encode(updated),))
        return updated

    def claim(self, worker: str, *, capacity=True):
        with self.transaction() as (db, job, tick, _, _):
            need(job["status"] == "QUEUED", "UNAVAILABLE")
            need(type(worker) is str and worker, "INVALID_WORKER")
            need(capacity is True, "CAPACITY_UNAVAILABLE")
            pipeline.admit(job)
            self.advance(db, job, tick, "PREPARING")
            db.execute(
                "UPDATE queue SET worker=?, deadline=?",
                (worker, tick + pipeline.CLAIM_SECONDS),
            )
            return Lease(job["id"], job["attempt"], worker)

    def expire(self):
        with self.transaction() as (db, job, tick, _, deadline):
            need(
                job["status"] in pipeline.ACTIVE[1:] and tick >= deadline, "NOT_EXPIRED"
            )
            self.advance(db, job, tick, "FAILED", "WORKER_TIMEOUT")

    def control(self, identity, attempt, status):
        with self.transaction() as (db, job, tick, *_):
            pipeline.same_attempt(job, identity, attempt)
            need(status in ("QUEUED", "CANCELLED"), "INVALID_CONTROL")
            self.advance(db, job, tick, status)

    def signal(self, lease: Lease, status: str, message=""):
        with self.transaction() as (db, job, tick, worker, deadline):
            pipeline.same_attempt(job, lease.job, lease.generation)
            need(worker == lease.worker and worker is not None, "STALE_WORKER")
            if status == "COMPLETE" and job["status"] == "COMPLETE":
                need(message == marker(job), "REPLAY_CONFLICT")
                return "DUPLICATE"
            need(job["status"] in pipeline.ACTIVE[1:] and tick < deadline, "LEASE_LOST")
            if status == "HEARTBEAT":
                db.execute(
                    "UPDATE queue SET deadline=?", (tick + pipeline.CLAIM_SECONDS,)
                )
                return
            if status == "COMPLETE":
                need(message == marker(job), "INVALID_MARKER")
            elif status == "FAILED":
                need(
                    message
                    in ("WORKER_CRASH", "CAPACITY_UNAVAILABLE", "VERIFICATION_BLOCKED"),
                    "INVALID_FAILURE",
                )
            else:
                need(
                    status in ("RENDERING", "VERIFYING") and not message,
                    "INVALID_SIGNAL",
                )
            updated = self.advance(
                db, job, tick, status, message if status == "FAILED" else ""
            )
            if status == "COMPLETE":
                db.execute("INSERT INTO usage VALUES (?,?,?,?)", self.record(updated))
                return "COMMITTED"
