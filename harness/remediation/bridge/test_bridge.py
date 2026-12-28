"""Replay captures from the retained synthetic R1 FX02 packet."""

from hashlib import sha256
import gzip
import json
from pathlib import Path
import tempfile
import unittest

from campaign import Fence
from verify import digest, compare, verify

HERE = Path(__file__).resolve().parent


class Bridge(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((HERE / "results.json").read_text())
        self.packet = json.loads(
            gzip.decompress((HERE / "observations.json.gz").read_bytes())
        )
        self.base = json.loads(self.packet["base"])

    def test_replay(self):
        expected = {
            "cycles-plain": ("MATCH", "MATCH", True),
            "cycles-finish": ("MATCH", "MATCH", True),
            "cycles-shift": ("DIFFERENT", "MATCH", False),
            "cycles-lens": ("MATCH", "DIFFERENT", False),
            "mitsuba-plain": ("MATCH", "MATCH", False),
            "mitsuba-finish": ("MATCH", "MATCH", False),
        }
        for row in self.rows:
            req = row["request"]
            raw = self.packet["captures"][req["attempt"]]
            for data, key in [
                (raw, req["files"]["capture.json"]),
                (self.packet["base"], req["files"]["baseline.json"]),
                (self.packet["manifest"], req["manifest"]),
            ]:
                self.assertEqual(sha256(data.encode()).hexdigest(), key)
            self.assertEqual(req["baseline"], self.base["baseline"]["id"])
            self.assertEqual(
                req["baseline"], json.loads(self.packet["manifest"])["baseline"]
            )
            observed = compare(self.base, json.loads(raw), req["engine"], req["mode"])
            self.assertEqual(dict(binding=digest(req), **observed), row["reply"])
            self.assertEqual(
                (observed["geometry"], observed["camera"], row["localReceipt"]),
                expected.pop(req["attempt"]),
            )
            self.assertFalse(row["duplicate"])
            self.assertEqual(row["delivery"], "BLOCKED")
        self.assertFalse(expected)

    def test_interrupted(self):
        self.assertEqual(
            self.rows[1]["interruption"], dict(exit=-9, lateAccepted=False, receipts=0)
        )

    def test_binding(self):
        request = self.rows[1]["request"]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in request["files"]:
                (folder / name).write_bytes(b"fixture")
                request["files"][name] = sha256(b"fixture").hexdigest()
            reply = dict(self.rows[1]["reply"], binding=digest(request))
            f = Fence(folder, request)
            self.assertFalse(f.complete(dict(reply, binding="expired")))
            self.assertFalse(f.complete(dict(reply, camera="BLOCKED")))
            self.assertFalse(f.complete(reply))
            for name in ["capture.json", "raw.exr"]:
                request["attempt"] = name
                reply["binding"] = digest(request)
                f = Fence(folder, request)
                (folder / name).write_bytes(b"changed")
                self.assertFalse(f.complete(reply))
                with self.assertRaises(ValueError):
                    verify(folder, request)
                (folder / name).write_bytes(b"fixture")
            request["attempt"] = "positive"
            reply["binding"] = digest(request)
            f = Fence(folder, request)
            self.assertTrue(f.complete(reply))
            self.assertFalse(f.complete(reply))
            self.assertFalse(Fence(folder, request).complete(reply))
            request["attempt"] = "deleted"
            reply["binding"] = digest(request)
            f = Fence(folder, request)
            (folder / "capture.json").unlink()
            self.assertFalse(f.complete(reply))
            del request["files"]["capture.json"]
            with self.assertRaises(ValueError):
                Fence(folder, request)

    def test_missing_and_changed(self):
        data = json.loads(self.packet["captures"]["mitsuba-finish"])
        mesh = next(iter(data["items"].values()))
        mesh["faces"][0] += 1
        self.assertEqual(
            compare(self.base, data, "mitsuba", "finish")["geometry"], "DIFFERENT"
        )
        data["items"].popitem()
        with self.assertRaises(ValueError):
            compare(self.base, data, "mitsuba", "finish")
