"""R2 local controls for ING-QA-006 and MAT-QA-001/002."""

from datetime import datetime, timezone
import inspect
import json
from pathlib import Path
import tempfile
import unittest

from prototype import inventory, jobs

HERE = Path(__file__).resolve().parent
WORKER = HERE / "worker.py"
SUMMARY = HERE / "summary.json"


def trial():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        jobs.execute(WORKER, folder)
        panels = folder / "panels"
        report = json.loads((panels / "audit.json").read_bytes())
        for name, case in report["cases"].items():
            source = (panels / name / "panels.fbx").read_bytes()
            jobs.need(jobs.sha(source) == case["fbxSha256"])
            try:
                jobs.import_room(source)
            except jobs.Denied as exc:
                if str(exc) != "UNSUPPORTED_FIXTURE":
                    raise
            else:
                raise AssertionError("Panel fixture admitted as room")
            case.update(
                inventory.classify(case["objects"], case["materials"], case["textures"])
            )
    report.update(
        schema="panel-audit/1",
        dateUTC=datetime.now(timezone.utc).date().isoformat(),
        workerSha256=jobs.sha(WORKER.read_bytes()),
        classifierSha256=jobs.sha(inspect.getsource(inventory.classify).encode()),
        reviewer="pending",
        registry="synthetic only",
        status="partial",
        verified=False,
        roomAdmission="UNSUPPORTED_FIXTURE",
        recovered="Two single-slot quads. Only linked Base Color images and UV corners tested.",
        unavailable=[
            "Authorship of other channels, environment and render settings",
            "No cameras or lights authored",
            "Geometry fidelity and rendered appearance not assessed",
        ],
    )
    return report


class PanelEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = trial()
        cls.cases = cls.report["cases"]

    def test_dependencies(self):
        both = ["Oak.png", "Slate.png"]
        expected = {
            "complete": ([], both, []),
            "packed": (both, [], []),
            "oneMissing": ([], ["Oak.png"], ["Slate.png"]),
            "bothMissing": ([], [], both),
            "noSlateUV": ([], both, []),
        }
        self.assertEqual(self.cases.keys(), expected.keys())
        for key, (embedded, external, missing) in expected.items():
            with self.subTest(case=key):
                self.assertEqual(
                    self.cases[key]["textures"],
                    dict(embedded=embedded, external=external, missing=missing),
                )

    def test_uv_and_material_assignments(self):
        corners = {"PanelUV": [[0, 0], [1, 0], [1, 1], [0, 1]]}
        for key, case in self.cases.items():
            for panel in ("Oak", "Slate"):
                with self.subTest(case=key, panel=panel):
                    material = panel + " finish"
                    image = panel + ".png"
                    expected = {} if (key, panel) == ("noSlateUV", "Slate") else corners
                    self.assertEqual(
                        case["objects"][panel],
                        dict(material=material, uv=list(expected), corners=expected),
                    )
                    self.assertEqual(
                        case["materials"][material],
                        dict(channels={"Base Color": image}, textures=[image]),
                    )

    def test_classification(self):
        expected = {
            "complete": ("complete", "complete", "complete", []),
            "packed": ("complete", "complete", "complete", []),
            "oneMissing": ("partial", "complete", "missing assets", ["Slate"]),
            "bothMissing": (
                "missing assets",
                "missing assets",
                "missing assets",
                ["Oak", "Slate"],
            ),
            "noSlateUV": ("partial", "complete", "partial", ["Slate"]),
        }
        for key, (status, oak, slate, incomplete) in expected.items():
            with self.subTest(case=key):
                self.assertEqual(self.cases[key]["classification"], status)
                self.assertEqual(self.cases[key]["areas"], dict(Oak=oak, Slate=slate))
                self.assertEqual(self.cases[key]["incomplete"], incomplete)
        self.assertFalse(self.report["verified"])

    def test_archived_observations(self):
        def stable(report):
            # Byte hashes include volatile Blender exporter metadata and temp paths.
            datetime.strptime(report.pop("dateUTC"), "%Y-%m-%d")
            hashes = {key: case["fbxSha256"] for key, case in report["cases"].items()}
            self.assertEqual(len(set(hashes.values())), 3)
            for key in ("oneMissing", "bothMissing"):
                self.assertEqual(hashes[key], hashes["complete"])
            for case in report["cases"].values():
                self.assertRegex(case.pop("fbxSha256"), r"^[0-9a-f]{64}$")
            return report

        self.assertEqual(
            stable(json.loads(SUMMARY.read_bytes())),
            stable(json.loads(jobs.encode(self.report))),
        )


if __name__ == "__main__":
    print(json.dumps(trial(), indent=2, sort_keys=True))
