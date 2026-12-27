"""Offline controls for the Prompt 06 snapshot. No publishing path."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import unittest

EVIDENCE = Path(sys.argv.pop(1)) if len(sys.argv) > 1 else Path("docs/stage-0/ingestion/evidence")
LAB = Path("harness/lab06")


def load(name):
    return json.loads((EVIDENCE / name).read_bytes())


def rows(path):
    with path.open() as source:
        return list(csv.DictReader(source))


def provenance(declared, detected):
    return dict(declared=declared, detected=detected,
                confidence="UNKNOWN" if not declared or not detected else
                "CONFLICT" if declared != detected else "CORROBORATED_ONLY")


def holds(record, current, today):
    required = ("File SHA-256", "Importer build", "profile", "approval", "expiry", "reviewer_id")
    reasons = [k for k in required if not record.get(k)]
    if record.get("Importer build") != current or (record.get("expiry") or today) <= today:
        reasons.append("STALE")
    return reasons + ["LAB_ONLY"]


class Campaign(unittest.TestCase):
    def test_integrity(self):
        index = load("index.json")
        for section, root in (("lab", LAB), ("summaries", EVIDENCE)):
            for name, expected in index[section].items():
                self.assertEqual(hashlib.sha256((root / name).read_bytes()).hexdigest(), expected)

    def test_screening(self):
        cases = load("screen.json") + load("probe.json")["controls"]
        self.assertEqual(len({c["id"] for c in cases}), 82)
        for c in cases:
            self.assertEqual(c["actual"], c["expected"], c["id"])
            self.assertEqual(c["status"], "PASS")
            self.assertRegex(c["sha256"], "^[a-f0-9]{64}$")
        self.assertEqual(load("probe.json")["socket_creation_denied"], ["IPv4", "IPv6", "Unix"])

    def test_registry(self):
        matrix = rows(EVIDENCE / "matrix.csv")
        routes = rows(Path("docs/stage-0/route-access.csv"))
        self.assertEqual(len(routes), 18)
        self.assertEqual({(x["route_id"], x["format"]) for x in routes},
                         {(x["route_id"], x["Format"]) for x in matrix if x["route_id"] != "LAB-IFC"})
        self.assertEqual(sum(r["test_status"] == "NOT_RUN" for r in matrix), 17)
        for r in matrix:
            self.assertEqual(r["publication"], "BLOCKED")
            self.assertEqual(r["Registry status"], "Not Validated")
            if r["test_status"] == "NOT_RUN":
                self.assertFalse(r["File SHA-256"])
                continue
            report = load(r["Evidence link"])
            mode = r["Fixture ID"].split("-")[-1]
            self.assertTrue(report["identical_reports"])
            self.assertEqual(report["attempts"], 2)
            self.assertEqual(report["inputs"]["model." + r["Format"].lower()]["sha256"],
                             r["File SHA-256"])
            self.assertEqual({s["id"]: s["sha256"] for s in report["marker_checks"]},
                             {k: v["sha256"] for k, v in report["inputs"].items()})
            failures = {c[0] for c in report[mode]["comparisons"] if c[3] == "FAIL"}
            self.assertEqual(r["test_status"], "FAIL" if failures else "PASS")
            if r["Format"] == "IFC":
                self.assertFalse(failures)
            else:
                expected = {"world_rgb", "view_layers"}
                if "FX02" in r["Fixture ID"]:
                    expected.update(("active_camera", "View.camera"))
                if mode == "missing":
                    expected.update(("decoded_texture", "materials"))
                self.assertEqual(failures, expected)
                self.assertEqual(len(report[mode]["residuals"]), 16 if "FX02" in r["Fixture ID"] else 14)

    def test_provenance_conflict(self):
        detected = load("fbx-FX02.json")["import"]["metadata"]["binary_version"]
        self.assertEqual(provenance(7500, detected),
                         dict(declared=7500, detected=7400, confidence="CONFLICT"))
        self.assertEqual(provenance(None, detected)["confidence"], "UNKNOWN")
        self.assertEqual(provenance(7400, detected)["confidence"], "CORROBORATED_ONLY")

    def test_publication_denials(self):
        record = {"File SHA-256": "a"*64, "Importer build": "lab1", "profile": "example",
                  "approval": "mock", "expiry": "2027-01-01", "reviewer_id": "mock"}
        for key in record:
            incomplete = record.copy()
            del incomplete[key]
            self.assertIn(key, holds(incomplete, "lab1", "2026-12-27"))
        self.assertIn("STALE", holds(record, "lab2", "2026-12-27"))
        self.assertIn("STALE", holds(record, "lab1", "2027-01-01"))
        self.assertEqual(holds(record, "lab1", "2026-12-27"), ["LAB_ONLY"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
