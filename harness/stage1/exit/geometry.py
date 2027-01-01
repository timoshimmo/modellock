"""Prompt 14. Replay the pinned Atrium geometry evidence without Blender."""

import json
import unittest
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from prototype.render.verify import check

ROOT = Path(__file__).resolve().parents[3]
IMPORT = ROOT / "prototype/importer"
ARCHIVE = ROOT / "harness/stage1/stills/evidence"


def encode(data):
    return json.dumps(
        data, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def read(name):
    return json.loads((ARCHIVE / name).read_bytes())


class Atrium(unittest.TestCase):
    def setUp(self):
        self.base = read("baseline.json")
        self.scene = json.loads((IMPORT / "expected.json").read_bytes())
        self.identity = digest(encode(self.base))

    def test_snapshot(self):
        """GEO-QA-001 subset. Match archived inputs and the rollback result."""
        pins = json.loads((IMPORT / "pins.json").read_bytes())
        self.assertEqual(pins["source"], digest((IMPORT / "room.fbx").read_bytes()))
        self.assertEqual(pins["scene"], digest(encode(self.scene)))
        self.assertEqual(
            self.base,
            dict(
                **pins,
                schema="room/1",
                importer=digest((IMPORT / "worker.py").read_bytes()),
                manifest=digest((ARCHIVE / "manifest.json").read_bytes()),
            ),
        )
        history = read("history.json")
        (upload,) = (e for e in history if e["action"] == "upload" and "baseline" in e)
        (rollback,) = (e for e in history if e["action"] == "rollback")
        self.assertEqual(upload["source"], pins["source"])
        self.assertEqual(upload["baseline"], self.identity)
        self.assertEqual(rollback["baseline"], self.identity)
        self.assertEqual(rollback["result"], pins["scene"])

    def test_inventory(self):
        """SCN-QA-001/002/005 and GEO-QA-002 subsets. Check digest coverage only."""
        objects = self.scene["objects"]
        parents = {o["id"]: o["parent"] for o in objects}
        self.assertEqual((len(objects), len(parents)), (79, 79))
        self.assertEqual(sum(p is not None for p in parents.values()), 68)
        for name in parents:
            seen = set()
            while name is not None:
                self.assertNotIn(name, seen)
                seen.add(name)
                name = parents[name]
        self.assertEqual([c["id"] for c in self.scene["cameras"]], ["Interior"])
        signatures = {
            o["id"]: digest(
                encode({k: o[k] for k in ("id", "parent", "vertices", "faces")})
            )
            for o in objects
        }
        self.assertEqual(
            encode(
                dict(
                    schema="protected/1",
                    space="world metres Z-up",
                    objects=signatures,
                    cameras=self.scene["cameras"],
                )
            ),
            (ARCHIVE / "manifest.json").read_bytes(),
        )

    def test_render_differences(self):
        """GEO-T-002 subset. Challenge the actual verifier with isolated edits."""
        for prefix in ("", "detail-"):
            report = read(prefix + "report.json")
            lineage, job = report["lineage"], report["job"]
            self.assertEqual(lineage["baseline"], self.identity)
            self.assertEqual(lineage["manifest"], self.base["manifest"])
            self.assertEqual(lineage["view"]["camera"], self.scene["cameras"][0])
            scene = deepcopy(self.scene)
            (accent,) = (o for o in scene["objects"] if o["id"] == "Accent")
            self.assertEqual(lineage["operation"]["target"], accent["id"])
            accent["color"] = lineage["operation"]["color"]
            self.assertEqual(digest(encode(scene)), lineage["scene"])
            raw = (ARCHIVE / (prefix + "capture.json")).read_bytes()
            self.assertEqual(digest(raw), report["capture"])
            png = (ARCHIVE / (prefix + "still.png")).read_bytes()
            token = digest(encode([job["id"], job["attempt"]]))
            for case in (
                "control",
                "vertex",
                "winding",
                "parent",
                "camera",
                "appearance",
            ):
                with self.subTest(profile=job["profile"], case=case):
                    capture = json.loads(raw)
                    part = capture["objects"][0]
                    if case == "vertex":
                        part["vertices"][0][0] += 0.001
                    elif case == "winding":
                        part["faces"][0].reverse()
                    elif case == "parent":
                        part["parent"] = "Floor"
                    elif case == "camera":
                        capture["cameras"][0]["near"] += 0.01
                    elif case == "appearance":
                        part["roughness"] = 0.25
                    actual = check(encode(scene), capture, png, job["profile"], token)
                    self.assertEqual(
                        actual,
                        dict(
                            geometry=case not in ("vertex", "winding", "parent"),
                            camera=case != "camera",
                            appearance=case != "appearance",
                            png=report["png"],
                        ),
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
