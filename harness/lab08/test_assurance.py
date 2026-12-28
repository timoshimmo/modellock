from copy import deepcopy
import json
from pathlib import Path
import unittest

from assurance import verify, binding, manifest, digest
from corpus import cases
from campaign import sweep, ifc_cases
from model import seal

ROOT = Path(__file__).resolve().parents[1] / "lab07"


class Verification(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((ROOT / "scene.json").read_bytes())
        self.ifc = json.loads((ROOT / "ifc.json").read_bytes())

    def test_catalogue(self):
        for base, labels in [
            (self.s, list(cases(self.s))),
            (self.ifc, list(ifc_cases(self.ifc))),
        ]:
            pinned = digest(manifest(base))
            for key, _, x, wanted in labels:
                with self.subTest(case=key):
                    # The separate approval ledger is tested on freshly captured bytes.
                    approved = x["overrides"] if key == "M02" else []
                    r = verify(base, x, approved, pinned=pinned)
                    self.assertEqual(r["comparison"], wanted)
                    self.assertEqual(r["delivery"], "BLOCKED")
            self.assertEqual(digest(manifest(base)), pinned)

    def test_stale_evidence(self):
        for key in binding(self.s, []):
            wrong = binding(self.s, [])
            wrong[key] = "other"
            r = verify(self.s, self.s, observed=wrong)
            self.assertEqual(set(r["comparison"].values()), {"BLOCKED"})
        for candidate in [None, {}, dict(self.s, unknown="true")]:
            self.assertEqual(
                set(verify(self.s, candidate)["comparison"].values()), {"BLOCKED"}
            )
        self.assertEqual(
            set(verify(self.s, self.s, pinned="0" * 64)["comparison"].values()),
            {"BLOCKED"},
        )

    def test_creative_lineage(self):
        attempt = binding(self.s, [])
        attempt["mode"] = "CREATIVE"
        self.assertEqual(
            set(
                verify(self.s, self.s, expected=attempt, observed=attempt)[
                    "comparison"
                ].values()
            ),
            {"BLOCKED"},
        )

    def test_unauthorized_overlay(self):
        _, _, candidate, _ = next(row for row in cases(self.s) if row[0] == "M02")
        self.assertEqual(
            verify(self.s, candidate)["comparison"]["appearance"], "BLOCKED"
        )
        bad = candidate["overrides"]
        bad[0]["displacement"] = 1
        self.assertEqual(
            verify(self.s, candidate, bad)["comparison"]["geometry"], "BLOCKED"
        )

    def test_malformed_types(self):
        for name in ["visible", "faceSlots", "local", "shift_x", "uv"]:
            c = deepcopy(self.s)
            s = c["scene"]
            target = next(o for o in s["objects"] if o["name"] == "UnitA")
            if name == "visible":
                target["visible"] = 1
            if name == "faceSlots":
                target["faceSlots"][0] = True
            if name == "local":
                target["local"][1] = False
            if name == "shift_x":
                s["cameras"][0]["shift_x"] = False
            if name == "uv":
                s["meshes"][0]["uv"][0][0][0] = True
            self.assertIn("BLOCKED", verify(self.s, c)["comparison"].values(), name)

    def test_hidden_instance(self):
        hidden = deepcopy(self.s)
        unit = next(o for o in hidden["scene"]["objects"] if o["name"] == "UnitB")
        unit["visible"] = False
        base = json.loads(seal(hidden))
        child = deepcopy(base)
        obj = next(o for o in child["scene"]["objects"] if o["id"] == unit["id"])
        for key in ("local", "world"):
            obj[key][3] += 0.1
        self.assertEqual(verify(base, child)["comparison"]["geometry"], "CHANGED")

    def test_inconsistent_subthreshold_local(self):
        c = deepcopy(self.s)
        c["scene"]["objects"][-1]["local"][3] += 5e-7
        self.assertEqual(verify(self.s, c)["comparison"]["geometry"], "BLOCKED")

    def test_numeric_sweep(self):
        for base in [self.s, self.ifc]:
            self.assertEqual(
                [r["actual"] for r in sweep(base)], ["SAME", "SAME", "SAME", "CHANGED"]
            )
