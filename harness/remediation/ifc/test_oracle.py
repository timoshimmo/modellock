import json
from pathlib import Path
import unittest

if __package__:
    from .oracle import MANIFEST, challenge, compare, oracle
else:
    from oracle import MANIFEST, challenge, compare, oracle


class IFCInventory(unittest.TestCase):
    def setUp(self):
        self.original = json.loads(MANIFEST.read_bytes())

    def test_archived_challenges(self):
        evidence = json.loads(Path(__file__).with_name("evidence.json").read_text())
        self.assertEqual(challenge(self.original), evidence["challenges"])
        self.assertEqual(len(oracle()), 6)
        self.assertEqual(compare(self.original), [])

    def test_every_missing_record(self):
        for index in range(6):
            with self.subTest(index=index):
                trial = self.original["objects"].copy()
                trial.pop(index)
                self.assertTrue(compare(dict(self.original, objects=trial)))

    def test_duplicate_and_wrong_source(self):
        self.assertTrue(compare(dict(self.original, source="a" * 64)))
        self.original["objects"].append(self.original["objects"][0])
        self.assertIn("duplicate ID", compare(self.original))

    def test_unordered_input(self):
        self.original["objects"].reverse()
        self.assertEqual(compare(self.original), [])
