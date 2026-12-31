"""Atrium 01 authoring, ingestion and loss observations in the local lab."""

from collections import Counter
import json
import math
from pathlib import Path
import tempfile
import unittest

from prototype import jobs

HERE = Path(__file__).resolve().parent


def observations(design, scene):
    objects = {o["id"]: o for o in scene["objects"]}
    (camera,) = scene["cameras"]
    return dict(
        matrix_max_abs=max(
            abs(x - y)
            for row, ref in zip(camera["matrix"], design["matrix"], strict=True)
            for x, y in zip(row, ref, strict=True)
        ),
        camera_delta={
            field: camera[field] - design[field] for field in ("near", "far", "fov")
        },
        maximum_vertex_displacement_metres=max(
            math.dist(v, w)
            for key, ref in design["objects"].items()
            for v, w in zip(objects[key]["vertices"], ref["vertices"], strict=True)
        ),
        objects=len(objects),
        parent_links=sum(o["parent"] is not None for o in objects.values()),
        vertices=sum(len(o["vertices"]) for o in objects.values()),
        triangles=sum(len(o["faces"]) for o in objects.values()),
    )


class Atrium(unittest.TestCase):
    def test_real_import(self):
        scene = jobs.import_room(jobs.SAMPLE.read_bytes())
        self.assertEqual(jobs.encode(scene), (HERE / "expected.json").read_bytes())

    def test_worker_rejects_replaced_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "source.fbx").write_bytes(jobs.SAMPLE.read_bytes() + b"x")
            with self.assertRaises(jobs.Denied):
                jobs.execute(jobs.IMPORT, folder)
            self.assertFalse((folder / "scene.json").exists())

    def test_export_observations(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            jobs.execute(HERE / "author.py", folder)
            design = json.loads((folder / "design.json").read_bytes())
        scene = json.loads((HERE / "expected.json").read_bytes())
        self.assertCountEqual(
            design["objects"].keys(), [o["id"] for o in scene["objects"]]
        )
        for o in scene["objects"]:
            ref = design["objects"][o["id"]]
            self.assertEqual((ref["color"], ref["parent"]), (o["color"], o["parent"]))
        self.assertEqual(
            observations(design, scene),
            json.loads((HERE / "observations.json").read_bytes()),
        )

    def test_closed_outward_solids(self):
        scene = json.loads((HERE / "expected.json").read_bytes())
        for obj in scene["objects"]:
            vertices = obj["vertices"]
            edges = Counter()
            volume = 0
            for face in obj["faces"]:
                self.assertEqual(len(set(face)), 3)
                self.assertGreaterEqual(min(face), 0)
                a, b, c = [vertices[k] for k in face]
                volume += (
                    sum(
                        a[i]
                        * (
                            b[(i + 1) % 3] * c[(i + 2) % 3]
                            - b[(i + 2) % 3] * c[(i + 1) % 3]
                        )
                        for i in range(3)
                    )
                    / 6
                )
                for i in range(3):
                    edges[face[i], face[(i + 1) % 3]] += 1
            self.assertGreater(volume, 0)
            for (i, j), count in edges.items():
                self.assertEqual((count, edges[j, i]), (1, 1))
