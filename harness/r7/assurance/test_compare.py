from itertools import product
import math
from unittest import TestCase
from compare import DESIGNS, compare, bounds


def cube(target):
    vertices = [
        [target[t][k] for k, t in enumerate(code)] for code in product((0, 1), repeat=3)
    ]
    faces = []
    for quad in (
        (0, 1, 3, 2),
        (4, 6, 7, 5),
        (0, 4, 5, 1),
        (2, 3, 7, 6),
        (0, 2, 6, 4),
        (1, 5, 7, 3),
    ):
        a, b, c, d = quad
        faces.extend([[a, b, c], [a, c, d]])
    return dict(vertices=vertices, faces=faces)


class TestComparison(TestCase):
    def setUp(self):
        self.design = DESIGNS["FX02"]
        self.scene = {n: cube(t) for n, t in bounds(self.design).items()}
        self.deck = self.scene["deck"]

    def check(self, status):
        self.assertEqual(compare(self.scene, self.design)["result"], status)

    def test_flip_diagonal(self):
        self.check("EXACT_SUBSET")
        self.deck["faces"][:2] = [[1, 3, 2], [1, 2, 0]]
        self.check("EXACT_SUBSET")

    def test_overlap(self):
        self.deck["faces"][1] = [0, 1, 2]
        self.check("BLOCKED")

    def test_one_step(self):
        p = self.deck["vertices"][0]
        p[0] = math.nextafter(p[0], 1)
        self.check("CHANGED")

    def test_missing_mirror(self):
        del self.scene["unit1.arm"]
        self.check("BLOCKED")

    def test_reverse(self):
        self.scene["unit1.seat"]["faces"][3].reverse()
        self.check("CHANGED")

    def test_invalid(self):
        for v in (None, True, float("nan"), float("inf"), 10**400):
            self.deck["vertices"][0][0] = v
            self.check("BLOCKED")

    def test_unreferenced(self):
        self.deck["vertices"].append(self.deck["vertices"][0])
        self.check("BLOCKED")
