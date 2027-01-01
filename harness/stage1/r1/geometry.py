"""R1 independent Atrium checks. Run with the browser evidence directory."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack, unpack, unpack_from
import sys
import unittest
import zlib

from prototype import jobs
from prototype.project import verify_result
from prototype.render.verify import check

IMPORT = Path(__file__).resolve().parents[3] / "prototype/importer"
AXES = ("geometry", "camera", "appearance")


def encode(data):
    return json.dumps(
        data, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def sha(data):
    return sha256(data).hexdigest()


def f32(number):
    return unpack("<f", pack("<f", number))[0]


def source_records():
    """Only the pinned synthetic FBX 7400. Read its named records and OO links."""
    data = (IMPORT / "room.fbx").read_bytes()
    if sha(data) != "f47c9ebac52ed9cbe7e5631c69c463e1e753391967c4d48f65ff9f158d52ea15":
        raise ValueError("unexpected FBX")

    def ids(kind):
        pattern = kind + rb"L(.{8})S....([^\0]*)\x00\x01" + kind
        return {
            name.decode(): unpack("<q", uid)[0]
            for uid, name in re.findall(pattern, data, re.S)
        }

    links = re.findall(rb"\x01CS\x02\0\0\0OOL(.{8})L(.{8})", data, re.S)
    return (
        data,
        ids(b"Model"),
        ids(b"Geometry"),
        ids(b"Material"),
        [(unpack("<q", a)[0], unpack("<q", b)[0]) for a, b in links],
    )


def array(record, key):
    offset = record.index(key) + len(key)
    count, compressed, size = unpack_from("<III", record, offset)
    raw = record[offset + 12 : offset + 12 + size]
    return unpack(
        f"<{count}{chr(key[-1])}", zlib.decompress(raw) if compressed else raw
    )


class Geometry(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads((IMPORT / "expected.json").read_bytes())
        self.base = self.read("baseline.json")

    def read(self, name):
        return json.loads((self.folder / name).read_bytes())

    def test_snapshot(self):
        """GEO-QA-001. Check immutable inputs through both tints and rollback."""
        pins = json.loads((IMPORT / "pins.json").read_bytes())
        self.assertEqual(pins["source"], sha((IMPORT / "room.fbx").read_bytes()))
        self.assertEqual(pins["scene"], sha(encode(self.scene)))
        self.assertEqual(
            (IMPORT / "facts.json").read_bytes(),
            (self.folder / "facts.json").read_bytes(),
        )
        self.assertEqual(
            self.base,
            dict(
                **pins,
                schema="room/1",
                importer=sha((IMPORT / "worker.py").read_bytes()),
                **{
                    k: sha((self.folder / f"{k}.json").read_bytes())
                    for k in ("manifest", "audit", "facts")
                },
            ),
        )
        history = self.read("history.json")
        (upload,) = (e for e in history if e["action"] == "upload" and "baseline" in e)
        (rollback,) = (e for e in history if e["action"] == "rollback")
        self.assertEqual(upload["source"], pins["source"])
        self.assertEqual(upload["baseline"], sha(encode(self.base)))
        self.assertEqual(rollback["baseline"], upload["baseline"])
        self.assertEqual(rollback["result"], pins["scene"])

    def test_manifest(self):
        """GEO-QA-002. Cross-check mappings and placement against the FBX itself."""
        data, models, meshes, materials, links = source_records()
        facts = self.read("facts.json")
        manifest = self.read("manifest.json")
        audit = self.read("audit.json")
        self.assertEqual(manifest["schema"], "protected/2")
        self.assertEqual(manifest["space"], "world metres Z-up")
        self.assertEqual(manifest["cameras"], self.scene["cameras"])
        for item in (manifest, facts, audit):
            self.assertEqual(item["source"], sha(data))
            self.assertEqual(item["baseline"], sha(encode(self.scene)))
            self.assertEqual(item["objects"].keys(), meshes.keys())
        self.assertEqual(manifest["facts"], self.base["facts"])
        self.assertEqual(audit["facts"], self.base["facts"])
        self.assertEqual(audit["objects"], facts["objects"])
        self.assertEqual(len(set(models.values())), 80)
        self.assertEqual(models.keys(), set(meshes) | {"Interior"})
        self.assertEqual(facts["camera"]["sourceId"], models["Interior"])
        self.assertIn((models["Interior"], 0), links)
        parts = self.scene["objects"]
        self.assertEqual(len(parts), 79)
        self.assertCountEqual((o["id"] for o in parts), meshes.keys())
        self.assertEqual(sum(o["parent"] is not None for o in parts), 68)
        self.assertEqual(len(materials), 19)
        self.assertEqual(len(links), 239)
        for obj in parts:
            name, parent = obj["id"], obj["parent"]
            with self.subTest(mesh=name):
                record = facts["objects"][name]
                self.assertEqual(record["sourceId"], models[name])
                self.assertIn((models[name], models[parent] if parent else 0), links)
                self.assertIn((meshes[name], models[name]), links)
                material = obj["color"][1:]
                self.assertEqual(record["material"], material)
                self.assertIn((materials[material], models[name]), links)
                offset = data.index(b"\x08GeometryL" + pack("<q", meshes[name]))
                block = data[offset : unpack_from("<I", data, offset - 12)[0]]
                self.assertIn(b"AllSame", block)
                self.assertEqual(array(block, b"\x09Materialsi"), (0,))
                self.assertEqual(record["slot"], 0)
                indices = array(block, b"\x12PolygonVertexIndexi")
                polygons = sum(i < 0 for i in indices)
                self.assertEqual(record["polygons"], polygons)
                faces = obj["faces"]
                self.assertEqual(len(faces), len(indices) - 2 * polygons)
                world, local = record["world"], record["local"]
                if parent:
                    matrix = facts["objects"][parent]["world"]
                    composed = [
                        [
                            sum(x * y for x, y in zip(row, col, strict=True))
                            for col in zip(*local, strict=True)
                        ]
                        for row in matrix
                    ]
                    self.assertEqual(composed, world)
                else:
                    self.assertEqual(local, world)
                # Blender multiplies these imported coordinates in single precision.
                coords = iter(array(block, b"\x08Verticesd"))
                vertices = [
                    [
                        f32(
                            sum(
                                f32(f32(x) * m)
                                for x, m in zip((*xyz, 1), row, strict=True)
                            )
                        )
                        for row in world[:3]
                    ]
                    for xyz in zip(coords, coords, coords, strict=True)
                ]
                self.assertEqual(vertices, obj["vertices"])
                expected = dict(
                    id=name,
                    sourceId=models[name],
                    parent=parent,
                    local=local,
                    world=world,
                    vertices=len(vertices),
                    polygons=polygons,
                    faces=len(faces),
                    bounds={
                        fn.__name__: list(map(fn, zip(*vertices))) for fn in (min, max)
                    },
                    material=dict(
                        name=material, slot=0, firstTriangle=0, count=len(faces)
                    ),
                    topology=sha(encode(faces)),
                    signature=sha(
                        encode(
                            {k: obj[k] for k in ("id", "parent", "vertices", "faces")}
                        )
                    ),
                    unavailable=dict(ifc="FBX model without an IFC GlobalId"),
                )
                self.assertEqual(encode(manifest["objects"][name]), encode(expected))

    def test_captures(self):
        """GEO-QA-008/011 subsets. Rebuild inputs and test failed dimensions."""
        for prefix in ("", "detail-"):
            report = self.read(prefix + "report.json")
            job, lineage = report["job"], report["lineage"]
            self.assertEqual(lineage["baseline"], sha(encode(self.base)))
            for key in ("manifest", "facts", "audit", "source"):
                self.assertEqual(lineage[key], self.base[key])
            self.assertEqual(lineage["view"]["camera"], self.scene["cameras"][0])
            active = deepcopy(self.scene)
            operation = lineage["operation"]
            self.assertEqual(operation["target"], "Accent")
            (target,) = (o for o in active["objects"] if o["id"] == "Accent")
            target["color"] = operation["color"]
            self.assertEqual(sha(encode(active)), lineage["scene"])
            self.assertEqual(
                verify_result(self.scene, active, self.base["manifest"], operation),
                dict.fromkeys(AXES, True),
            )
            raw = (self.folder / (prefix + "capture.json")).read_bytes()
            self.assertEqual(sha(raw), report["capture"])
            png = (self.folder / (prefix + "still.png")).read_bytes()
            self.assertEqual(sha(png), report["png"])
            self.challenge(active, raw, png, job)

    def challenge(self, active, raw, png, job):
        token = sha(encode([job["id"], job["attempt"]]))
        for case, failed in (
            ("control", ()),
            ("vertex", ("geometry",)),
            ("winding", ("geometry",)),
            ("parent", ("geometry",)),
            ("projection", ("camera",)),
            ("pose", ("camera",)),
            ("clip", ("camera",)),
            ("material", ("appearance",)),
            ("roughness", ("appearance",)),
            ("combined", AXES),
        ):
            with self.subTest(profile=job["profile"], case=case):
                capture = json.loads(raw)
                part, view = capture["objects"][0], capture["cameras"][0]
                if case in ("vertex", "combined"):
                    part["vertices"][0][0] += 0.001
                if case == "winding":
                    part["faces"][0].reverse()
                if case == "parent":
                    part["parent"] = "Floor"
                if case == "projection":
                    view["projection"] = "ORTHO"
                if case == "pose":
                    view["matrix"][2][3] += 0.01
                if case in ("clip", "combined"):
                    view["near"] += 0.01
                if case == "material":
                    part["material"] = "Floor"
                if case in ("roughness", "combined"):
                    part["roughness"] = 0.25
                result = check(encode(active), capture, png, job["profile"], token)
                self.assertEqual(
                    result, dict(png=sha(png), **{k: k not in failed for k in AXES})
                )
                if failed:
                    with self.assertRaises(jobs.VerificationDenied) as exc:
                        jobs.validate_checks(png, result, job["profile"])
                    diagnostics = exc.exception.diagnostics
                else:
                    diagnostics = jobs.validate_checks(png, result, job["profile"])
                for key in AXES:
                    self.assertEqual(
                        diagnostics[key], "FAIL" if key in failed else "PASS"
                    )
                self.assertEqual(diagnostics["image"]["status"], "PASS")
        incomplete = json.loads(raw)
        del incomplete["objects"][0]["faces"]
        with self.assertRaises(ValueError):
            check(encode(active), incomplete, png, job["profile"], token)


if __name__ == "__main__":
    Geometry.folder = Path(sys.argv.pop(1))
    unittest.main(verbosity=2)
