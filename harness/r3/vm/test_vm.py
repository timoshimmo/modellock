"""Host decisions use pinned reference bytes. No guest is trusted to self-approve."""

import base64
import json
from pathlib import Path
import sys
import tempfile
import unittest

if __package__:
    from . import stage, trial
else:
    import stage
    import trial


def sample(kind):
    uid = trial.UID[kind]
    data = base64.b64encode(trial.expected(kind)).decode()
    return (
        f"R3_BOOT {uid}\nR3_CHECKS\nR3_BOUNDARY {uid} guard-read guard-write input-write socket denied\n"
        f"R3_RESULT {data}\n[ 30.01] reboot: Power down\n"
    ).encode()


class Boundary(unittest.TestCase):
    def test_wrong_inputs(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            out = folder / "inputs"
            name = folder / "model.ifc"
            name.write_bytes(bytes(2773))
            with self.assertRaises(ValueError):
                stage.stage(folder, out, "ifc")
            self.assertFalse(out.exists())
            (folder / "model.fbx").symlink_to(name)
            with self.assertRaises(OSError):
                stage.stage(folder, out, "fbx")
            self.assertFalse(out.exists())

    def test_incomplete(self):
        good = sample("ifc")
        self.assertEqual(trial.validate("ifc", good)["delivery"], "BLOCKED")
        for bad in (
            good.replace(b"2001", b"2002"),
            good.replace(b"guard-read", b"unknown"),
            good.replace(b"R3_CHECKS", b""),
            good.replace(b"Power down", b"halt"),
            good.replace(b"R3_RESULT ", b"R3_RESULT xx"),
            good + good,
            b"x" * 16385,
            sample("fbx"),
            good.replace(b"R3_RESULT ", b"R3_RESULT AAAA"),
        ):
            with self.assertRaises(ValueError):
                trial.validate("ifc", bad)

    def test_host_reaps(self):
        with tempfile.TemporaryDirectory() as root:
            env = {"R3_WORK": root}
            with self.assertRaises(TimeoutError):
                trial.execute(
                    [sys.executable, "-ISc", "import time; time.sleep(10)"], env, 0.15
                )
            with self.assertRaises(ValueError):
                trial.execute([sys.executable, "-ISc", "print('x'*18000)"], env)
            with self.assertRaises(RuntimeError):
                trial.execute([sys.executable, "-ISc", "raise SystemExit(3)"], env)

    def test_retained(self):
        evidence = json.loads((trial.HERE / "evidence.json").read_bytes())
        self.assertIs(evidence["independent"], False)
        rows = evidence["runs"]
        self.assertEqual([r["kind"] for r in rows], ["ifc", "fbx"] * 2)
        for r in rows:
            self.assertLess(r["begin"], r["end"])
            self.assertLess(r["end"] - r["begin"], 301)
            for key, v in trial.validate(r["kind"], r["serial"].encode()).items():
                self.assertEqual(r[key], v)
        for a, b in (rows[:2], rows[2:]):
            self.assertLess(max(a["begin"], b["begin"]), min(a["end"], b["end"]))
        self.assertGreaterEqual(
            min(r["begin"] for r in rows[2:]), max(r["end"] for r in rows[:2])
        )
