"""Proposed profile regression on checked-in lab07 snapshots."""

import json
import unittest
from copy import deepcopy

if __package__:
    from . import replay as trial
else:
    import replay as trial


class PrecisionTests(unittest.TestCase):
    def setUp(self):
        self.inputs = {}
        for tool, name in (("fbx", "scene"), ("ifc", "ifc")):
            base = json.loads(
                (trial.LAB.parent / "lab07" / (name + ".json")).read_bytes()
            )
            self.inputs[tool] = base, trial.lab.digest(trial.lab.manifest(base))

    def test_boundary_controls(self):
        for tool, (base, pin) in self.inputs.items():
            for name, child, dim, label, prior in trial.challenges(base, tool):
                with self.subTest(tool=tool, name=name):
                    before = deepcopy((base, child))
                    r = trial.compare(base, child, pinned=pin)
                    self.assertEqual((base, child), before)
                    self.assertEqual(r["comparison"][dim], label)
                    self.assertEqual(r["delivery"], "BLOCKED")
                    if prior is not None:
                        self.assertEqual(r["old"][dim], prior)

    def test_equivalences(self):
        base, pin = self.inputs["fbx"]
        for key, _, child, labels in trial.cases(base):
            if key in ("M01", "M03", "M04", "M05"):
                self.assertEqual(
                    trial.compare(base, child, pinned=pin)["comparison"], labels
                )

    def test_bad_pin(self):
        base, _ = self.inputs["fbx"]
        with self.assertRaises(ValueError):
            trial.compare(base, base, pinned=None)
        self.assertEqual(
            set(trial.compare(base, base, pinned="0" * 64)["comparison"].values()),
            {"BLOCKED"},
        )

    def test_persisted_labels(self):
        evidence = json.loads((trial.HERE / "evidence.json").read_bytes())
        self.assertEqual(evidence["policy"], trial.POLICY)
        for name, value in evidence["scripts"].items():
            self.assertEqual(
                trial.lab.signature(
                    (trial.HERE if name == "replay.py" else trial.LAB) / name
                ),
                value,
            )
        for tool, route in evidence["routes"].items():
            self.assertEqual(len(route["rows"]), 33 if tool == "fbx" else 5)
            self.assertEqual(len(route["probes"]), 26 if tool == "fbx" else 15)
            for row in route["rows"]:
                self.assertEqual(row["report"]["comparison"], row["expected"])
                self.assertEqual(row["report"]["delivery"], "BLOCKED")
            for p in route["probes"]:
                self.assertEqual(p["actual"], p["expected"])
