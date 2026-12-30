from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from blind import FIELDS, prepare, compare


class Rubric(TestCase):
    def test_blind(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "trial"
            key = prepare(p)
            for slot in ("reviewer1", "reviewer2"):
                form = (p / (slot + ".csv")).read_text()
                for token, meta in key.items():
                    self.assertEqual(token in form, meta["reviewer"] == slot)
                    self.assertNotIn(meta["engine"], form)
                    self.assertNotIn(meta["rgb16"], form)
            samples = {k: dict.fromkeys(FIELDS, 2) for k in key}
            token = next(iter(key))
            samples[token]["colour"] = 0
            self.assertEqual(compare(key, samples)[key[token]["rgb16"]], ["colour"])
            for n in [True, None, -1, 4]:
                samples[token]["colour"] = n
                with self.assertRaises(ValueError):
                    compare(key, samples)
            del samples[token]
            with self.assertRaises(ValueError):
                compare(key, samples)
