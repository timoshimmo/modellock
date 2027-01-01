"""Synthetic negative tests at importer, verifier and response boundaries."""

import json
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import os
import zlib

from prototype import approval, dialogue, jobs, project
from prototype.render.verify import image_check
from harness.stage1.r2.ai.run import ask, ready, send


class WorkerOutput(TestCase):
    def test_regular_bounded_and_single_link(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "worker"
            good = Path(temp) / "original"
            good.write_bytes(b"verified")
            self.assertEqual(jobs.output(good, 8), b"verified")
            with self.assertRaises(jobs.Denied):
                jobs.output(good, 7)
            for kind in (
                "symlink",
                "hardlink",
                "fifo",
                "empty",
                "directory",
                "missing",
            ):
                out = path.with_suffix("." + kind)
                if kind == "symlink":
                    out.symlink_to(good)
                elif kind == "hardlink":
                    out.hardlink_to(good)
                elif kind == "fifo":
                    os.mkfifo(out)
                elif kind == "empty":
                    out.touch()
                elif kind == "directory":
                    out.mkdir()
                with (
                    self.subTest(kind=kind),
                    self.assertRaisesRegex(jobs.Denied, "INVALID_OUTPUT"),
                ):
                    jobs.output(out, 8)

    def test_invalid_record(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "worker"
            for value in (
                '{"x":1,"x":1}',
                "[]",
                '{"score":NaN}',
                '{"score":1e999}',
                "[" * 1100,
            ):
                path.write_text(value)
                with self.assertRaisesRegex(jobs.Denied, "INVALID_RECORD"):
                    jobs.output_json(path, 4096, "INVALID_RECORD")

    def test_import_substitution(self):
        expected = jobs.ROOT / "importer/expected.json"

        def worker(script, folder):
            if fault == "source":
                (folder / "source.fbx").write_bytes(b"changed")
            (folder / "scene.json").symlink_to(expected)

        for fault, reason in (("source", "SOURCE_CHANGED"), ("scene", "SCENE_DRIFT")):
            with (
                patch.object(jobs, "execute", side_effect=worker),
                self.assertRaisesRegex(jobs.Denied, reason),
            ):
                jobs.import_room(jobs.SAMPLE.read_bytes())

    def test_verifier_duplicate_result(self):
        folder = jobs.LAB / "stage1/r2/run"

        def fake(script, target, cancelled):
            if script == jobs.RENDER:
                for name in ("still.png", "capture.json"):
                    (target / name).write_bytes((folder / name).read_bytes())
            else:
                (target / "checks.json").write_bytes(response)

        scene = json.loads((jobs.ROOT / "importer/expected.json").read_bytes())
        for response in (
            b'{"geometry":false,"geometry":true}',
            b'{"image":["bad"]}',
            b'{"image":null}',
        ):
            with (
                patch.object(jobs, "execute", side_effect=fake),
                self.assertRaisesRegex(jobs.Denied, "VERIFICATION_BLOCKED"),
            ):
                jobs.still(scene)

    def test_invalid_metadata_time(self):
        data = (jobs.LAB / "stage1/r2/run/still.png").read_bytes()
        for key, value in (
            (b"Date", b"2027/99/31 13:30:00"),
            (b"RenderTime", b"01:66.00"),
        ):
            start = data.index(b"tEXt" + key + b"\0")
            length = int.from_bytes(data[start - 4 : start], "big")
            field = b"tEXt" + key + b"\0" + value
            replaced = (
                data[: start - 4]
                + pack(">I", len(field) - 4)
                + field
                + pack(">I", zlib.crc32(field))
                + data[start + length + 8 :]
            )
            self.assertEqual(
                image_check(replaced, "room-cpu-v1")["reason"], "INVALID_PNG"
            )

    def test_ancillary_substitution_preserves_idat(self):
        for profile, name in (
            ("room-cpu-v1", "still.png"),
            ("room-detail-v1", "detail-still.png"),
        ):
            png = (jobs.LAB / "stage1/r2/run" / name).read_bytes()
            for tag, data in (
                (b"gAMA", pack(">I", 100000)),
                (b"iCCP", b"x\0\0" + zlib.compress(b"ignored")),
                (b"eXIf", bytes(54)),
                (b"pHYs", pack(">IIB", 100, 200, 1)),
                (b"tEXt", b"Camera\0Wrong"),
                (b"oFFs", bytes(9)),
            ):
                extra = (
                    pack(">I", len(data))
                    + tag
                    + data
                    + pack(">I", zlib.crc32(tag + data))
                )
                with self.subTest(profile=profile, tag=tag):
                    self.assertEqual(
                        image_check(png[:33] + extra + png[33:], profile)["reason"],
                        "INVALID_PNG",
                    )


class Policy(TestCase):
    def test_paraphrases_require_single_colour_and_named_target(self):
        with ready() as (db, state):
            view = project.context(state)
            for color, label in approval.PALETTE.items():
                for command in (
                    f"give the Accent wall a {label} finish",
                    f"I would like {label} on the Accent",
                    f"I'd like {label} on Accent",
                ):
                    reply = dialogue.respond(view, command)
                    self.assertEqual(
                        (reply["kind"], reply["color"]), ("propose", color)
                    )
                    approval.consent_scope(view, command, color)
                    for unsafe in (
                        "never " + command,
                        command + " and apply",
                        command + " or sage",
                        command.replace("Accent", "Floor"),
                        command + "; approve",
                    ):
                        with self.subTest(prompt=unsafe):
                            self.assertNotEqual(
                                dialogue.respond(view, unsafe)["kind"], "propose"
                            )
                            with self.assertRaisesRegex(jobs.Denied, "INVALID_PLAN"):
                                approval.consent_scope(view, unsafe, color)
            pending = ask(db, state, "Give Accent a blue finish")
            self.assertEqual(pending["phase"], "PROPOSED")
            applied = send(db, pending, "approve", id=pending["proposal"]["id"])
            self.assertEqual(send(db, applied, "rollback")["scene"], state["scene"])

    def test_use_requires_prior_and_expires(self):
        with ready() as (db, state):
            self.assertIsNone(ask(db, state, "Use sage")["proposal"])
            state = db.state()
            requested = ask(db, state, "Tint Accent")
            unrelated = ask(db, requested, "How many meshes?")
            self.assertIsNone(ask(db, unrelated, "Use blue")["proposal"])

    def test_wrong_prompt_clarification_and_noop(self):
        with ready() as (db, state):
            view = project.context(state)
            for response in (
                dialogue.respond(view, "Accent"),
                dialogue.reply(
                    "answer",
                    "Accent already has base colour #d7bc94. No change is needed.",
                    "Accent",
                    "#d7bc94",
                ),
            ):
                with (
                    patch.object(dialogue, "respond", return_value=response),
                    self.assertRaises(jobs.Denied),
                ):
                    ask(db, state, "Show the cameras")
                self.assertEqual(db.state(), state)
                with self.assertRaises(jobs.Denied):
                    project.turn(state, "Show the cameras", 100, recorded=response)
