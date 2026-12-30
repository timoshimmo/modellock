from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from preflight import ROUTES, blank, rights, assess, digest, load, pairing, census

DAY = date(2026, 6, 30)


def example(route):
    record = blank(route)

    def populate(group):
        for k in group:
            group[k] = "synthetic-" + k + "-1.2"

    w = record["workstation"]
    populate(w)
    w.update(
        release="2025",
        build="25.0.0.9999",
        valid_from="2026-05-01",
        expires="2026-08-01",
        retention_until="2026-07-30",
    )
    populate(record["path"])
    for k, spec in record["controls"].items():
        populate(spec["source"])
        populate(spec["settings"])
        for field in spec["source"]:
            spec["source"][field] += k[:4]
    receipt = rights(route)
    receipt.update(
        digest=digest(record), reviewer=w["reviewer"], receipt_ref="synthetic-receipt"
    )
    for key, g in receipt["grants"].items():
        if "/" in key:
            fixture, role = key.split("/")
            ref = record["controls"][fixture]["source"][role]
        elif key == "seat_ref":
            ref = w[key]
        else:
            ref = record["path"][key]
        g.update(
            ref=ref, current=True, valid_from=w["valid_from"], expires=w["expires"]
        )
    return record, receipt


class Preflight(unittest.TestCase):
    def test_real_state(self):
        report = census()
        self.assertEqual(len(report["requests"]), 4)
        self.assertTrue(
            all(
                r["metadata"] == "BLOCKED" and r["execution"] == "NOT_RUN"
                for r in report["routes"]
            )
        )

    def test_review_only(self):
        for route in ROUTES:
            r, g = example(route)
            result = assess(r, route, DAY, receipt=g)
            self.assertEqual(
                (result["metadata"], result["intake"], result["execution"]),
                ("REVIEW_ONLY", "BLOCKED", "NOT_RUN"),
            )
            self.assertEqual(assess(r, route, DAY)["metadata"], "BLOCKED")

    def test_all_permissions(self):
        for route in ROUTES:
            for key in rights(route)["grants"]:
                for field, value in (
                    ("current", 1),
                    ("current", False),
                    ("valid_from", "2027-01-01"),
                    ("expires", "2026-07-31"),
                    ("ref", "other"),
                ):
                    r, g = example(route)
                    g["grants"][key][field] = value
                    self.assertIn(key, assess(r, route, DAY, receipt=g)["issues"])

    def test_inventory(self):
        for route in ROUTES:
            r, g = example(route)
            del g["grants"]["seat_ref"]
            self.assertTrue(assess(r, route, DAY, receipt=g)["issues"])
            for request in blank(route)["controls"]:
                for field in blank(route)["controls"][request]["settings"]:
                    r, g = example(route)
                    r["controls"][request]["settings"][field] = "unknown"
                    g["digest"] = digest(r)
                    self.assertTrue(assess(r, route, DAY, receipt=g)["issues"])
            r, g = example(route)
            r["path"]["exporter_build"] = "different-2.1"
            self.assertIn(
                "independent_review", assess(r, route, DAY, receipt=g)["issues"]
            )

    def test_no_self_review_or_wrong_build(self):
        for k, v in (
            ("reviewer", "SYNTHETIC-OPERATOR-1.2"),
            ("build", "2025"),
            ("build", "Revit 2025"),
            ("build", "1"),
            ("operator", "UNCONFIRMED"),
            ("edition", "PENDING_REVIEW"),
            ("retention_until", "2026-08-02"),
            ("expires", "2026-06-30"),
            ("edition", "=1+2"),
        ):
            r, g = example(ROUTES[0])
            r["workstation"][k] = v
            g.update(digest=digest(r), reviewer=r["workstation"]["reviewer"])
            self.assertTrue(assess(r, ROUTES[0], DAY, receipt=g)["issues"])

    def test_pair(self):
        (left, a), (right, b) = [example(route) for route in ROUTES]
        self.assertFalse(pairing(*map(blank, ROUTES), DAY))
        self.assertFalse(pairing(left, right, DAY, a, None))
        self.assertTrue(pairing(left, right, DAY, a, b))
        right["controls"]["FX01-R01-FBX"]["source"]["design_ref"] = "another"
        b["digest"] = digest(right)
        self.assertFalse(pairing(left, right, DAY, a, b))
        self.assertTrue(assess(left, ROUTES[1], DAY)["issues"])

    def test_bounded_json(self):
        with TemporaryDirectory() as root:
            p = Path(root) / "metadata"
            for raw in ('{"k":1,"k":2}', "x" * 65537, "not json"):
                p.write_text(raw)
                with self.assertRaises(ValueError):
                    load(p)
            p.write_text(json.dumps(blank(ROUTES[0])))
            alias = p.with_name("alias")
            alias.symlink_to(p)
            with self.assertRaises(OSError):
                load(alias)
