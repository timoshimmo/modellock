"""Analytical E04 controls. Bounds below apply only to these numeric fixtures."""
import json
import math
import unittest

if __package__:
    from .coordinates import inverse, multiply, point, source_matrix, to_canonical, to_source
else:
    from coordinates import inverse, multiply, point, source_matrix, to_canonical, to_source


UNIT = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
ZERO = [0, 0, 0]
XYZ = [1, 2, 3]


def controls():
    return [
        ("millimetres", [1250, -2500, 3750], 0.001, XYZ, ZERO, [1.25, -2.5, 3.75]),
        ("y-up-cm", [125, 375, 250], 0.01, [1, -3, 2], ZERO, [1.25, -2.5, 3.75]),
        ("left-handed", [1.25, 2.5, 3.75], 1, [1, -2, 3], ZERO, [1.25, -2.5, 3.75]),
        ("site-mm", [6000000000.125, -4099999999.625, 1111.875], 0.001,
         XYZ, [6000000000, -4100000000, 1000], [0.000125, 0.000375, 0.111875]),
        ("foot", [3, 5, -7], 0.3048, XYZ, ZERO, [0.9144, 1.524, -2.1336]),
    ]


def residuals():
    observations = {}
    for name, original, scale, axes, origin, expected in controls():
        frame = (scale, axes, origin)
        canonical = to_canonical(original, *frame)
        loaded = json.loads(json.dumps(canonical, allow_nan=False))
        recovered = to_source(loaded, *frame)
        result = {"json_exact": loaded == canonical}
        for label, value, target in [
            ("canonical_m", canonical, expected),
            ("source_units", recovered, original),
            ("replay_m", to_canonical(recovered, *frame), expected),
        ]:
            error = math.dist(value, target)
            result[label] = {"absolute": error, "relative": error / math.hypot(*target)}
        observations[name] = result
    return observations


class CoordinateTests(unittest.TestCase):
    def test_landmarks(self):
        for name, source, scale, axes, origin, expected in controls():
            with self.subTest(name=name):
                p = to_canonical(source, scale, axes, origin)
                for value, target in zip(p, expected):
                    self.assertAlmostEqual(value, target, delta=2 * math.ulp(target))

    def test_round_trip(self):
        for name, row in residuals().items():
            with self.subTest(name=name):
                self.assertTrue(row["json_exact"])
                for label in ("canonical_m", "source_units", "replay_m"):
                    self.assertLessEqual(row[label]["relative"], 1e-15)

    def test_distance(self):
        frame = (0.001, [1, -3, 2], [7000, 0, -9000])
        a = point(source_matrix(*frame), frame[2])
        b = point(source_matrix(*frame), [10000, 4000, -9000])
        self.assertEqual(a, ZERO)
        self.assertEqual(b, [3, 0, 4])
        self.assertEqual(math.dist(a, b), 5)

    def test_nested_rotation_and_shared_mirror(self):
        # Parent +90 about Z then translate. Child +90 about X then translate.
        parent = [0,-1,0,10, 1,0,0,20, 0,0,1,30, 0,0,0,1]
        child = [1,0,0,2, 0,0,-1,3, 0,1,0,4, 0,0,0,1]
        mirror = [-2,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]
        world = multiply(parent, child)
        reflected = multiply(world, mirror)
        vertex = [1, 2, 3]
        self.assertEqual(point(world, vertex), [10, 23, 36])
        self.assertEqual(point(reflected, vertex), [10, 20, 36])
        self.assertEqual(point(inverse(reflected), [10, 20, 36]), vertex)
        self.assertEqual(multiply(reflected, inverse(reflected)), UNIT)
        self.assertEqual(vertex, [1, 2, 3])

    def test_nonorthogonal_inverse(self):
        shear = [1,2,0,5, 0,1,0,-1, 0,0,4,0, 0,0,0,1]
        self.assertEqual(point(inverse(shear), [14,3,12]), [1,4,3])

    def test_invalid_inputs(self):
        for m in [UNIT[:-1], UNIT[:-1] + [0], [math.inf] + UNIT[1:]]:
            with self.assertRaises(ValueError):
                inverse(m)
        with self.assertRaises(ValueError):
            inverse([0] + UNIT[1:])
        for v in [[0, 0], [0, 0, math.nan], [0, False, 0]]:
            with self.assertRaises(ValueError):
                point(UNIT, v)
        for scale, axes in [(0, XYZ), (-1, XYZ), (None, XYZ), (1, [1, -1, 3])]:
            with self.assertRaises(ValueError):
                source_matrix(scale, axes, ZERO)
