import json
from pathlib import Path
from unittest import TestCase, mock
import tempfile
import os
from harness.r5.vm.run import trial, expected, stage, HERE


class Guest(TestCase):
    def test_receipts(self):
        evidence = json.loads((HERE / "evidence.json").read_text())
        self.assertIs(evidence["independent"], False)
        self.assertEqual(evidence["host"], "local TCG")
        runs = evidence["runs"]
        self.assertEqual([r["kind"] for r in runs], ["ifc", "fbx"])
        self.assertLess(max(r["begin"] for r in runs), min(r["end"] for r in runs))
        r3 = json.loads((trial.HERE / "evidence.json").read_text())["sha256"]
        for name, digest in evidence["sha256"].items():
            if not name.endswith(".img"):
                self.assertEqual(digest, r3[name])
        self.assertTrue(
            {
                "qemu-system-x86_64",
                "ifc.img",
                "fbx.img",
                next(n for n in r3 if n.startswith("vmlinuz")),
            }
            <= evidence["sha256"].keys()
        )
        with mock.patch.object(trial, "expected", expected):
            for row in runs:
                raw = row["serial"].encode()
                summary = trial.validate(row["kind"], raw)
                self.assertEqual(summary, {k: row[k] for k in summary})
                self.assertEqual(row["delivery"], "BLOCKED")
                for bad in (
                    raw.replace(b"denied", b"allowed"),
                    raw.split(b"reboot")[0],
                    raw.replace(b"R3_RESULT ", b"R3_RESULT YWJj"),
                    raw + raw,
                ):
                    with self.assertRaises(ValueError):
                        trial.validate(row["kind"], bad)

    def test_unknown_generation(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.dict(os.environ, R3_WORK=folder, R5_SOURCE=folder),
        ):
            p = Path(folder) / "model.fbx"
            p.write_bytes(b"unregistered")
            with self.assertRaises(ValueError):
                stage("fbx")
            self.assertFalse((Path(folder) / "fbx/inputs").exists())
