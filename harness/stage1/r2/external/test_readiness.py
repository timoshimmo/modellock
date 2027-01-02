"""Private, disposable rehearsal. No signed claims or real grants."""

from datetime import timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import sys

from harness.stage1.r2.external import readiness as kit

# R6's standalone tests import the CLI as "preflight".
with patch.dict(sys.modules, preflight=kit.rev):
    from harness.r6.revit.test_preflight import example, DAY


class Packet(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "private"
        kit.prepare(self.folder)
        self.build = kit.rev.digest(kit.manifest())

    def save(self, name, value):
        (self.folder / name).write_text(json.dumps(value))

    def status(self):
        return kit.assess(self.folder, DAY)

    def pair(self):
        (left, a), (right, b) = map(example, kit.rev.ROUTES)
        for name, value in zip(kit.REVIT, [left, right, a, b], strict=True):
            self.save(name, value)

    def supply(self, stage):
        form = kit.blank(stage, self.build)
        ids = self.status()["digests"]
        form.update(
            owner="author",
            witness="peer",
            signed_record="synthetic-record",
            issued=DAY.isoformat(),
            expires=(DAY + timedelta(days=1)).isoformat(),
            parents={k: ids[k] for k in form["parents"]},
        )
        for key in form["evidence"]:
            form["evidence"][key] = "synthetic-" + key
        if stage == "B":
            form.update(
                scanner_valid_until=form["expires"],
                independent=True,
                cleanup_confirmed=True,
                limits=dict.fromkeys(kit.LIMITS, 1),
                denied=dict.fromkeys(kit.DENIALS, True),
            )
        if stage == "E":
            form.update(
                reviewers=["judge1", "judge2"],
                currency="USD",
                micro_units=dict(incurred=1, committed=1, worst=1, reserve=1, cap=5),
            )
        self.save(stage + ".json", form)
        return form

    def test_blank_and_build(self):
        result = self.status()
        self.assertEqual(
            result,
            json.loads(
                (Path(__file__).resolve().parents[2] / "r6/blank.json").read_bytes()
            ),
        )
        with self.assertRaises(FileExistsError):
            kit.prepare(self.folder)
        with self.assertRaises(ValueError):
            kit.prepare(kit.ROOT / "private")
        self.save("manifest.json", {})
        self.assertEqual(set(self.status()["metadata"].values()), {"BUILD_MISMATCH"})

    def test_public_directory_rejected(self):
        self.folder.chmod(0o755)
        with self.assertRaises(ValueError):
            self.status()

    def test_no_review_or_expiry(self):
        self.pair()
        self.assertIn("A", self.status()["digests"])
        self.assertNotIn(
            "A", kit.assess(self.folder, DAY + timedelta(days=90))["digests"]
        )
        self.save(kit.REVIT[-1], {})
        self.supply("B")
        self.assertEqual(self.status()["metadata"]["C"], "WAITING")

    def test_bad_host(self):
        self.pair()
        valid = self.supply("B")
        for change in [
            dict(witness="author"),
            dict(issued=DAY.strftime("%Y%m%d")),
            dict(witness="tbd"),
            dict(signed_record="pending"),
            dict(extra="sensitive"),
            dict(issued="2099-01-01"),
            dict(expires=DAY.isoformat()),
            dict(scanner_valid_until=DAY.isoformat()),
            dict(independent=1),
            dict(cleanup_confirmed=False),
            dict(limits=dict(valid["limits"], cpu=True)),
            dict(denied=dict(valid["denied"], network=1)),
            dict(signed_record="../unsafe"),
        ]:
            with self.subTest(change=change):
                self.save("B.json", dict(valid, **change))
                self.assertEqual(self.status()["metadata"]["B"], "BLOCKED")

    def test_chain_binding_and_cost(self):
        self.pair()
        for stage in kit.PRE:
            self.supply(stage)
        report = self.status()
        self.assertEqual(set(report["metadata"].values()), {"REVIEW_ONLY"})
        self.assertEqual(
            [report[k] for k in ("execution", "intake", "delivery")],
            ["NOT_RUN", "BLOCKED", "BLOCKED"],
        )
        form = kit.rev.load(self.folder / "E.json")
        for change in [
            dict(reviewers=["same", "same"]),
            dict(reviewers=["peer", "judge1"]),
            dict(micro_units=dict(form["micro_units"], cap=4)),
        ]:
            self.save("E.json", dict(form, **change))
            self.assertEqual(self.status()["metadata"]["E"], "BLOCKED")
            self.assertEqual(self.status()["metadata"]["F"], "WAITING")
        self.save("E.json", form)
        host = kit.rev.load(self.folder / "B.json")
        self.save("B.json", dict(host, witness="other-reviewer"))
        self.assertEqual(self.status()["metadata"]["C"], "BLOCKED")
        self.assertEqual(self.status()["metadata"]["F"], "WAITING")

    def test_hardlinked_return(self):
        self.supply("B")
        self.assertEqual(self.status()["metadata"]["B"], "REVIEW_ONLY")
        (self.folder / "alias").hardlink_to(self.folder / "B.json")
        self.assertEqual(self.status()["metadata"]["B"], "BLOCKED")

    def test_malformed_and_symlink(self):
        path = self.folder / "B.json"
        for raw in ('{"a":1,"a":2}', "z" * 65537, "[1]"):
            path.write_text(raw)
            self.assertEqual(self.status()["metadata"]["B"], "BLOCKED")
        path.rename(self.folder / "stale")
        path.symlink_to("stale")
        self.assertEqual(self.status()["metadata"]["B"], "BLOCKED")
