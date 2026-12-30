from hashlib import sha256
import json
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "evidence.json").read_bytes())
DESIGNS = json.loads((HERE.parents[1] / "r6/oracle/evidence.json").read_bytes())[
    "designs"
]


class Roundtrip(TestCase):
    def test_receipts(self):
        runs = json.loads((HERE / "runs.json").read_bytes())
        self.assertEqual(len(runs), 2)
        for run in runs:
            self.assertEqual(set(run), {"FX01", "FX02"})
            for k, v in run.items():
                self.assertTrue({"relative.fbx", "control.blend"} <= v.keys())
                if k == "FX02":
                    self.assertIn("embedded.fbx", v)
                raw = json.dumps(DATA[k], allow_nan=False, sort_keys=True).encode()
                self.assertEqual(
                    v["report.json"],
                    dict(bytes=len(raw), sha256=sha256(raw).hexdigest()),
                )

    def test_hierarchy_and_meshes(self):
        for k, data in DATA.items():
            expected = data["source"]
            self.assertEqual(
                set(data["meshes"]), set(DESIGNS[k]["inventory"]["solids"])
            )
            for readback in [data, *data["other"].values()]:
                self.assertEqual(readback["tree"], expected["tree"])
                self.assertTrue(readback["tree"]["unit1"]["negative"])
                self.assertFalse(readback["tree"]["unit0"]["negative"])
                for name, m in readback["meshes"].items():
                    self.assertEqual(len(m["vertices"]), 8)
                    self.assertEqual(len(m["faces"]), 12)
                    self.assertNotEqual(
                        m["vertices"], expected["meshes"][name]["vertices"]
                    )
                    for field in ("faces", "slots", "chart_uv", "shared"):
                        self.assertEqual(m[field], expected["meshes"][name][field])
                    if name.startswith("unit"):
                        self.assertEqual(len(m["shared"]), 2)

    def test_views(self):
        self.assertFalse(DATA["FX01"]["views"])
        data = DATA["FX02"]
        self.assertEqual(data["source"]["active"], "Primary")
        for readback in (data, data["other"]["embedded"]):
            self.assertIsNone(readback["active"])
            view = readback["views"]["Primary"]
            self.assertEqual(view["lens"], 14)
            for field in ("world", "clip"):
                self.assertNotEqual(
                    view[field], data["source"]["views"]["Primary"][field]
                )
            self.assertEqual(readback["lights"]["Lamp"]["lumens"], 800)

    def test_transport(self):
        r = DATA["FX02"]
        assets = DESIGNS["FX02"]["appearance"]["assets"]
        for readback, packed in ((r, False), (r["other"]["embedded"], True)):
            for name, key, channel in (
                ("chart", "Base Color", "chart"),
                ("oak", "Roughness", "roughness"),
            ):
                image = readback["shaders"][name][key]
                self.assertIs(image["packed"], packed)
                self.assertEqual(image["sha256"], assets[channel]["sha256"])
                self.assertEqual(image["size"], [8, 8])
