"""Negative controls over a fresh Cycles capture of the pinned room."""

from hashlib import sha256
import json
from struct import pack
import unittest
import zlib

from prototype import jobs
from prototype.render.verify import check, check_png, unique


def chunk(tag, payload):
    return (
        pack(">I", len(payload)) + tag + payload + pack(">I", zlib.crc32(tag + payload))
    )


class Preview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = (jobs.ROOT / "importer/expected.json").read_bytes()
        cls.png, cls.raw, cls.checks = jobs.still(json.loads(cls.job))

    def setUp(self):
        self.obs = json.loads(self.raw)

    def test_positive(self):
        self.assertEqual(
            self.checks,
            dict(
                geometry=True,
                camera=True,
                appearance=True,
                png=sha256(self.png).hexdigest(),
            ),
        )
        self.assertEqual(check(self.job, self.obs, self.png), self.checks)

    def test_geometry(self):
        for field in ("parent", "vertices", "faces"):
            with self.subTest(field=field):
                capture = json.loads(self.raw)
                part = capture["objects"][0]
                if field == "parent":
                    part["parent"] = "Spliced"
                elif field == "vertices":
                    part["vertices"][0][1] += 1e-9
                else:
                    part["faces"][0].reverse()
                self.assertEqual(
                    check(self.job, capture, self.png),
                    dict(self.checks, geometry=False),
                )

    def test_camera(self):
        for field in ("near", "far", "fov", "matrix", "shift", "dof"):
            with self.subTest(field=field):
                capture = json.loads(self.raw)
                view = capture["cameras"][0]
                if field == "matrix":
                    view[field][0][3] += 1e-10
                elif field == "shift":
                    view[field][0] = 1e-6
                elif field == "dof":
                    view[field] = 0  # integer masquerading as boolean
                else:
                    view[field] += 1e-8
                self.assertEqual(
                    check(self.job, capture, self.png), dict(self.checks, camera=False)
                )

    def test_appearance(self):
        self.obs["objects"][0]["rgba"][0] += 0.001
        self.assertEqual(
            check(self.job, self.obs, self.png), dict(self.checks, appearance=False)
        )

    def test_protected_job_and_capture_both_changed(self):
        job = json.loads(self.job)
        job["objects"][0]["vertices"][0][0] += 1
        self.obs["objects"][0]["vertices"][0][0] += 1
        encoded = jobs.encode(job)
        self.obs["scene"] = jobs.sha(encoded)
        with self.assertRaises(ValueError):
            check(encoded, self.obs, self.png)

    def test_profile_and_binding(self):
        for bad in (
            dict(self.obs, scene=""),
            dict(self.obs, png=""),
            dict(self.obs, profile=dict(self.obs["profile"], samples=1)),
        ):
            with self.assertRaises(ValueError):
                check(self.job, bad, self.png)
        with self.assertRaises(ValueError):
            json.loads('{"id":1,"id":2}', object_pairs_hook=unique)

    def test_corrupt_chunks_and_invalid_rows(self):
        header = self.png[:33]
        end = self.png[-12:]
        pixels = bytes(450 * 2401)
        malformed = [header + end, self.png + b"!", header[:-1] + b"!" + self.png[33:]]
        for rows in (pixels[:-1], pixels + b"x", b"\x05" + pixels[1:]):
            malformed.append(header + chunk(b"IDAT", zlib.compress(rows)) + end)
        for data in malformed:
            with self.assertRaises(ValueError):
                check_png(data)

    def test_job_identity(self):
        key = sha256(self.job + b"local test").hexdigest()
        bound = dict(self.obs, job=key)
        self.assertEqual(check(self.job, bound, self.png, job_id=key), self.checks)
        for capture, other in [
            (bound, None),
            (self.obs, key),
            (bound, "f" * 64),
            (dict(bound, job="xyz"), "xyz"),
        ]:
            with self.assertRaises(ValueError):
                check(self.job, capture, self.png, job_id=other)

    def test_profile_replacement(self):
        for wrong in ("room-detail-v1", "unknown", "room-cpu-v1\n", None):
            with self.assertRaises(ValueError):
                check(self.job, self.obs, self.png, wrong)
        with self.assertRaises(ValueError):
            check_png(self.png, "room-detail-v1")

    def test_readback_controls(self):
        for field, child, bad in (
            ("color", "exposure", 0.25),
            ("color", "display", "unmanaged"),
            ("build", "binary", "0" * 64),
            ("studio", "strength", 0.0),
            ("studio", "lights", []),
        ):
            altered = json.loads(self.raw)
            altered["profile"][field][child] = bad
            with self.subTest(field=field, child=child), self.assertRaises(ValueError):
                check(self.job, altered, self.png)
        self.obs["profile"]["material"] = "unsupported"
        with self.assertRaises(ValueError):
            check(self.job, self.obs, self.png)
