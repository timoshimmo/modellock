"""Run actual locked workers plus supervisor rejection controls on inert data."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

if __package__:
    from . import supervisor as s
else:
    import supervisor as s


class Isolation(unittest.TestCase):
    def test_sentinel(self):
        denials = s.control("probe")
        self.assertEqual(
            set(denials),
            {
                "readSibling",
                "writeSibling",
                "metadata",
                "readAlias",
                "create",
                "network",
                "localSocket",
            },
        )
        self.assertEqual(set(denials.values()), {"DENIED"})

    def test_marker(self):
        self.assertEqual(s.control("marker"), "MARKER")

    def test_cleanup(self):
        with tempfile.TemporaryDirectory() as d, patch.object(tempfile, "tempdir", d):
            for mode, error in [("timeout", TimeoutError), ("overflow", OverflowError)]:
                with (
                    self.subTest(mode=mode),
                    self.assertRaisesRegex(error, "processing|response"),
                ):
                    s.control(mode)
                self.assertEqual(list(Path(d).iterdir()), [])

    def test_unknown_input(self):
        with patch.object(subprocess, "Popen") as spawn:
            for mode, data in [
                ("ifc", b"ISO-10303-21;"),
                ("fbx", b"other"),
                ("probe", b""),
                ("probe", b"x" * 65537),
                ("unregistered", b"control"),
            ]:
                with self.assertRaises(ValueError):
                    s.run(mode, data)
            spawn.assert_not_called()

    def test_special_files(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "model.ifc"
            os.mkfifo(path)
            with self.assertRaises(ValueError):
                s.read_pinned(Path(d), "ifc")
            link = Path(d) / "model.fbx"
            link.symlink_to(path)
            with self.assertRaises(OSError):
                s.read_pinned(Path(d), "fbx")

    def test_no_dispatch_before_filter(self):
        # A ready line alone must never authorize transfer.
        code = 'import sys;print("LOCKED",flush=True);sys.exit(9 if sys.stdin.buffer.read(1) else 0)'
        with subprocess.Popen(
            [sys.executable, "-ISc", code],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        ) as p:
            try:
                with self.assertRaisesRegex(RuntimeError, "unconfirmed"):
                    s.exchange(p, "probe", b"control", time.monotonic() + 5)
            finally:
                p.stdin.close()
            self.assertEqual(p.wait(timeout=3), 0)

    def test_output_oracles(self):
        results = json.loads((s.HERE / "isolation.json").read_text())
        inventory = json.loads((s.R1 / "ifc/evidence.json").read_text())["inventory"]
        ifc = results["projections"]["ifc"]
        self.assertEqual(
            {o["name"]: o["id"] for o in ifc["objects"]},
            {k: v["sourceId"] for k, v in inventory.items()},
        )
        camera = json.loads((s.R1 / "camera/evidence.json").read_text())["camera"]
        fbx = results["projections"]["fbx"]
        for key in ("NearPlane", "FarPlane", "FocalLength"):
            self.assertEqual(
                fbx[key[0].lower() + key[1:]], camera["fields"][key]["wire"]["value"]
            )
        for mode, pin in s.PINS.items():
            answer = results["projections"][mode]
            self.assertEqual(answer["sha256"], pin)
            with self.assertRaises(ValueError):
                s.validate_projection(mode, dict(answer, unexpected=True))
