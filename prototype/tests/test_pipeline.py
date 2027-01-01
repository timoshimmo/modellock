"""RND-QA-006, 007, 012–014 and VER-QA-010 in a local synthetic workspace.

The importer boundary returns the pinned candidate. The renderer double
deterministically injects crashes and cancellation at stage boundaries. The
actual SQLite store, plan authorisation, job transitions and fences run here.
"""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from prototype import jobs, project, pipeline


ROOM = json.loads((jobs.ROOT / "importer/expected.json").read_bytes())
KEY = "1a82dcff-0123-4567-a91c-0123456789ab"


class Pipeline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "local.sqlite"
        self.owner = self.connect()
        state = self.owner.state()
        with patch.object(jobs, "import_room", return_value=ROOM):
            for action, fields in (
                ("upload", {}),
                ("select", {"camera": "Interior"}),
                ("propose", {"prompt": "Make Accent sage"}),
            ):
                state = self.owner.change(
                    action,
                    dict(project=state["project"], version=state["version"], **fields),
                    jobs.SAMPLE.read_bytes() if action == "upload" else b"",
                )
        self.applied = self.owner.change(
            "approve",
            dict(
                project=state["project"],
                version=state["version"],
                id=state["proposal"]["id"],
            ),
        )
        self.scope = dict(
            project=self.applied["project"], version=self.applied["version"]
        )
        self.request = dict(self.scope, key=KEY, profile="room-cpu-v1", view="Interior")

    def connect(self):
        client = project.Project(self.path)
        self.addCleanup(client.db.close)
        return client

    def queue(self):
        state = self.owner.change("render", self.request)
        job = state["job"]
        self.assertEqual((job["status"], job["attempt"]), ("QUEUED", 1))
        return dict(self.scope, id=job["id"], attempt=job["attempt"])

    def assert_withheld(self, status):
        state = self.owner.state()
        self.assertEqual(state["job"]["status"], status)
        self.assertEqual(state["phase"], "APPLIED")
        self.assertEqual(state["version"], self.applied["version"])
        self.assertEqual(state["baseline"], self.applied["baseline"])
        self.assertEqual(state["scene"], self.applied["scene"])
        self.assertIsNone(state["report"])
        self.assertEqual(state["outputs"], [])
        for counter in ("completed", "charges", "gpuSeconds"):
            self.assertEqual(state["job"]["usage"][counter], 0)
        return state["job"]

    def test_admission_denies_invalid_scope_features_and_names(self):
        for change in (
            dict(profile="unknown-gpu-final"),
            dict(profile=""),
            dict(view=""),
            dict(view="../Interior"),
            dict(view="a" * 41),
            dict(key=""),
            dict(version=self.scope["version"] - 1),
            dict(project="foreign"),
            dict(camera="Unapproved"),
        ):
            with self.subTest(change=change), self.assertRaises(jobs.Denied):
                self.owner.change("render", dict(self.request, **change))
        self.assertEqual(self.owner.state(), self.applied)

    def test_duplicate_submits_race_across_two_connections(self):
        barrier = Barrier(2)

        def submit(_):
            peer = project.Project(self.path)
            try:
                barrier.wait(timeout=5)
                return peer.change("render", self.request)
            finally:
                peer.db.close()

        with ThreadPoolExecutor(2) as workers:
            first, second = workers.map(submit, range(2))
        self.assertEqual(first, second)
        self.assertEqual(self.owner.state(), first)
        self.assertEqual(len(first["job"]["events"]), 1)
        for changed in (dict(view="Other"), dict(profile="room-detail-v1")):
            with self.subTest(changed=changed), self.assertRaises(jobs.Denied):
                self.owner.change("render", dict(self.request, **changed))
        self.assertEqual(self.owner.state(), first)

    def test_capacity_exhaustion_before_queue(self):
        with patch.object(pipeline, "CAPACITY", 0):
            with self.assertRaisesRegex(jobs.Denied, "CAPACITY_UNAVAILABLE"):
                self.owner.change("render", self.request)
        self.assertEqual(self.owner.state(), self.applied)

    def test_capacity_change_does_not_block_receipt_retrieval(self):
        self.queue()
        queued = self.owner.state()
        with patch.object(pipeline, "CAPACITY", 0):
            self.assertEqual(self.owner.change("render", self.request), queued)
        self.assertEqual(self.owner.state(), queued)

    def test_missing_verifier_at_launch_retains_job_for_retry(self):
        token = self.queue()
        with (
            patch.object(jobs, "VERIFY", self.path.parent / "absent.py"),
            patch.object(jobs, "still") as worker,
        ):
            self.owner.run(token["id"], token["attempt"])
            failed = self.assert_withheld("FAILED")
            worker.assert_not_called()
        self.assertEqual(failed["error"], "VERIFIER_UNAVAILABLE")
        self.assertTrue(failed["retryable"])
        self.assertEqual(self.owner.state()["job"], failed)
        retry = self.owner.change("retry", token)["job"]
        self.assertEqual(retry["id"], token["id"])
        self.assertEqual(retry["attempt"], 2)

    def test_code_drift_does_not_rebind_accepted_job(self):
        token = self.queue()
        before = self.owner.state()["job"]
        drifted = dict(project.version_info(), verifier="a" * 64)
        with (
            patch.object(project, "version_info", return_value=drifted),
            patch.object(jobs, "still") as worker,
        ):
            self.assertEqual(self.owner.state()["job"], before)
            self.owner.run(token["id"], 1)
            failed = self.assert_withheld("FAILED")
            worker.assert_not_called()
        self.assertEqual(self.owner.state()["job"], failed)
        self.assertEqual(failed["error"], "STALE_SCENE")
        self.assertFalse(failed["retryable"])
        for key in ("binding", "id", "key"):
            self.assertEqual(failed[key], before[key])

    def test_stale_attempt_cannot_cancel_or_replace_queued_job(self):
        token = self.queue()
        for changed in (dict(attempt=0), dict(attempt=True), dict(id="wrong")):
            with self.subTest(changed=changed), self.assertRaises(jobs.Denied):
                self.owner.change("cancel", dict(token, **changed))
        for action in ("reset", "rollback"):
            with self.subTest(action=action), self.assertRaises(jobs.Denied):
                self.owner.change(action, self.scope)
        self.assert_withheld("QUEUED")

    def test_clock_regression_cancel(self):
        token = self.queue()
        start = self.owner.state()["job"]["events"][0]["at"]
        with patch("prototype.project.time.time", return_value=start - 30):
            self.owner.change("cancel", token)
        cancelled = self.assert_withheld("CANCELLED")
        self.assertEqual(cancelled["events"][-1]["at"], start - 30)
        self.assertEqual(cancelled["events"][-1]["seq"], 2)

    def test_clock_regression_recovery_and_capacity(self):
        token = self.queue()
        start = self.owner.state()["job"]["events"][0]["at"]
        with patch("prototype.project.time.time", return_value=start - 30):
            self.connect().recover()
            interrupted = self.assert_withheld("FAILED")
            self.assertEqual(interrupted["error"], "INTERRUPTED")
            self.owner.change("retry", token)
            with patch.object(
                jobs, "still", side_effect=jobs.Denied("WORKER_CRASH")
            ) as worker:
                self.owner.run(token["id"], 2)
                worker.assert_called_once()
        failed = self.assert_withheld("FAILED")
        self.assertEqual([e["seq"] for e in failed["events"]], list(range(1, 6)))
        self.assertEqual(failed["events"][-1]["at"], start - 30)
        self.assertFalse(failed["retryable"])

    def test_capacity_lost_after_admission(self):
        token = self.queue()
        with (
            patch.object(pipeline, "CAPACITY", 0),
            patch.object(jobs, "still") as worker,
        ):
            self.owner.run(token["id"], 1)
            worker.assert_not_called()
            failed = self.assert_withheld("FAILED")
            self.assertEqual(failed["error"], "CAPACITY_UNAVAILABLE")
            self.assertTrue(failed["retryable"])
            with self.assertRaisesRegex(jobs.Denied, "CAPACITY_UNAVAILABLE"):
                self.owner.change("retry", token)
        self.assertEqual(self.owner.change("retry", token)["job"]["attempt"], 2)

    def test_queued_cancel_is_terminal(self):
        token = self.queue()
        self.owner.change("cancel", token)
        job = self.assert_withheld("CANCELLED")
        self.assertFalse(job["retryable"])
        self.assertEqual(job["events"][-1]["reason"], "REMOVED_FROM_QUEUE")
        self.assertEqual([e["status"] for e in job["events"]], ["QUEUED", "CANCELLED"])
        with self.assertRaises(jobs.Denied):
            self.owner.change("retry", token)
        self.assertEqual(self.owner.state()["job"], job)

    def cancel_at(self, stop):
        token = self.queue()
        peer = self.connect()
        observed = []

        def interrupt(scene, profile, stage, cancelled):
            for status in ("PREPARING", "RENDERING", "VERIFYING"):
                if status != "PREPARING":
                    stage(status)
                observed.append(peer.state()["job"]["status"])
                if status == stop:
                    peer.change("cancel", token)
                    # A worker crash racing an accepted stop must not enable retry.
                    raise jobs.Denied("WORKER_CRASH")

        with patch.object(jobs, "still", side_effect=interrupt):
            self.owner.run(token["id"], token["attempt"])
        self.assertEqual(observed[-1], stop)
        job = self.assert_withheld("CANCELLED")
        self.assertEqual(
            [e["status"] for e in job["events"]], ["QUEUED", *observed, "CANCELLED"]
        )
        self.assertFalse(job["retryable"])
        self.assertEqual(job["events"][-1]["reason"], "STOP_DURING_" + stop)

    def test_cancel_preparing(self):
        self.cancel_at("PREPARING")

    def test_cancel_rendering(self):
        self.cancel_at("RENDERING")

    def test_cancel_verifying(self):
        self.cancel_at("VERIFYING")

    def test_crashed_renderer_restarts_with_new_attempt_token(self):
        token = self.queue()
        observed = []

        def crash(scene, profile, stage, cancelled):
            observed.append(stage("RENDERING"))
            raise jobs.Denied("WORKER_CRASH")

        with patch.object(jobs, "still", side_effect=crash):
            self.owner.run(token["id"], 1)
            first = self.assert_withheld("FAILED")
            self.assertEqual(first["error"], "WORKER_CRASH")
            self.assertTrue(first["retryable"])
            self.owner.change("retry", token)
            self.owner.run(token["id"], 2)
        second = self.assert_withheld("FAILED")
        self.assertFalse(second["retryable"])
        self.assertEqual([e["attempt"] for e in second["events"]], [1] * 4 + [2] * 4)
        self.assertEqual(second["events"][4]["reason"], "RETRY")
        self.assertEqual(observed, [pipeline.token(first), pipeline.token(second)])
        self.assertNotEqual(*observed)

    def test_late_result_after_cancellation_cannot_publish(self):
        token = self.queue()
        peer = self.connect()
        before = self.owner.db.execute("select count(*) from blobs").fetchone()
        observed = []

        def late(scene, profile, stage, cancelled):
            stage("RENDERING")
            stage("VERIFYING")
            observed.append(cancelled())
            peer.change("cancel", token)
            observed.append(cancelled())
            evidence = jobs.LAB / "stage1/ai/evidence"
            image = (evidence / "still.png").read_bytes()
            capture = (evidence / "capture.json").read_bytes()
            return (
                image,
                capture,
                dict(geometry=True, camera=True, appearance=True, png=jobs.sha(image)),
            )

        with patch.object(jobs, "still", side_effect=late):
            self.owner.run(token["id"], token["attempt"])
        self.assertEqual(observed, [False, True])
        self.assert_withheld("CANCELLED")
        self.assertEqual(
            before, self.owner.db.execute("select count(*) from blobs").fetchone()
        )

    def test_deterministic_failure_cannot_retry(self):
        token = self.queue()
        with patch.object(jobs, "still", side_effect=jobs.Denied("INVALID_OUTPUT")):
            self.owner.run(token["id"], 1)
        job = self.assert_withheld("FAILED")
        self.assertFalse(job["retryable"])
        with self.assertRaises(jobs.Denied):
            self.owner.change("retry", token)

    def test_interruption_recovery_and_bounded_retry(self):
        token = self.queue()
        self.connect().recover()
        interrupted = self.assert_withheld("FAILED")
        self.assertTrue(interrupted["retryable"])
        retry = self.owner.change("retry", token)["job"]
        self.assertEqual(retry["id"], token["id"])
        self.assertEqual((retry["attempt"], retry["status"]), (2, "QUEUED"))
        with self.assertRaises(jobs.Denied):
            self.owner.change("cancel", token)
        with patch.object(jobs, "still", side_effect=jobs.Denied("WORKER_CRASH")):
            self.owner.run(token["id"], 2)
        exhausted = self.assert_withheld("FAILED")
        self.assertFalse(exhausted["retryable"])
        self.assertEqual(
            exhausted["events"][: len(interrupted["events"])], interrupted["events"]
        )
        with self.assertRaises(jobs.Denied):
            self.owner.change("retry", dict(token, attempt=2))


class TransitionContract(unittest.TestCase):
    """The control path can model completion, but only the verifier can publish."""

    def test_transition_order_and_single_completion(self):
        request = dict(
            project="local", version=4, key=KEY, profile="room-cpu-v1", view="Interior"
        )
        for invalid in (-1, True, float("inf")):
            with self.assertRaisesRegex(jobs.Denied, "INVALID_TIME"):
                pipeline.create(request, {}, invalid)
        job = pipeline.create(request, {}, 1)
        for at, status in enumerate(
            ("PREPARING", "RENDERING", "VERIFYING", "COMPLETE"), 2
        ):
            self.assertEqual(job["usage"]["completed"], 0)
            earlier = pipeline.advance(job, status, at - 2)
            self.assertEqual(earlier["events"][-1]["seq"], at)
            self.assertEqual(earlier["events"][-1]["at"], at - 2)
            with self.assertRaisesRegex(jobs.Denied, "INVALID_TIME"):
                pipeline.advance(job, status, float("nan"))
            if status != "COMPLETE":
                with self.assertRaisesRegex(jobs.Denied, "INVALID_TRANSITION"):
                    pipeline.advance(job, "COMPLETE", at)
            job = pipeline.advance(job, status, at)
        self.assertEqual(job["usage"]["completed"], 1)
        self.assertEqual(job["usage"]["charges"], 0)
        self.assertEqual([e["at"] for e in job["events"]], [1, 2, 3, 4, 5])
        for stale in ("CANCELLED", "COMPLETE", "QUEUED", "FAILED"):
            with self.subTest(stale=stale), self.assertRaises(jobs.Denied):
                pipeline.advance(job, stale, 6)
