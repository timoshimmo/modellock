"""Local controls for GEO-QA-002, ING-QA-006 and MAT-QA-001/002."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from prototype import inventory, jobs


class Evidence(unittest.TestCase):
    def setUp(self):
        self.expected = jobs.IMPORT.with_name("expected.json").read_bytes()
        self.scene = json.loads(self.expected)

    def test_worker_matches_pinned_facts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "source.fbx").write_bytes(jobs.SAMPLE.read_bytes())
            jobs.execute(jobs.IMPORT, folder)
            self.assertEqual(
                (folder / "facts.json").read_bytes(), inventory.fact_bytes()
            )
            self.assertEqual((folder / "scene.json").read_bytes(), self.expected)

    def test_worker_missing_or_altered_evidence(self):
        def fake(script, folder):
            (folder / "scene.json").write_bytes(self.expected)
            if forged:
                (folder / "facts.json").write_bytes(forged)

        for forged in (None, inventory.fact_bytes() + b" "):
            with (
                patch.object(jobs, "execute", fake),
                self.assertRaisesRegex(jobs.Denied, "IMPORT_FACTS_INVALID"),
            ):
                jobs.import_room(jobs.SAMPLE.read_bytes())

    def test_replay_requires_original_facts(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(inventory, "FACTS", Path(tmp) / "facts.json"),
        ):
            for data in (None, b"{}"):
                if data:
                    inventory.FACTS.write_bytes(data)
                for read in (inventory.audit, inventory.protected):
                    with self.assertRaisesRegex(jobs.Denied, "IMPORT_FACTS_INVALID"):
                        read(self.scene)

    def test_manifest(self):
        result = inventory.protected(self.scene)
        self.assertEqual(result["schema"], "protected/2")
        entries = result["objects"]
        self.assertEqual(len({obj["sourceId"] for obj in entries.values()}), 79)
        self.assertEqual(entries["Accent"]["sourceId"], 852919198)
        for obj in self.scene["objects"]:
            item = entries[obj["id"]]
            self.assertEqual((item["id"], item["parent"]), (obj["id"], obj["parent"]))
            self.assertEqual(item["vertices"], len(obj["vertices"]))
            self.assertEqual(item["faces"], len(obj["faces"]))
            self.assertEqual(
                item["material"],
                dict(
                    name=obj["color"][1:],
                    slot=0,
                    firstTriangle=0,
                    count=len(obj["faces"]),
                ),
            )
            self.assertEqual(item["topology"], jobs.digest(obj["faces"]))
            self.assertEqual(
                item["signature"],
                jobs.digest({k: obj[k] for k in ("id", "parent", "vertices", "faces")}),
            )
            for axis in range(3):
                values = [v[axis] for v in obj["vertices"]]
                self.assertEqual(item["bounds"]["min"][axis], min(values))
                self.assertEqual(item["bounds"]["max"][axis], max(values))
            for field in ("local", "world"):
                self.assertEqual([len(row) for row in item[field]], [4] * 4)
            self.assertTrue(item["unavailable"]["ifc"])
        obj = self.scene["objects"][0]
        obj["color"] = "#123456"
        self.assertEqual(inventory.protected(self.scene), result)
        with self.assertRaisesRegex(jobs.Denied, "SCENE_DRIFT"):
            inventory.audit(self.scene)
        obj["faces"][0].reverse()
        self.assertNotEqual(inventory.protected(self.scene), result)
        self.scene["objects"].append(obj)
        with self.assertRaisesRegex(jobs.Denied, "VERIFICATION_BLOCKED"):
            inventory.protected(self.scene)

    def test_audit(self):
        report = inventory.audit(self.scene)
        self.assertEqual(report["schema"], "import-audit/2")
        self.assertEqual(report["factsSchema"], "fbx-facts/2")
        entries = [*report["objects"].values(), report["camera"]]
        self.assertEqual({e["mapping"] for e in entries}, {"unique"})
        self.assertEqual(len({e["sourceId"] for e in entries}), 80)
        self.assertEqual(report["baseline"], jobs.sha(self.expected))
        self.assertEqual(report["facts"], jobs.sha(inventory.fact_bytes()))
        self.assertEqual(report["classification"], "flat colours")
        self.assertEqual(report["incomplete"], [])
        self.assertEqual(report["status"], "partial")
        self.assertFalse(report["eligibility"]["verified"])
        self.assertTrue(report["eligibility"]["preview"])
        self.assertFalse(report["camera"]["active"])
        self.assertEqual(len(report["materials"]), 19)
        for obj in report["objects"].values():
            self.assertEqual(obj["uv"], [])
            channels = report["materials"][obj["material"]]["channels"]
            self.assertTrue(
                {"Base Color", "Metallic", "Roughness", "Alpha"} <= channels.keys()
            )
        self.assertEqual(report["lights"], [])
        self.assertEqual(report["textures"], dict(embedded=[], external=[], missing=[]))
        for key in ("settings", "environment", "metadata", "scenes", "channels"):
            self.assertTrue(report["unavailable"][key])

    def test_declared_assets(self):
        objects = {k: dict(material=k, uv=["UV"]) for k in ("oak", "slate")}
        materials = {k: dict(textures=[k], channels={}) for k in objects}
        assets = dict(embedded=["oak"], external=["slate"], missing=[])

        def check(state, incomplete):
            report = inventory.classify(objects, materials, assets)
            self.assertEqual(report["classification"], state)
            self.assertEqual(report["incomplete"], incomplete)

        check("complete", [])
        objects["oak"]["uv"] = []
        check("partial", ["oak"])
        assets["missing"] = ["oak"]
        check("partial", ["oak"])
        assets["missing"].append("slate")
        check("missing assets", ["oak", "slate"])
        objects["oak"]["material"] = None
        objects["slate"]["material"] = None
        check("geometry only", ["oak", "slate"])
        objects["slate"]["material"] = "slate"
        materials["slate"]["textures"] = []
        check("mixed", ["oak", "slate"])
