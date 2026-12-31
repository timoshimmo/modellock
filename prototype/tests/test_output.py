"""Fault injection for RND-QA-007/008 and VER-QA-002/011."""

import json
import sys
import unittest
from unittest.mock import patch

from prototype import jobs
from prototype.tests import test_pipeline as fixture


class Publication(unittest.TestCase):
    setUp = fixture.Pipeline.setUp
    connect = fixture.Pipeline.connect
    queue = fixture.Pipeline.queue
    assert_withheld = fixture.Pipeline.assert_withheld

    def simulate(self, token, fault=None):
        # Substitute only the Blender child. Bind an archived sage capture
        # to the simulated attempt and run the real verifier and publisher.
        real = jobs.execute
        evidence = jobs.LAB / "stage1/stills/evidence"

        def worker(script, folder, cancelled):
            if script != jobs.RENDER:
                return real(script, folder, cancelled)
            png = (evidence / "still.png").read_bytes()
            if fault == "truncated":
                png = png[:-7]
            (folder / "still.png").write_bytes(png)
            if fault == "missing":
                return
            capture = json.loads((evidence / "capture.json").read_bytes())
            if fault != "stale":
                capture["job"] = (folder / "job.txt").read_text()
            capture["png"] = jobs.sha(png)
            (folder / "capture.json").write_bytes(jobs.encode(capture))

        with patch.object(jobs, "execute", side_effect=worker):
            self.owner.run(token["id"], token["attempt"])

    def reject(self, fault, error):
        token = self.queue()
        sql = "select count(*) from blobs"
        before = self.owner.db.execute(sql).fetchone()
        self.simulate(token, fault)
        failed = self.assert_withheld("FAILED")
        self.assertEqual(failed["error"], error)
        self.assertFalse(failed["retryable"])
        self.assertEqual(self.owner.db.execute(sql).fetchone(), before)

    def test_missing_capture(self):
        self.reject("missing", "INVALID_OUTPUT")

    def test_truncated_png_with_updated_hash(self):
        self.reject("truncated", "VERIFICATION_BLOCKED")

    def test_capture_from_another_attempt(self):
        self.reject("stale", "VERIFICATION_BLOCKED")

    def test_retry_then_duplicate_and_late_cancel(self):
        token = self.queue()
        with patch.object(jobs, "still", side_effect=jobs.Denied("WORKER_CRASH")):
            self.owner.run(token["id"], 1)
        self.assert_withheld("FAILED")
        self.owner.change("retry", token)
        retry = dict(token, attempt=2)
        self.simulate(retry)
        result = self.owner.state()
        self.assertEqual(result["job"]["status"], "COMPLETE")
        self.assertEqual(len(result["outputs"]), 1)
        self.assertEqual(result["job"]["usage"]["completed"], 1)
        self.assertEqual(result["job"]["usage"]["charges"], 0)
        self.assertEqual(result, self.owner.change("render", self.request))
        with self.assertRaises(jobs.Denied):
            self.owner.change("cancel", retry)
        self.assertEqual(result, self.owner.state())
        # Simulated disk damage on read, leaving the test store unchanged.
        original = self.owner.read
        with patch.object(
            self.owner,
            "read",
            side_effect=lambda key: b"broken"
            if key == result["report"]["png"]
            else original(key),
        ):
            with self.assertRaises((ValueError, jobs.Denied)):
                self.owner.state()

    def test_real_child_cancellation_and_timeout(self):
        for timeout, callback, reason in (
            (10, iter([False, True]).__next__, "STALE_ATTEMPT"),
            (0.1, None, "WORKER_TIMEOUT"),
        ):
            with (
                self.subTest(reason=reason),
                self.assertRaisesRegex(jobs.Denied, reason),
            ):
                jobs.supervise(
                    [sys.executable, "-IS", "-c", "import time; time.sleep(60)"],
                    self.path.parent,
                    {},
                    timeout,
                    callback,
                )
