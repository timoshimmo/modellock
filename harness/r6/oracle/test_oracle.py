import hashlib
import json
import struct
import unittest

from harness.r6.oracle.controls import HERE, bitmap, compare, design, encode, trial


class Oracle(unittest.TestCase):
    def test_replay(self):
        proof = trial()
        self.assertEqual(json.loads((HERE / "evidence.json").read_text()), proof)
        self.assertEqual(len(proof["requests"]), 4)
        self.assertEqual(set(proof["requests"].values()), {"NOT_RUN"})
        self.assertEqual(proof["delivery"], "BLOCKED")
        self.assertEqual(len(proof["synthetic"]), 12)
        for control in proof["synthetic"].values():
            self.assertEqual(set(control.values()), {"EXACT_CONTROL"})

    def test_physical_reference(self):
        shell = design("FX01")
        rich = design("FX02")
        self.assertFalse(shell["appearance"] or shell["camera"])
        self.assertEqual(shell["inventory"], rich["inventory"])
        self.assertEqual(len(shell["inventory"]["solids"]), 12)
        p = shell["points"]
        self.assertEqual(p["left.max"], [950, 200, 3200])
        self.assertEqual(p["lintel.min"], [950, 0, 2200])
        self.assertEqual(p["right.min"], [2000, 0, 0])
        self.assertEqual(p["unit1.arm.min"], [4400, 2500, 450])
        self.assertEqual(
            encode("FX01", "ft", "RH_Z_UP")["points"]["X"], ["2500/127", "0", "0"]
        )
        self.assertEqual(
            encode("FX02", "m", "RH_Y_UP")["points"]["eye"], ["3", "3/2", "-13/20"]
        )
        self.assertEqual(
            set(rich["inventory"]["solids"]), set(rich["appearance"]["slots"])
        )

    def test_frustum(self):
        model = design("FX02")
        p = model["points"]
        view = model["camera"]["Primary"]
        ex, ey, ez = p["eye"]
        self.assertEqual(p["target"], [ex, 3100, ez])
        for key in model["inventory"]["solids"]:
            if key.startswith("unit"):
                for bound in ("min", "max"):
                    x, y, z = p[key + "." + bound]
                    self.assertTrue(view["near_mm"] < y - ey < view["far_mm"])
                    for displacement, width in zip((x - ex, z - ez), view["sensor_mm"]):
                        self.assertLess(
                            2 * abs(displacement) * view["lens_mm"], (y - ey) * width
                        )

    def test_assets(self):
        for channel, record in design("FX02")["appearance"]["assets"].items():
            payload = bitmap(channel)
            self.assertEqual(len(payload), 246)
            self.assertEqual(hashlib.sha256(payload).hexdigest(), record["sha256"])
            self.assertEqual(struct.unpack_from("<iiHH", payload, 18), (8, 8, 1, 24))
            self.assertEqual(
                payload[54:60],
                bytes([0, 0, 0, 255, 0, 32])
                if channel == "chart"
                else bytes([16] * 3 + [48] * 3),
            )

    def test_dimensions(self):
        challenges = trial()["diagnostics"]
        for dimension, names in [
            ("geometry", ["mirror", "parent", "opening"]),
            ("camera", ["eye", "lens"]),
            ("appearance", ["asset", "binding", "uv"]),
        ]:
            for name in names:
                self.assertEqual(challenges[name][dimension], "CHANGED")
            for name in ("axis", "scale"):
                self.assertEqual(challenges[name][dimension], "CHANGED")
        for name, dim in [
            ("missing_view", "camera"),
            ("missing_mesh", "geometry"),
            ("missing_look", "appearance"),
        ]:
            self.assertEqual(challenges[name][dim], "BLOCKED")
        self.assertEqual(set(challenges["unknown_basis"].values()), {"BLOCKED"})

    def test_inconclusive(self):
        for invalid in ["1e99999999", "3/0", None, True, 0]:
            obj = encode("FX02", "mm", "RH_Z_UP")
            obj["points"]["eye"][1] = invalid
            self.assertEqual(set(compare("FX02", obj).values()), {"BLOCKED"})
        obj = encode("FX02", "mm", "RH_Z_UP")
        obj["inventory"]["groups"]["unit1"]["mirrorX"] = 1
        self.assertEqual(compare("FX02", obj)["geometry"], "BLOCKED")
        del obj["points"]["target"]
        self.assertEqual(set(compare("FX02", obj).values()), {"BLOCKED"})
