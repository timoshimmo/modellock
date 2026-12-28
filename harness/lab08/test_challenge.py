"""QA holdouts beyond M01–M24. Assertions do not use verifier normalization."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from assurance import verify


ROOT = Path(__file__).resolve().parents[1] / "lab07"


def named(candidate, name):
    return next(o for o in candidate["scene"]["objects"] if o["name"] == name)


class Challenge(unittest.TestCase):
    def setUp(self):
        self.fbx = json.loads((ROOT / "scene.json").read_bytes())
        self.ifc = json.loads((ROOT / "ifc.json").read_bytes())

    def evaluate(self, base, candidate):
        before = deepcopy((base, candidate))
        result = verify(base, candidate)
        self.assertEqual((base, candidate), before)
        self.assertEqual(result["delivery"], "BLOCKED")
        return result["comparison"]

    def test_reordered_occurrences(self):
        for base in (self.fbx, self.ifc):
            c = deepcopy(base)
            c["scene"]["objects"].reverse()
            self.assertEqual(self.evaluate(base, c)["geometry"], "SAME")

    def test_partial_pose_evidence(self):
        for key in ("world", "local"):
            with self.subTest(key=key):
                c = deepcopy(self.fbx)
                named(c, "UnitB")[key][7] += 0.06
                self.assertIn(self.evaluate(self.fbx, c)["geometry"], ("CHANGED", "BLOCKED"))

    def test_camera_shift_and_combined_drift(self):
        for drift in (False, True):
            c = deepcopy(self.fbx)
            c["scene"]["cameras"][0]["shift_x"] -= 0.018
            if drift:
                c["scene"]["meshes"][0]["vertices"][0][0] += 0.125
            r = self.evaluate(self.fbx, c)
            self.assertEqual(r["camera"], "CHANGED")
            self.assertEqual(r["geometry"], "CHANGED" if drift else "SAME")

    def test_active_camera_binding(self):
        c = deepcopy(self.fbx)
        c["scene"]["activeCamera"] = named(c, "View")["id"]
        self.assertEqual(self.evaluate(self.fbx, c)["camera"], "CHANGED")

    def test_winding_only(self):
        c = deepcopy(self.fbx)
        c["scene"]["meshes"][0]["faces"][0].reverse()
        self.assertIn(self.evaluate(self.fbx, c)["geometry"], ("CHANGED", "BLOCKED"))

    def test_visibility(self):
        c = deepcopy(self.fbx)
        named(c, "Right")["visible"] = False
        self.assertEqual(self.evaluate(self.fbx, c)["geometry"], "CHANGED")

    def test_appearance_evidence(self):
        for kind in ("uv", "missing_digest", "roughness"):
            with self.subTest(kind=kind):
                c = deepcopy(self.fbx)
                s = c["scene"]
                if kind == "uv":
                    s["meshes"][0]["uv"][0][0][0] += 0.125
                elif kind == "missing_digest":
                    s["assets"][0]["sha256"] = None
                else:
                    s["materials"][0]["roughness"] = 0.333
                self.assertIn(self.evaluate(self.fbx, c)["appearance"], ("CHANGED", "BLOCKED"))

    def test_missing_camera_node(self):
        c = deepcopy(self.fbx)
        c["scene"]["objects"].remove(named(c, "View"))
        self.assertIn(self.evaluate(self.fbx, c)["camera"], ("CHANGED", "BLOCKED"))

    def test_invalid_geometry_evidence(self):
        for kind in ("missing_coordinate", "negative_index", "unknown_unit", "origin"):
            with self.subTest(kind=kind):
                c = deepcopy(self.fbx)
                m = c["scene"]["meshes"][0]
                if kind == "missing_coordinate":
                    m["vertices"][3][1] = None
                elif kind == "negative_index":
                    c["vertexMap"] = {m["id"]: list(range(len(m["vertices"])))}
                    m["faces"][0][0] -= len(m["vertices"])
                elif kind == "unknown_unit":
                    c["frame"]["unit"] = "unknown"
                else:
                    c["frame"]["origin"] = [13.0, 0.0, 0.0]
                r = self.evaluate(self.fbx, c)
                if kind == "origin":
                    self.assertIn(r["geometry"], ("CHANGED", "BLOCKED"))
                else:
                    self.assertEqual(r["geometry"], "BLOCKED")

    def test_ifc_partial_controls(self):
        for edit in ("unchanged", "guid", "mesh", "paint"):
            with self.subTest(edit=edit):
                c = deepcopy(self.ifc)
                if edit == "guid":
                    named(c, "Bench A")["sourceId"] = "0yHMxR2EPN19UBOJZ6$d4F"
                elif edit == "mesh":
                    c["scene"]["meshes"][0]["vertices"][0][0] += 0.005
                elif edit == "paint":
                    c["scene"]["materials"][0]["rgb"][1] -= 0.2
                r = self.evaluate(self.ifc, c)
                self.assertEqual(r["camera"], "BLOCKED")
                self.assertEqual(r["geometry"], "CHANGED" if edit in ("guid", "mesh") else "SAME")
                if edit == "paint":
                    self.assertEqual(r["appearance"], "CHANGED")
