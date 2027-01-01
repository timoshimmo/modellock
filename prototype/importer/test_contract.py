"""Pinned SCN-QA-001/002/005/009. No in-place migration of older evidence."""

import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from prototype import inventory, jobs
from prototype.importer import worker


class Contract(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads(jobs.IMPORT.with_name("expected.json").read_bytes())

    def test_replay_refuses_missing_legacy_and_future_schema(self):
        # Exercise the schema boundary separately from the byte pin, even if a
        # maintainer were to update the digest without upgrading the reader.
        facts = json.loads(inventory.fact_bytes())
        for version in (None, "fbx-facts/1", "fbx-facts/3"):
            if version is None:
                del facts["schema"]
            else:
                facts["schema"] = version
            with (
                self.subTest(version=version),
                patch.object(inventory, "fact_bytes", return_value=jobs.encode(facts)),
            ):
                for read in (inventory.audit, inventory.protected):
                    with self.assertRaisesRegex(jobs.Denied, "IMPORT_FACTS_INVALID"):
                        read(self.scene)

    def test_source_mapping_is_one_to_one(self):
        mesh = SimpleNamespace(name="Wall", type="MESH")
        camera = SimpleNamespace(name="Interior", type="CAMERA")
        wall = (1, b"Wall\x00\x01Model", b"Mesh")
        interior = (2, b"Interior\x00\x01Model", b"Camera")
        self.assertEqual(
            worker.model_ids([wall, interior], [camera, mesh]),
            {"Wall": 1, "Interior": 2},
        )
        for other in (
            (1, b"Interior", b"Camera"),
            (2, b"Wall", b"Camera"),
            (2, b"Interior", b"Mesh"),
            (2, b"Renamed", b"Camera"),
            (0, b"Interior", b"Camera"),
        ):
            with (
                self.subTest(other=other),
                self.assertRaisesRegex(ValueError, "FBX_ROOM_UNSUPPORTED"),
            ):
                worker.model_ids([wall, other], [mesh, camera])

    def test_missing_or_multiple_cameras_never_default_to_first(self):
        (view,) = self.scene["cameras"]
        other = dict(view, id="Second")
        for cameras in ([], [other], [view, view], [view, other], [other, view]):
            with self.assertRaisesRegex(jobs.Denied, "VERIFICATION_BLOCKED"):
                inventory.protected(dict(self.scene, cameras=cameras))
        attribute = SimpleNamespace(
            id=b"NodeAttribute", props=[1, b"Interior", b"Camera"]
        )
        camera = SimpleNamespace(name="Interior")
        for records in ([], [attribute, attribute]):
            with self.assertRaisesRegex(ValueError, "FBX_ROOM_UNSUPPORTED"):
                worker.camera_facts(records, camera, 2)

    def test_conversion_and_camera(self):
        audit = inventory.audit(self.scene)
        space = audit["coordinates"]
        self.assertEqual(audit["exchange"]["UnitScaleFactor"], 100)
        self.assertEqual(space["lengthUnit"], "m")
        self.assertEqual(space["up"], "+Z")
        self.assertEqual(space["handedness"], "right")
        self.assertEqual(space["origin"], [0, 0, 0])
        self.assertEqual(
            space["exchangeToWorld"],
            [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]],
        )
        self.assertTrue(audit["unavailable"]["georeferencing"])
        (view,) = self.scene["cameras"]
        camera = audit["camera"]
        self.assertEqual(camera["world"], view["matrix"])
        self.assertEqual(camera["horizontalFovDeg"], view["fov"])
        self.assertEqual(camera["nearM"], view["near"])
        self.assertEqual(camera["farM"], view["far"])
        self.assertEqual(camera["projection"], "perspective")
        self.assertEqual(camera["lensMm"], 38)
        source = camera["exchange"]
        self.assertEqual(source["FocalLength"], camera["lensMm"])
        self.assertEqual(camera["exchangeUnits"]["film"], "in")
        self.assertAlmostEqual(source["FilmWidth"] * 25.4, camera["sensorWidthMm"])
        self.assertAlmostEqual(source["FilmHeight"] * 25.4, camera["sensorHeightMm"])
        self.assertEqual(camera["filmAspect"], 3 / 2)
        self.assertEqual(camera["frameAspect"], 16 / 9)
