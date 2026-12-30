from copy import deepcopy
from unittest import TestCase
from harness.r7.assurance.bind import inputs, bind


class Binding(TestCase):
    def test_exact(self):
        source, target = inputs()
        before = deepcopy(source)
        self.assertEqual(bind(source, target), target)
        self.assertEqual(source, before)

    def test_denials(self):
        for mutation in (
            "duplicate",
            "reversed",
            "renamed",
            "moved",
            "omitted",
            "orphan",
        ):
            source, target = inputs()
            deck = source["deck"]
            if mutation == "duplicate":
                deck["faces"][0] = deck["faces"][1]
            elif mutation == "reversed":
                deck["faces"][1].reverse()
            elif mutation == "renamed":
                source["other"] = source.pop("deck")
            elif mutation == "moved":
                deck["vertices"][1][0] += 1e-12
            elif mutation == "omitted":
                del target["objects"]["chart"]
            else:
                source["extra"] = deck
            with self.assertRaises(ValueError):
                bind(source, target)

    def test_boolean(self):
        source, target = inputs()
        point = next(v for v in source["deck"]["vertices"] if v[0] == 0)
        point[0] = False
        with self.assertRaises(ValueError):
            bind(source, target)
