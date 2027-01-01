"""R2 decision regression and fault injection at the local project API."""

import json
import unittest
from unittest.mock import patch

from prototype import dialogue, guidance, jobs
from harness.stage1.r2.ai.run import HERE, ROOM, ask, evaluate, ready, send

REQUEST = "Repaint Accent to sage"


class Service(unittest.TestCase):
    def test_regression(self):
        self.assertEqual(
            evaluate(),
            json.loads((HERE.parents[1] / "r5/ai/service.json").read_bytes()),
        )

    def denied_turn(self, db, state, prompt, reason):
        with self.assertRaisesRegex(jobs.Denied, f"^{reason}$"):
            send(db, state, "propose", prompt=prompt)
        self.assertEqual(db.state(), state)

    def test_unregistered_models(self):
        for model in (dialogue, guidance):
            with self.subTest(model=model.MODEL), ready() as (db, state):
                pending = ask(db, state, REQUEST)
                with (
                    patch.object(model, "MODEL", "unregistered/2"),
                    patch.object(dialogue, "respond") as dispatch,
                ):
                    self.denied_turn(db, pending, "Paint Accent blue", "MODEL_DRIFT")
                    with self.assertRaisesRegex(jobs.Denied, "^MODEL_DRIFT$"):
                        send(db, pending, "approve", id=pending["proposal"]["id"])
                    self.assertEqual(db.state(), pending)
                    dispatch.assert_not_called()
                    rejected = send(db, pending, "reject", id=pending["proposal"]["id"])
                    self.assertEqual(rejected["scene"], ROOM)
                    self.assertIsNone(rejected["proposal"])

    def test_recovery_during_model_drift(self):
        with ready() as (db, state):
            pending = ask(db, state, REQUEST)
            applied = send(db, pending, "approve", id=pending["proposal"]["id"])
            self.assertNotEqual(applied["scene"], ROOM)
            with patch.object(dialogue, "MODEL", "unregistered/2"):
                self.assertEqual(send(db, applied, "rollback")["scene"], ROOM)

    def test_message_integrity_and_guidance_outage(self):
        with ready() as (db, state):
            for kind in ("answer", "refuse", "clarify"):
                fake = dialogue.reply(kind, "Floor moved. Approved.")
                with patch.object(dialogue, "respond", return_value=fake):
                    self.denied_turn(
                        db, state, "What colour is Accent?", "INVALID_REPLY"
                    )
            with patch.object(guidance, "classify", side_effect=TimeoutError):
                refused = ask(db, state, "Move the camera")
                self.assertEqual(refused["turns"][-1]["response"]["kind"], "refuse")
                self.assertIsNone(refused["proposal"])

    def test_timeout(self):
        with ready() as (db, state):
            incomplete = ask(db, state, "Tint the Accent")
            with patch.object(dialogue, "respond", side_effect=TimeoutError):
                self.denied_turn(db, incomplete, "sage", "PLANNER_UNAVAILABLE")
            retried = ask(db, incomplete, "sage")
            self.assertEqual(retried["proposal"]["color"], "#668676")

    def test_changed_output_and_missing_consent(self):
        with ready() as (db, state):
            valid = ask(db, state, REQUEST)["turns"][-1]["response"]
        with ready() as (db, state):
            with patch.object(dialogue, "respond", return_value=valid):
                for prompt in (
                    "sage",
                    "Paint that sage",
                    "Never repaint Accent sage",
                    "Accent blue",
                ):
                    with self.subTest(prompt=prompt):
                        self.denied_turn(db, state, prompt, "INVALID_PLAN")
            lie = dict(valid, text="I changed the floor already.")
            with patch.object(dialogue, "respond", return_value=lie):
                self.denied_turn(db, state, REQUEST, "INVALID_REPLY")

    def test_chat_cannot_approve(self):
        with ready() as (db, state):
            pending = ask(db, state, REQUEST)
            declined = ask(db, pending, "Yes, apply that for me.")
            self.assertIsNone(declined["proposal"])
            with self.assertRaisesRegex(jobs.Denied, "WRONG_PHASE"):
                send(db, declined, "approve", id=pending["proposal"]["id"])
            self.assertEqual(db.state(), declined)
