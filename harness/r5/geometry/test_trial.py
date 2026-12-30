import json
import math
import unittest
from copy import deepcopy
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from harness.r5.geometry import trial as t


class Calibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = t.design(t.DESIGNS[0])
        cls.key, cls.context, cls.packet = t.issue(cls.source, "multiply")

    def test_frozen(self):
        actual = t.run()
        self.assertEqual(
            t.encode(actual),
            t.encode(json.loads((t.HERE / "evidence.json").read_text())),
        )
        self.assertEqual(
            actual["scores"],
            dict(
                geometry=dict(TP=18, TN=45, withheld=9),
                camera=dict(TP=27, TN=36, withheld=9),
            ),
        )
        self.assertEqual(actual["raw_R4"], dict(geometry="CHANGED", camera="BLOCKED"))
        self.assertEqual(actual["delivery"], "BLOCKED")

    def test_stale(self):
        key, ctx, packet = t.issue(self.source, "multiply")
        self.assertNotEqual(ctx["attempt"], self.context["attempt"])
        self.assertEqual(t.authenticate(key, ctx, self.source, packet), packet["model"])
        for other_key, other_ctx, source in [
            (key, self.context, self.source),
            (self.key, ctx, self.source),
            (self.key, self.context, t.design(t.DESIGNS[1])),
            (None, self.context, self.source),
            (self.key, dict(self.context, method="divide"), self.source),
        ]:
            shadow = t.authenticate(other_key, other_ctx, source, self.packet)
            self.assertEqual(t.diagnose(shadow, self.packet["model"]), t.BLOCKED)

    def test_tamper(self):
        for packet in (
            None,
            {},
            dict(self.packet, signature="aa"),
            dict(self.packet, model={}),
            dict(self.packet, receipt=dict(self.packet["receipt"], attempt="next")),
        ):
            self.assertIsNone(
                t.authenticate(self.key, self.context, self.source, packet)
            )

    def test_signed_incorrect_arithmetic(self):
        key = Ed25519PrivateKey.generate()
        # Truthfully signed wrong arithmetic. Only the independent recomputation rejects it.
        model = t.expected(self.source, "divide")
        self.assertNotEqual(t.digest(model), self.packet["receipt"]["converted"])
        receipt = dict(self.packet["receipt"], converted=t.digest(model))
        signature = key.sign(t.encode(receipt))
        packet = dict(model=model, receipt=receipt, signature=signature.hex())
        self.assertIsNone(
            t.authenticate(key.public_key(), self.context, self.source, packet)
        )

    def test_unusable(self):
        model = self.packet["model"]
        for index in (True, 3.5, -1, 999):
            altered = deepcopy(model)
            altered["geometry"][0]["faces"][0][0] = index
            altered["camera"]["views"]["Primary"]["clip"][0] = math.nan
            self.assertEqual(t.diagnose(model, altered), t.BLOCKED)
        altered = deepcopy(model)
        altered["geometry"][1]["name"] = "Deck"
        altered["camera"]["views"]["Primary"]["id"] = "R4-FX02-Alternate"
        self.assertEqual(t.diagnose(model, altered), t.BLOCKED)
        self.assertEqual(t.diagnose(model, dict(model, extra=1)), t.BLOCKED)

    def test_ambiguous_value(self):
        divided = t.oracle(43, "divide")
        multiplied = t.oracle(43, "multiply")
        self.assertEqual(math.nextafter(divided, math.inf), multiplied)
        with self.assertRaises(ValueError):
            t.oracle(2**53, "divide")
