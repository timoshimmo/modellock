from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import unittest

from report import compare
from wire import HEADER, records, scalar_values

HERE = Path(__file__).parent
REPORT = json.loads((HERE / "evidence.json").read_bytes())


class Oracle(unittest.TestCase):
    def test_header_and_extent(self):
        for blob in (HEADER[:-1], HEADER + pack("<IIIB", 999, 0, 0, 1) + b"P"):
            with self.assertRaises(ValueError):
                list(records(blob))

    def test_scalar(self):
        self.assertEqual(
            scalar_values(b"S" + pack("<I", 4) + b"ViewD" + pack("<d", 42), 2),
            ["View", 42],
        )
        with self.assertRaises(ValueError):
            scalar_values(b"S" + pack("<I", 4) + b"Via", 1)

    def test_orphan(self):
        rows = [
            ("Model", 1, [1, "View", "Camera"]),
            ("NodeAttribute", 2, [2, "Camera", "Camera"]),
            ("C", 3, ["OO", 2, 3]),
        ]
        with self.assertRaises(ValueError):
            compare({}, rows)

    def test_evidence_chain(self):
        self.assertEqual(
            REPORT["readerSHA256"], sha256((HERE / "wire.py").read_bytes()).hexdigest()
        )
        for name, key in REPORT["index"]["lab"].items():
            self.assertEqual(
                key, sha256((HERE.parents[1] / "lab06" / name).read_bytes()).hexdigest()
            )
        assets = REPORT["cases"]["fbx-FX02.json"]["inputs"]
        self.assertEqual(REPORT["metadata"]["sha256"], assets["model.fbx"]["sha256"])
        self.assertEqual(
            REPORT["metadata"]["texture_sha256"], assets["texture.png"]["sha256"]
        )
        self.assertEqual(REPORT["controls"], 82)
        self.assertEqual(
            REPORT["probe"]["socket_creation_denied"], ["IPv4", "IPv6", "Unix"]
        )
        self.assertTrue(all(c["repeat"] for c in REPORT["cases"].values()))

    def test_reproduced_loss(self):
        camera = REPORT["camera"]
        self.assertEqual(camera["authoredActive"], "View")
        self.assertEqual(camera["model"]["name"], "View")
        self.assertEqual(camera["wireDefault"]["value"], "Producer Perspective")
        self.assertIsNone(camera["importedActive"])
        self.assertEqual(camera["unitScaleFactor"]["value"], 100)
        for name in ("NearPlane", "FarPlane"):
            row = camera["fields"][name]
            self.assertNotEqual(row["exportDelta"], 0)
            self.assertNotEqual(row["importDelta"], 0)
            self.assertTrue(row["importedMatchesWireFloat32"])
        self.assertEqual(camera["fields"]["FocalLength"]["wire"]["value"], 42)
        self.assertEqual(REPORT["eligibility"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
