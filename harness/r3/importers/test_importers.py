"""Fixture oracle checks plus optional native replay of pinned controls only."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent


def report(fmt):
    return json.loads((HERE / f"expected-{fmt}.json").read_bytes())


class Evidence(unittest.TestCase):
    def test_ifc(self):
        result = report("ifc")
        self.assertEqual((result["schema"], result["unit"]), ("IFC4", "METRE"))
        objects = result["objects"]
        self.assertEqual(len({o["id"] for o in objects.values()}), 6)
        self.assertEqual(objects["Level 01"]["parent"], "House")
        self.assertEqual(objects["House"]["parent"], "FX02")
        for name, lo, hi, volume in (
            ("Bench A", [2.4, 4.75, 1], [3.6, 5.25, 1.8], 0.48),
            ("Bench B", [4.75, 4.4, 1], [5.25, 5.6, 1.8], 0.48),
            ("Pendant", [3.9, 4.9, 3], [4.1, 5.1, 3.1], 0.004),
        ):
            obj = objects[name]
            self.assertEqual(obj["parent"], "Level 01")
            self.assertEqual(obj["bounds_m"], [lo, hi])
            self.assertEqual(obj["volume_m3"], volume)
            self.assertEqual((obj["vertices"], obj["triangles"]), (8, 12))
            if name.startswith("Bench"):
                self.assertEqual(obj["mapping"], 21)
                self.assertEqual(obj["materials"], ["Ash"])
                self.assertEqual(obj["rgb"], [[0.7, 0.5, 0.3]])

    def test_fbx(self):
        result = report("fbx")
        objects = result["objects"]
        self.assertEqual(len(objects), 10)
        meshes = [x for x in objects.values() if x["type"] == "MESH"]
        self.assertEqual(len(meshes), 6)
        for m in meshes:
            self.assertEqual((m["vertices"], m["faces"], m["uvLoops"]), (8, 6, [24]))
        self.assertEqual(len({m["uvSHA256"] for m in meshes}), 1)
        self.assertEqual(objects["Slab"]["bounds_m"], [[2, -3, -0.2], [6, 0, 0]])
        self.assertTrue(result["shared"])
        for key in ("UnitA", "UnitB"):
            self.assertEqual(objects[key]["slots"], ["Paint", "Steel"])
            self.assertEqual(objects[key]["faceSlots"], [1, 0, 0, 0, 0, 0])
        self.assertEqual(result["materials"]["Tile"]["size"], [2, 2])
        self.assertEqual(result["materials"]["Steel"]["Metallic"], 1)
        self.assertEqual(objects["Lamp"]["power"], 80)
        self.assertEqual(objects["View"]["eye_m"], [7, 4, 3])
        self.assertEqual(objects["View"]["lens_mm"], 42)
        self.assertIsNone(result["activeCamera"])
        self.assertEqual(result["layers"], ["ViewLayer"])
        self.assertFalse(result["world"])

    def test_limits(self):
        for fmt in ("ifc", "fbx"):
            self.assertLess((HERE / f"expected-{fmt}.json").stat().st_size, 4096)
            self.assertEqual(report(fmt)["eligibility"], "BLOCKED")

    @unittest.skipUnless(
        os.getenv("R3_NATIVE") == "1", "requires private pinned synthetic inputs"
    )
    def test_native(self):
        for fmt in ("ifc", "fbx"):
            with self.subTest(fmt=fmt), TemporaryDirectory() as tmp:
                path = Path(tmp)
                names = ["model." + fmt] + (["texture.png"] if fmt == "fbx" else [])
                for name in names:
                    (path / name).write_bytes(
                        (Path("/tmp/r1source") / name).read_bytes()
                    )
                    (path / name).chmod(0o400)
                cmd = (
                    [sys.executable, "-B", "-S"]
                    if fmt == "ifc"
                    else [
                        "/usr/bin/blender",
                        "-b",
                        "--factory-startup",
                        "--disable-autoexec",
                        "-t",
                        "1",
                        "--python-exit-code",
                        "1",
                        "-P",
                    ]
                )
                env = dict(
                    HOME=tmp,
                    PATH="/usr/bin:/bin",
                    TMPDIR=tmp,
                    OPENBLAS_NUM_THREADS="1",
                    OMP_NUM_THREADS="1",
                )
                if fmt == "ifc":
                    env["PYTHONPATH"] = "/tmp/ml07deps"
                subprocess.run(
                    [*cmd, str(HERE / f"{fmt}_job.py")],
                    cwd=tmp,
                    env=env,
                    check=True,
                    timeout=45,
                )
                self.assertEqual(
                    (path / "result.json").read_bytes(),
                    (HERE / f"expected-{fmt}.json").read_bytes(),
                )


if __name__ == "__main__":
    unittest.main()
