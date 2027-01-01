"""Prompt 14. Reconstruct the two decisions from artefacts without importing app code."""

import json
import unittest
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / "harness/stage1/stills/evidence"
APP = ROOT / "prototype"
WORKERS = dict(
    executor="project.py",
    guidance="guidance.py",
    importer="importer/worker.py",
    launcher="jobs.py",
    pipeline="pipeline.py",
    planner="dialogue.py",
    policy="approval.py",
    renderer="render/worker.py",
    verifier="render/verify.py",
)


def digest(value):
    return sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


class Receipts(unittest.TestCase):
    def test_plan_to_artifact(self):
        for archive in (ARCHIVE, Path(__file__).with_name("run")):
            with self.subTest(archive=archive.name):
                self.reconstruct(archive)

    def reconstruct(self, archive):
        history = json.loads((archive / "history.json").read_bytes())
        baseline = file_hash(archive / "baseline.json")
        previous = None
        for prefix, label, color, version in (
            ("", "sage", "#668676", 10),
            ("detail-", "clay", "#ba684c", 14),
        ):
            with self.subTest(profile=label):
                report = json.loads((archive / (prefix + "report.json")).read_bytes())
                (published,) = [
                    i
                    for i, e in enumerate(history)
                    if e == dict(action="render", report=report)
                ]
                proof = report["lineage"]
                plan = proof["operation"]
                (turn,) = [e for e in history[:published] if e.get("proposal") == plan]
                self.assertEqual(turn["prompt"], "Make Accent " + label)
                self.assertEqual(plan["instruction"], digest([None, turn["prompt"]]))
                self.assertEqual(
                    plan["id"], digest({k: v for k, v in plan.items() if k != "id"})
                )
                self.assertEqual(plan["version"], version - 2)
                self.assertEqual(plan["target"], "Accent")
                self.assertEqual(plan["color"], color)
                for field, value in turn["grounding"].items():
                    self.assertEqual(plan[field], value)
                receipt = proof["approval"]
                self.assertEqual(receipt["action"], "approve")
                self.assertEqual(receipt["id"], plan["id"])
                self.assertEqual(receipt["version"], version - 1)
                self.assertEqual(receipt["resultVersion"], version)
                self.assertTrue(plan["issued"] <= receipt["at"] < plan["expires"])
                self.assertEqual(history[published - 5], receipt)
                self.assertEqual(proof["baseline"], baseline)
                self.assertEqual(proof["source"], file_hash(APP / "importer/room.fbx"))
                self.assertEqual(
                    proof["manifest"], file_hash(archive / "manifest.json")
                )
                for key in ("project", "baseline", "manifest", "source", "camera"):
                    self.assertEqual(proof[key], plan[key])
                scene = json.loads((APP / "importer/expected.json").read_bytes())
                (target,) = [o for o in scene["objects"] if o["id"] == "Accent"]
                self.assertEqual(target["color"], plan["before"])
                target["color"] = color
                self.assertEqual(digest(scene), receipt["result"])
                self.assertEqual(proof["scene"], receipt["result"])
                self.assertEqual(
                    proof["workers"],
                    {k: file_hash(APP / v) for k, v in WORKERS.items()},
                )
                job = report["job"]
                request = history[published - 4]["request"]
                self.assertEqual(proof, history[published - 4]["lineage"])
                self.assertEqual(job["binding"], digest(proof))
                self.assertEqual(job["id"], digest([request, digest(proof)]))
                self.assertEqual(job["version"], version)
                self.assertEqual(proof["view"]["parent"], previous)
                previous = job["id"]
                self.assertEqual(
                    report["png"], file_hash(archive / (prefix + "still.png"))
                )
                self.assertEqual(
                    report["capture"], file_hash(archive / (prefix + "capture.json"))
                )
                self.assertEqual(proof["delivery"], "BLOCKED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
