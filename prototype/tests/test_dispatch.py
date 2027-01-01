"""Local dispatch and process lifetime controls for RND-QA-012–014."""

from concurrent.futures import Future, wait
import fcntl
import json
import os
import sqlite3
import sys
import time
import unittest
from unittest.mock import patch

from prototype import jobs, server, provenance
from prototype.tests import test_pipeline as seed


class Dispatch(unittest.TestCase):
    connect = seed.Pipeline.connect
    queue = seed.Pipeline.queue
    assert_withheld = seed.Pipeline.assert_withheld

    def setUp(self):
        seed.Pipeline.setUp(self)
        self.local = self.enterContext(server.Local(self.path))

    def test_submit_rejected_can_retry_once(self):
        token = self.queue()
        with patch.object(self.local.pool, "submit", side_effect=RuntimeError):
            self.assertFalse(self.local.schedule(token))
            failed = self.assert_withheld("FAILED")
            self.assertEqual(failed["error"], "CAPACITY_UNAVAILABLE")
            retry = self.owner.change("retry", token)["job"]
            self.assertEqual(retry["attempt"], 2)
            self.assertFalse(self.local.schedule(retry))
            self.assertFalse(self.assert_withheld("FAILED")["retryable"])

    def test_uncaught_failure_collected_on_http_thread(self):
        token = self.queue()
        with patch.object(server.Project, "run", side_effect=RuntimeError) as run:
            self.assertTrue(self.local.schedule(token))
            self.assertTrue(self.local.schedule(token))
            self.assertFalse(wait(self.local.pending.values(), timeout=5).not_done)
            run.assert_called_once()
        with patch.object(
            self.local.project, "worker_lost", side_effect=sqlite3.OperationalError
        ):
            self.local.service_actions()
        self.assertTrue(self.local.pending)
        self.local.service_actions()
        self.assertEqual(self.assert_withheld("FAILED")["error"], "WORKER_CRASH")
        self.assertFalse(self.local.pending)

    def test_late_failure_cannot_overwrite_retry(self):
        token = self.queue()
        old = Future()
        with patch.object(self.local.pool, "submit", return_value=old):
            self.local.schedule(token)
        self.owner.recover()
        self.owner.change("retry", token)
        old.set_exception(RuntimeError())
        self.local.service_actions()
        self.assertEqual(self.assert_withheld("QUEUED")["attempt"], 2)

    def test_cancelled_future_cannot_replace_user_stop(self):
        token = self.queue()
        work = Future()
        with patch.object(self.local.pool, "submit", return_value=work):
            self.local.schedule(token)
        self.owner.change("cancel", token)
        work.cancel()
        self.local.service_actions()
        self.assert_withheld("CANCELLED")

    def test_replace_cannot_delete_frozen_rows(self):
        db = self.owner.db
        for table in ("history", "blobs", "expired"):
            with self.subTest(table=table), db:
                if table == "expired":
                    db.execute("insert into expired values ('test',0)")
                with self.assertRaisesRegex(sqlite3.IntegrityError, "immutable"):
                    db.execute(
                        f"insert or replace into {table} select * from {table} limit 1"
                    )

    def test_helper_released_after_leader_success(self):
        # Inherit the locked description so a surviving helper holds the lock.
        child = """
import fcntl
import json, subprocess, sys
f = open("held", "w")
fcntl.flock(f, fcntl.LOCK_EX)
subprocess.Popen([sys.executable, "-c", "import time; time.sleep(5)"],pass_fds=[f.fileno()])
"""
        jobs.supervise(
            [sys.executable, "-c", child], self.path.parent, os.environ, 5, None
        )
        deadline = time.monotonic() + 2
        with (self.path.parent / "held").open() as f:
            while True:
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() > deadline:
                        self.fail("helper survived worker exit")
                    time.sleep(0.02)

    def test_rebound_duplicate_baseline_and_scene_denied(self):
        db = self.owner
        original = json.loads(db.read(self.applied["baseline"]))
        state = db.change("reset", self.scope)
        for field in ("schema", "objects"):
            with self.subTest(field=field), db.db:
                base = original.copy()
                if field == "objects":
                    base["scene"] = db.store(
                        b'{"objects":[],' + db.read(base["scene"])[1:]
                    )
                raw = jobs.encode(base)
                if field == "schema":
                    raw = b'{"schema":"invalid",' + raw[1:]
                snapshot = db.store(raw)
                with self.assertRaisesRegex(jobs.Denied, "INVALID_HISTORY"):
                    with db.db:
                        db.append(
                            state["revision"],
                            dict(
                                action="upload",
                                baseline=snapshot,
                                source=base["source"],
                                importRun=provenance.import_id(
                                    state["project"], snapshot
                                ),
                            ),
                        )
                        db.state()

    def test_busy_store_retries_rejected_submission(self):
        token = self.queue()
        self.local.project.db.execute("PRAGMA busy_timeout=10")
        with (
            self.owner.db,
            patch.object(self.local.pool, "submit", side_effect=RuntimeError) as submit,
        ):
            self.owner.db.execute("BEGIN IMMEDIATE")
            self.assertFalse(self.local.schedule(token))
            self.assertTrue(self.local.pending)
            self.local.schedule(token)
            submit.assert_called_once()
        self.local.service_actions()
        self.assertFalse(self.local.pending)
        self.assertEqual(
            self.assert_withheld("FAILED")["error"], "CAPACITY_UNAVAILABLE"
        )
