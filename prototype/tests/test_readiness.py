"""Adverse handoffs on a synthetic job. Never touch a live store."""

from copy import deepcopy
from email.message import Message
from unittest import TestCase
from unittest.mock import patch

from prototype import jobs, provenance, server, project
from prototype.tests import test_output


class Upload(TestCase):
    def test_headers_before_body(self):
        good = Message()
        for key, value in [
            ("Content-Type", "application/octet-stream"),
            ("Content-Length", "100"),
            ("X-Project", "local"),
            ("X-Version", "1"),
        ]:
            good[key] = value
        self.assertEqual(server.request_size(good, True), 100)
        for key in good.keys() + ["Transfer-Encoding", "Content-Encoding"]:
            headers = deepcopy(good)
            headers[key] = "duplicate"
            with self.subTest(key=key), self.assertRaises(jobs.Denied):
                server.request_size(headers, True)
        for key, value in [
            ("Content-Type", "text/html"),
            ("Content-Length", "+100"),
            ("Content-Length", "250001"),
        ]:
            headers = deepcopy(good)
            headers.replace_header(key, value)
            with self.subTest(key=key), self.assertRaises(jobs.Denied):
                server.request_size(headers, True)


class Recovery(TestCase):
    setUp = test_output.Publication.setUp
    queue = test_output.Publication.queue
    connect = test_output.Publication.connect
    simulate = test_output.Publication.simulate
    assert_withheld = test_output.Publication.assert_withheld

    def test_late_provider_success_cannot_publish_over_retry(self):
        token = self.queue()
        peer = self.connect()

        def displaced(scene, profile, stage, cancelled):
            stage("RENDERING")
            stage("VERIFYING")
            peer.recover()
            peer.change("retry", token)
            self.assertTrue(cancelled())
            return b"late", b"late", {}

        with patch.object(jobs, "still", side_effect=displaced) as worker:
            self.owner.run(token["id"], 1)
        worker.assert_called_once()
        job = self.assert_withheld("QUEUED")
        self.assertEqual(job["attempt"], 2)
        self.simulate(dict(token, attempt=2))
        self.assertEqual(len(peer.state()["outputs"]), 1)

    def test_claim_expires_after_dispatch(self):
        token = self.queue()

        def expired(scene, profile, stage, cancelled):
            stage("RENDERING")
            with patch("prototype.project.time.monotonic", return_value=float("inf")):
                stage("VERIFYING")

        with patch.object(jobs, "still", side_effect=expired):
            self.owner.run(token["id"], 1)
        job = self.assert_withheld("FAILED")
        self.assertEqual(job["error"], "WORKER_TIMEOUT")
        self.assertTrue(job["retryable"])

    def test_strict_executor_shape(self):
        base = test_output.fixture.ROOM
        for mutate in ("root", "order", "missing"):
            altered = deepcopy(base)
            if mutate == "root":
                altered["new"] = True
            elif mutate == "order":
                altered["objects"].reverse()
            else:
                del altered["objects"][0]["faces"]
            with (
                self.subTest(mutate=mutate),
                self.assertRaisesRegex(jobs.Denied, "VERIFICATION_BLOCKED"),
            ):
                project.verify_result(base, altered, self.applied["manifest"], None)

    def test_broken_references(self):
        self.simulate(self.queue())
        report = self.owner.state()["report"]
        path = report["lineage"]
        altered = deepcopy(report)
        del altered["job"]["events"][-1]["at"]
        with self.assertRaisesRegex(jobs.Denied, "INCOMPLETE_LINEAGE:job.events"):
            provenance.require_links(altered)
        read = self.owner.read
        for key in (
            "source",
            "baseline",
            "manifest",
            "audit",
            "facts",
            "png",
            "capture",
        ):
            identity = (report if key in report else path)[key]

            def damaged(k):
                if k == identity:
                    raise jobs.Denied("missing")
                return read(k)

            with (
                self.subTest(key=key),
                patch.object(self.owner, "read", side_effect=damaged),
                self.assertRaisesRegex(jobs.Denied, "INCOMPLETE_LINEAGE:" + key),
            ):
                self.owner.state()
        for key in (
            "operation.versions",
            "view.camera",
            "workers.policy",
            "approval.result",
            "settings.engine",
        ):
            parent, field = key.split(".")
            altered = deepcopy(report)
            del altered["lineage"][parent][field]
            with (
                self.subTest(key=key),
                self.assertRaisesRegex(jobs.Denied, "INCOMPLETE_LINEAGE:" + key),
            ):
                provenance.require_links(altered)
            altered["lineage"][parent][field] = "stale"
            with self.assertRaisesRegex(jobs.Denied, "INVALID_LINEAGE:" + key):
                provenance.match_links(altered["lineage"], path)
