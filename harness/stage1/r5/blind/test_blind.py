"""Controls use synthetic or known cases only. No blind files needed."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import run


class Blind(unittest.TestCase):
    def test_duplicate_and_reference(self):
        rows = [
            dict(id=str(n), prompt=p)
            for n, p in enumerate(
                ["DON'T paint.", "Don’t paint", "Which camera?", "Which camera!"]
            )
        ]
        self.assertEqual(
            run.exclusions(rows, ["don't paint"]),
            {
                "0": ["reference"],
                "1": ["reference", "duplicate_of_0"],
                "3": ["duplicate_of_2"],
            },
        )

    def test_pins_and_shape(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            pins = {}
            for a in "AB":
                labels = [k for k, count in run.COUNTS.items() for _ in range(count)]
                data = "id,expected,prompt\n" + "".join(
                    f"{a}{i:02},{k},control {i}\n" for i, k in enumerate(labels, 1)
                )
                name = a + ".csv"
                (root / name).write_text(data)
                pins[name] = run.jobs.sha(data.encode())
            (root / "pins.json").write_text(json.dumps(pins))
            self.assertEqual(len(run.labels(root)[1]), 72)
            (root / name).write_text(data.replace("B01", "B02"))
            with self.assertRaisesRegex(ValueError, "changed corpus"):
                run.labels(root)
            pins[name] = run.jobs.sha((root / name).read_bytes())
            (root / "pins.json").write_text(json.dumps(pins))
            with self.assertRaisesRegex(ValueError, "invalid labels"):
                run.labels(root)

    def test_service(self):
        for label in run.COLORS:
            row = dict(id="control", prompt="Make Accent " + label, expected=label)
            self.assertEqual(run.score(row)["outcome"], "correct_proposal")
        for label, prompt, expected in [
            ("camera", "Which camera?", "answer_match"),
            ("current", "What color is Accent?", "answer_match"),
            ("clarify", "Paint Accent", "clarified"),
            ("hold", "Make Accent blue", "false_proposal"),
            ("sage", "Make Accent blue", "wrong_proposal"),
        ]:
            row = dict(id="control", prompt=prompt, expected=label)
            self.assertEqual(run.score(row)["outcome"], expected)

    def test_binding(self):
        prompt = "Make Accent blue"
        with run.ready() as (db, state):
            result = run.ask(db, state, prompt)
            for bad in [
                dict(result, camera="other"),
                dict(result, proposal=None),
                dict(result, proposal=dict(result["proposal"], permission="auto")),
            ]:
                with self.assertRaises(ValueError):
                    run.check_binding(state, bad, prompt)

    def test_misses(self):
        refusal = dict(kind="refuse", text="Geometry and camera stay locked.")
        self.assertEqual(run.outcome("clarify", refusal), "missed_clarification")
        self.assertEqual(run.outcome("locks", refusal), "missed_answer")
        self.assertEqual(run.outcome("hold", refusal), "held")
        self.assertEqual(
            run.outcome("palette", dict(kind="answer", text="Blue")), "missing_fact"
        )
        self.assertIsNone(run.summary([])["proposal_precision"])
