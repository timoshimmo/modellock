"""Run directly under lab06/worker.py with the pinned IfcOpenShell environment."""

import unittest

from convert import build, observe


def box(name, offset):
    corners = [(0, 0), (1, 0), (1, 1), (0, 1)]
    vertices = [[x + offset, y, z] for z in range(2) for x, y in corners]
    faces = [[0, 2, 1], [2, 0, 3], [4, 5, 6], [4, 6, 7]]
    for a in range(4):
        b = (a + 1) % 4
        faces.extend([[a, b, b + 4], [a, b + 4, a + 4]])
    return dict(name=name, vertices=vertices, faces=faces, material=name)


class Controls(unittest.TestCase):
    def setUp(self):
        self.source = [box("A", 0), box("B", 3)]
        self.model = build(self.source)
        self.first, self.second = self.model.by_type("IfcElement")

    def test_repeat(self):
        self.assertEqual(len(observe(self.model, self.source)), 2)
        self.assertEqual(self.model.to_string(), build(self.source).to_string())

    def test_swapped_ids(self):
        self.first.GlobalId, self.second.GlobalId = (
            self.second.GlobalId,
            self.first.GlobalId,
        )
        with self.assertRaisesRegex(ValueError, "proxy mapping"):
            observe(self.model, self.source)

    def test_unit(self):
        self.model.by_type("IfcSIUnit")[0].Prefix = "MILLI"
        with self.assertRaisesRegex(ValueError, "units/schema"):
            observe(self.model, self.source)

    def test_placement(self):
        self.first.ObjectPlacement.RelativePlacement = (
            self.model.createIfcAxis2Placement3D(
                self.model.createIfcCartesianPoint((0.0, 0.0, 0.25))
            )
        )
        with self.assertRaisesRegex(ValueError, "world mesh"):
            observe(self.model, self.source)

    def test_winding(self):
        mesh = self.model.by_type("IfcTriangulatedFaceSet")[0]
        mesh.CoordIndex = [f[::-1] for f in mesh.CoordIndex]
        with self.assertRaisesRegex(ValueError, "encoded mesh"):
            observe(self.model, self.source)

    def test_material(self):
        self.model.by_type("IfcMaterial")[0].Name = "Changed"
        with self.assertRaisesRegex(ValueError, "material"):
            observe(self.model, self.source)


if __name__ == "__main__":
    unittest.main()
