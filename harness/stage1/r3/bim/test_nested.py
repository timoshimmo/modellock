"""FBX diagnostic. No general importer or routes enabled."""

from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from prototype import jobs
from prototype.importer import worker

HERE = Path(__file__).resolve().parent
WORKER = HERE / "worker.py"


def mapping(report):
    models = [
        (uid, name.encode(), b"EMPTY" if kind == "Null" else kind.encode())
        for uid, name, kind in report["models"]
    ]
    nodes = report["imported"]["nodes"]
    return worker.model_ids(
        models, [SimpleNamespace(name=k, type=v["type"]) for k, v in nodes.items()]
    )


def trial():
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        jobs.execute(WORKER, directory)
        report = json.loads((directory / "result.json").read_bytes())
        source = (directory / "nested.fbx").read_bytes()
        jobs.need(jobs.sha(source) == report["sourceSha256"])
        try:
            jobs.import_room(source)
        except jobs.Denied as exc:
            if str(exc) != "UNSUPPORTED_FIXTURE":
                raise
        else:
            raise AssertionError("nested FBX admitted")
    mapping(report)
    differences = {}
    for name, before in report["authored"]["nodes"].items():
        after = report["imported"]["nodes"][name]
        diff = differences[name] = dict(
            changed=sorted(k for k in before if before[k] != after[k])
        )
        if "worldM" in before:
            diff["maxAbsComponentM"] = max(
                abs(a - b)
                for p, q in zip(before["worldM"], after["worldM"], strict=True)
                for a, b in zip(p, q, strict=True)
            )
    report.update(
        differences=differences,
        schema="synthetic-nested/1",
        fixture="Nested-01",
        dateUTC=datetime.now(timezone.utc).date().isoformat(),
        reviewer="pending",
        workerSha256=jobs.sha(WORKER.read_bytes()),
        adapterSha256=jobs.sha(jobs.IMPORT.read_bytes()),
        registry="synthetic only",
        roomAdmission="UNSUPPORTED_FIXTURE",
        verified=False,
        baselineSha256=jobs.digest(report["imported"]),
    )
    return report


class Nested(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = trial()
        cls.before = cls.report["authored"]
        cls.after = cls.report["imported"]

    def test_identity(self):
        self.assertEqual(
            set(mapping(self.report)), {"Bay", "Site", "West", "East", "Detail", "Wide"}
        )
        for field, value in ((0, None), (1, None), (2, "Mesh"), (1, "Absent"), (0, 0)):
            modified = deepcopy(self.report)
            cameras = [r for r in modified["models"] if r[2] == "Camera"]
            cameras[0][field] = value if value is not None else cameras[1][field]
            with self.assertRaises(ValueError):
                mapping(modified)

    def test_cameras(self):
        self.assertEqual(self.before["active"], "Wide")
        self.assertIsNone(self.after["active"])
        for name, lens in (("Detail", 65), ("Wide", 24)):
            camera = self.after["nodes"][name]
            self.assertEqual(
                (camera["parent"], camera["lensMm"], camera["projection"]),
                ("Site", lens, "PERSP"),
            )
            self.assertNotEqual(camera["clipM"], self.before["nodes"][name]["clipM"])

    def test_topology_and_assignments(self):
        self.assertEqual(self.after["nodes"]["Bay"]["parent"], "Site")
        for name in ("East", "West"):
            before = self.before["nodes"][name]
            after = self.after["nodes"][name]
            self.assertEqual(after["parent"], "Bay")
            for field in ("vertices", "faces", "triangles", "uv"):
                self.assertEqual(before[field], after[field])
            self.assertGreater(self.report["differences"][name]["maxAbsComponentM"], 0)
            self.assertEqual(before["slots"] == after["slots"], name == "East")
            for field in ("faceSlots", "triangleSlots"):

                def resolved(record):
                    return [
                        (record["slots"][i], record["rgba"][i]) for i in record[field]
                    ]

                self.assertEqual(resolved(before), resolved(after))

    def test_isolated_tint(self):
        expected = deepcopy(self.after)
        east = expected["nodes"]["East"]
        self.assertEqual(east["slots"][0], "Tile")
        east["slots"][0] = "Tile.001"
        east["rgba"][0] = [0.125, 0.25, 0.5, 1]
        self.assertEqual(expected, self.report["changed"])
        self.assertTrue(self.report["restored"])

    def test_archive(self):
        def stable(report):
            mapping(report)
            datetime.strptime(report.pop("dateUTC"), "%Y-%m-%d")
            self.assertRegex(report.pop("sourceSha256"), r"^[0-9a-f]{64}$")
            for model in report["models"]:
                model[0] = None
            return report

        self.assertEqual(
            stable(json.loads((HERE / "summary.json").read_bytes())),
            stable(deepcopy(self.report)),
        )


if __name__ == "__main__":
    print(json.dumps(trial(), sort_keys=True, allow_nan=False))
