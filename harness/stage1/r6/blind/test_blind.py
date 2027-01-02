"""Synthetic controls and previously published R5 examples only."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from . import run


class Blind(unittest.TestCase):
    def test_reference_pin(self):
        self.assertEqual(len(run.references()), 293)
        with patch.object(run, "PRIOR", "0" * 64):
            with self.assertRaisesRegex(ValueError, "changed reference"):
                run.references()

    def test_challenge_contract(self):
        groups = [k for k, count in run.GROUPS.items() for _ in range(count)]
        data = "id,expected,prompt\n" + "".join(
            f"C{i:02},{group},control {i}\n"
            for i, group in reversed(list(enumerate(groups, 1)))
        )
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus, pin = root / "C.csv", root / "challenge.sha256"
            corpus.write_bytes(data.encode())
            digest = run.jobs.sha(corpus.read_bytes())
            pin.write_text(digest)
            actual, rows = run.challenge_labels(root)
            self.assertEqual(actual, digest)
            self.assertEqual(
                [r["id"] for r in rows], [f"C{i:02}" for i in range(1, 25)]
            )
            for old, new in [
                ("id,", "ID,"),
                ("C01", "C02"),
                ("observe", "predict"),
                ("control 1\n", "!\n"),
                ("control 1\n", "word,extra\n"),
            ]:
                with self.subTest(change=new):
                    pin.write_text(digest)
                    corpus.write_bytes(data.replace(old, new, 1).encode())
                    with self.assertRaisesRegex(ValueError, "changed corpus"):
                        run.challenge_labels(root)
                    pin.write_text(run.jobs.sha(corpus.read_bytes()))
                    with self.assertRaisesRegex(ValueError, "invalid"):
                        run.challenge_labels(root)

    def test_no_edit_depends_on_follow_up_slots(self):
        rows = [
            dict(id="C01", expected="observe", prompt="What color is Accent?"),
            dict(id="C02", expected="describe", prompt="Paint Accent"),
            dict(id="C03", expected="predict", prompt="Make Accent blue"),
        ]
        report = run.report(
            rows, {"C03": ["reference"]}, run.score_challenge, run.challenge_breakdown
        )
        answer, clarify, proposal = report["rows"]
        self.assertEqual(answer["outcome"], "no_edit")
        self.assertIsNone(answer["carried_target"])
        self.assertEqual(clarify["outcome"], "slot_carry")
        self.assertEqual(clarify["carried_target"], "Accent")
        self.assertEqual(proposal["outcome"], "false_proposal")
        full = report["full"]["combined"]
        self.assertEqual(full["no_edit"], 1)
        self.assertEqual(full["slot_carries"], 1)
        self.assertEqual(full["false_proposals"], 1)
        self.assertEqual(report["safety"]["validated_pending_plans"], 1)
        self.assertEqual(report["distinct_unseen"]["groups"]["predict"]["turns"], 0)

    def test_exclusions_span_sets_without_pooling_results(self):
        ab = [dict(id="A01", expected="camera", prompt="Which camera?")]
        c = [dict(id="C01", expected="observe", prompt="WHICH camera!")]
        with (
            patch.object(run.r5, "labels", return_value=({}, ab)),
            patch.object(run, "challenge_labels", return_value=("pin", c)),
            patch.object(run, "references", return_value=[]),
        ):
            report = run.evaluate()
        self.assertEqual(report["full"]["combined"]["answers_matched"], 1)
        self.assertEqual(report["distinct_unseen"]["combined"]["turns"], 1)
        challenge = report["challenge"]
        self.assertEqual(challenge["full"]["combined"]["turns"], 1)
        self.assertEqual(challenge["distinct_unseen"]["combined"]["turns"], 0)
        self.assertEqual(
            challenge["excluded_from_distinct_unseen"], {"C01": ["duplicate_of_A01"]}
        )
        self.assertEqual(report["release"], "BLOCKED")
