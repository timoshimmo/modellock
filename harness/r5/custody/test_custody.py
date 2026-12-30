from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import unittest
from cryptography.exceptions import InvalidSignature
from seal import capture, seal, verify, encode


class Custody(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = capture()

    def setUp(self):
        self.bundle, self.pins, self.anchor = seal(deepcopy(self.original))
        self.now = datetime.fromisoformat(self.anchor["issued"])

    def evaluate(self):
        return verify(self.bundle, self.pins, self.anchor, self.now, True)

    def test_positive_pair(self):
        self.assertEqual(
            self.evaluate(),
            json.loads(Path(__file__).with_name("evidence.json").read_text()),
        )

    def test_expiry_and_permission(self):
        with self.assertRaises(ValueError):
            verify(self.bundle, self.pins, self.anchor, self.now, False)
        for delta in (-1, 3600, 7200):
            with self.assertRaises(ValueError):
                verify(
                    self.bundle,
                    self.pins,
                    self.anchor,
                    self.now + timedelta(seconds=delta),
                    True,
                )

    def test_pins(self):
        _, other, _ = seal(self.original)
        with self.assertRaises(InvalidSignature):
            verify(self.bundle, other, self.anchor, self.now, True)
        with self.assertRaises(ValueError):
            verify(
                self.bundle,
                dict(self.pins, index=self.pins["review"]),
                self.anchor,
                self.now,
                True,
            )
        self.bundle["signatures"].pop("review")
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_stale_generation(self):
        self.anchor["generation"] = "other"
        with self.assertRaises(ValueError):
            self.evaluate()
        self.bundle["index"]["generation"] = "other"
        with self.assertRaises(InvalidSignature):
            self.evaluate()

    def test_inventory(self):
        for name in self.original:
            for replacement in (None, b"changed"):
                payload = dict(self.original)
                if replacement is None:
                    del payload[name]
                else:
                    payload[name] = replacement
                self.bundle["payload"] = payload
                with self.assertRaises(ValueError):
                    self.evaluate()
        self.bundle["payload"] = dict(self.original, extra=b"x")
        with self.assertRaises(ValueError):
            self.evaluate()
        self.bundle["payload"] = self.original
        entries = json.loads(self.bundle["manifest"])
        self.bundle["manifest"] = encode(entries + [entries[0]])
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_resealed_wrong_case(self):
        for name in (
            "native.json",
            "source.json",
            "publication.json",
            "run.json",
            "runs.json",
        ):
            payload = dict(self.original)
            if name == "run.json":
                payload[name] = encode(dict(json.loads(payload[name]), status="PASS"))
            else:
                payload[name] += b" "
            self.bundle, self.pins, self.anchor = seal(payload)
            with self.assertRaises(ValueError):
                self.evaluate()
