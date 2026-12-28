import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from jsonschema import Draft202012Validator
from lifecycle import archive, correspondence, migrate_legacy, sidecar
from model import Snapshot, Override, derive, digest, seal, encode

ROOT = Path(__file__).parent
FBX = (ROOT / "scene.json").read_bytes().strip()
IFC = (ROOT / "ifc.json").read_bytes().strip()


class SceneTest(unittest.TestCase):
    def test_unsupported_adapter(self):
        from adapters import build, IDENTITY

        raw = dict(inputs={"model.fbx": {"sha256": "a" * 64}}, source={"settings": {}})
        raw["import"] = dict(
            metadata=dict(sha256="a" * 64, binary_version=7400),
            fixture="FX05",
            settings={},
            losses=[],
            inventory=dict(
                objects={
                    "custom": dict(
                        lab_id="x1",
                        parent=None,
                        world_matrix=IDENTITY,
                        visible=None,
                        **{"class": "VOLUME"},
                    )
                },
                mesh_users=[],
                materials={},
                view_layers=[],
                world_rgb=None,
                active_camera=None,
            ),
        )
        candidate = Snapshot.model_validate_json(build(raw, "fbx"))
        self.assertEqual(candidate.scene.objects[0].kind, "OPAQUE")
        self.assertIn("VOLUME", candidate.scene.warnings[0].message)
        self.assertEqual(candidate.run.eligibility, "BLOCKED")
        raw["import"]["metadata"]["binary_version"] = 7500
        with self.assertRaises(ValueError):
            build(raw, "fbx")

    def test_wire(self):
        schema = json.loads((ROOT / "schema.json").read_bytes())
        Draft202012Validator.check_schema(schema)
        for blob in [FBX, IFC]:
            Draft202012Validator(schema).validate(json.loads(blob))
            snap = Snapshot.model_validate_json(blob)
            self.assertEqual(encode(snap.model_dump(mode="json")), blob)
            self.assertEqual(seal(json.loads(blob)), blob)
            self.assertEqual(len(sidecar(blob)), len(snap.scene.objects))

    def test_mesh_and_camera(self):
        for blob, count in [(FBX, 1), (IFC, 0)]:
            s = Snapshot.model_validate_json(blob).scene
            self.assertEqual(len(s.cameras), count)
            self.assertIsNone(s.activeCamera)
            self.assertEqual(len(s.meshes), 1 if count else 2)
            self.assertEqual(sum(bool(o.mesh) for o in s.objects), 6 if count else 3)
        x = json.loads(FBX)
        cam = x["scene"]["cameras"][0]
        obj = next(o for o in x["scene"]["objects"] if o["id"] == cam["objectId"])
        x["scene"]["objects"].append(dict(obj, id="other", sourceId="second"))
        x["scene"]["cameras"].append(dict(cam, objectId="other"))
        self.assertEqual(len(Snapshot.model_validate_json(seal(x)).scene.cameras), 2)

    def test_reject(self):
        for case in (
            "duplicate",
            "cycle",
            "index",
            "missing",
            "world",
            "infinite",
            "unknown",
            "future",
            "asset",
            "slot",
        ):
            with self.subTest(case=case), self.assertRaises(ValueError):
                x = json.loads(FBX)
                s = x["scene"]
                a, b = s["objects"][:2]
                if case == "duplicate":
                    a["sourceId"] = b["sourceId"]
                if case == "cycle":
                    a["parent"] = a["id"]
                if case == "index":
                    s["meshes"][0]["faces"][0][0] = 500
                if case == "missing":
                    a["parent"] = "missing"
                if case == "world":
                    a["world"][3] += 1
                if case == "infinite":
                    a["local"][0] = float("nan")
                if case == "unknown":
                    s["newKey"] = True
                if case == "future":
                    x["schemaVersion"] = "0.8.0"
                if case == "asset":
                    s["assets"] = []
                if case == "slot":
                    next(o for o in s["objects"] if o["faceSlots"])["faceSlots"][0] = (
                        400
                    )
                seal(x)

    def test_opaque(self):
        x = json.loads(IFC)
        first = x["scene"]["objects"][0]
        first.update(
            kind="OPAQUE", metadata={"originalType": "Example", "ref": "opaque-1"}
        )
        with self.assertRaises(ValueError):
            seal(x)
        x["scene"]["warnings"].append(
            dict(code="UNSUPPORTED", message="1 Example, unknown impact")
        )
        self.assertEqual(
            Snapshot.model_validate_json(seal(x)).run.eligibility, "BLOCKED"
        )

    def test_lifecycle(self):
        a, b, c, *_ = list(sidecar(IFC))
        self.assertEqual(
            {r[2] for r in correspondence(IFC, IFC, [(a, a), (a, b), (b, b)])},
            {"AMBIGUOUS", "MERGE_CANDIDATE", "MISSING", "ADDED"},
        )
        self.assertIn(
            (a, sorted([b, c]), "SPLIT_CANDIDATE"),
            correspondence(IFC, IFC, [(a, b), (a, c)]),
        )
        with self.assertRaises(ValueError):
            correspondence(IFC, FBX, [(a, b)])

    def test_legacy(self):
        x = json.loads(IFC)
        del x["baseline"]
        x["schemaVersion"] = "0.6.0"
        x["scene"]["nodes"] = x["scene"].pop("objects")
        x["baseline"] = dict(id=digest([x, None]), previous=None)
        old = encode(x)
        new = Snapshot.model_validate_json(migrate_legacy(old))
        self.assertEqual(new.baseline.previous, x["baseline"]["id"])
        self.assertEqual(new.scene, Snapshot.model_validate_json(IFC).scene)
        self.assertEqual(old, encode(x))
        with self.assertRaises(ValueError):
            migrate_legacy(IFC)

    def test_archive_override(self):
        s = Snapshot.model_validate_json(FBX)
        change = Override(
            baseline=s.baseline.id,
            parent=s.baseline.id,
            target=next(o.id for o in s.scene.objects if o.mesh),
            tint=(1, 0.5, 0.5),
            approvalRef="mock",
        )
        with TemporaryDirectory() as d:
            key = archive(FBX, Path(d))
            with self.assertRaises(FileExistsError):
                archive(FBX, Path(d))
            self.assertEqual(json.loads(derive(FBX, change))["parent"], key)
            with self.assertRaises(ValueError):
                derive(IFC, change)
            self.assertEqual((Path(d) / key).read_bytes(), FBX)
        with self.assertRaises(ValueError):
            Snapshot.model_validate_json(FBX.replace(b"UnitA", b"UnitZ"))
