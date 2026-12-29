"""Replay and reject incomplete precision evidence."""

import json
from pathlib import Path
import unittest

from harness.r3.geometry import trial


class TrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = trial.run()

    def test_replay(self):
        self.assertEqual(
            self.data, json.loads(Path(__file__).with_name("evidence.json").read_text())
        )
        self.assertEqual(self.data["delivery"], "BLOCKED")

    def test_full_coverage(self):
        self.assertEqual(len(self.data["runs"]), 6)
        for batch in self.data["runs"]:
            jobs = batch["jobs"]
            self.assertEqual(len({j["receipt"]["output"] for j in jobs}), 7)
            self.assertEqual(sum(len(j["scored"]) for j in jobs), 10)
            for j in jobs:
                self.assertEqual(trial.lab.digest(j["receipt"]), j["anchor"])
                for original in j["scored"]:
                    self.assertEqual(
                        j["actual"][original["dimension"]], original["expected"]
                    )
        self.assertEqual(
            self.data["scores"],
            dict(geometry=dict(TN=18, TP=12, blocked=6), camera=dict(TN=18, TP=6)),
        )

    def test_negative_controls(self):
        for batch in self.data["runs"]:
            self.assertEqual(len({c["case"] for c in batch["challenges"]}), 10)
            for case in batch["challenges"]:
                with self.subTest(case=case["case"]):
                    self.assertEqual(case["actual"]["geometry"], "BLOCKED")
                    self.assertEqual(
                        case["actual"]["camera"],
                        "CHANGED" if case["case"] == "post-edit" else "BLOCKED",
                    )

    def test_baseline_and_provenance_guards(self):
        base = trial.r2.snapshot("step", "IFC4", trial.METHODS["divide"])
        before = trial.lab.digest(base)
        child, receipt = trial.capture(base, "step", "IFC4", "multiply", "test")
        for changes in (
            dict(method="unknown"),
            dict(converted="bad"),
            dict(manifest="bad"),
            dict(generator="bad"),
        ):
            proof = dict(receipt, **changes)
            result = trial.diagnose(
                base,
                child,
                proof,
                pin=receipt["manifest"],
                anchor=trial.lab.digest(proof),
                attempt="test",
            )
            self.assertEqual(result, dict.fromkeys(trial.DIMS, "BLOCKED"))
        self.assertEqual(trial.lab.digest(base), before)
