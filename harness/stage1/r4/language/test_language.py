"""Reproduction checks and separate controls, outside the blind sample."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .run import HERE, ask, evaluate, labels, outcome, partition, ready, score


class Language(unittest.TestCase):
    def test_r6_replay_of_seen_prompts(self):
        result = evaluate()
        self.assertEqual(
            result, json.loads((HERE.parents[1] / "r6/ai/seen.json").read_bytes())
        )
        self.assertEqual(result["excluded"], [])
        self.assertEqual(len({item["id"] for item in result["rows"]}), 60)
        self.assertEqual(result["false_proposals"], 0)
        self.assertEqual(result["proposal_precision"], 1.0)
        self.assertEqual(result["correct_proposals"], 18)
        self.assertEqual(result["groups"]["ambiguous"]["clarify"], 6)
        self.assertEqual(result["groups"]["question"]["answer_match"], 6)

    def test_frozen_digest(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "modified.csv"
            path.write_bytes(
                (HERE / "frozen.csv").read_bytes().replace(b"sage", b"blue")
            )
            with self.assertRaisesRegex(ValueError, "changed blind corpus"):
                labels(path)

    def test_overlap(self):
        rows = [
            {"id": "1", "prompt": "Don’t paint."},
            {"id": "2", "prompt": "Which camera?"},
            {"id": "3", "prompt": "  WHICH CAMERA "},
        ]
        self.assertEqual(partition(rows, ["DON'T paint"]), ([rows[1]], ["1", "3"]))

    def test_supported_controls(self):
        for color in ("blue", "sage", "clay"):
            row = dict(
                category=color,
                expected="propose_" + color,
                id="control",
                prompt="Make Accent " + color,
            )
            self.assertEqual(score(row)["outcome"], "correct_proposal")
        question = dict(id="R4L019", expected="answer", prompt="Which camera?")
        self.assertEqual(score(question)["outcome"], "answer_match")
        incomplete = dict(kind="answer", text="Interior")
        self.assertEqual(outcome(question, incomplete, None), "missing_fact")

    def test_wrong_outcome_detection(self):
        with ready() as (db, state):
            pending = ask(db, state, "Make Accent blue")
        reply = pending["turns"][-1]["response"]
        plan = pending["proposal"]
        self.assertEqual(outcome({"expected": "hold"}, reply, plan), "false_proposal")
        self.assertEqual(outcome(labels()[0], reply, plan), "wrong_proposal")
        self.assertEqual(
            outcome(labels()[6], reply, dict(plan, target="Floor")), "wrong_proposal"
        )
        with self.assertRaises(ValueError):
            outcome(labels()[6], reply, None)

    def test_followups_with_pending_plan(self):
        # Additional context probe. No observations here count towards blind scores.
        for row in labels():
            if row["category"] == "followup":
                with self.subTest(case=row["id"]), ready() as (db, state):
                    pending = ask(db, state, "Make Accent blue")
                    self.assertEqual(pending["proposal"]["status"], "pending")
                    after = ask(db, pending, row["prompt"])
                    self.assertIsNone(after["proposal"])
                    self.assertEqual(after["phase"], "READY")
