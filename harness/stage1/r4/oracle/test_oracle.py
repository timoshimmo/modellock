"""Controls against copies of real captures. No Blender invocation."""

import json
import os
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from unittest import TestCase

from PIL import Image

from harness.stage1.r4.oracle.audit import (
    CASES,
    DEFAULT as CONTROL,
    STAGE,
    audit,
    digest,
    image,
    read,
)


DEFAULT = Path(os.getenv("ML_CUSTODY_RUN", CONTROL))


class Readback(TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.run_dir = Path(work.name)
        for source in (*DEFAULT.glob("*.json"), *DEFAULT.glob("*still.png")):
            copyfile(source, self.run_dir / source.name)

    def result(self, index=0):
        return audit(self.run_dir, CASES[index])

    def put(self, name, value):
        (self.run_dir / name).write_text(json.dumps(value))

    def test_anchors_and_unchanged_controls(self):
        for case in CASES:
            image((STAGE / "r1/run" / (case.prefix + "still.png")).read_bytes(), case)
            self.assertEqual(set(audit(DEFAULT, case).values()), {"MATCH"})

    def test_dimension_isolation(self):
        cases = (
            (
                "geometry",
                "vertices",
                lambda o: o["vertices"][0].__setitem__(1, 3.0000001),
            ),
            ("geometry", "winding", lambda o: o["faces"][0].reverse()),
            ("geometry", "parent", lambda o: o.update(parent="Artwork")),
            ("geometry", "index", lambda o: o["faces"][0].__setitem__(2, True)),
            ("camera", "fov", lambda c: c.update(fov=50.69235188389338)),
            ("camera", "clip", lambda c: c.update(near=0.1)),
            ("camera", "pose", lambda c: c["matrix"][0].__setitem__(3, 1.1)),
            ("camera", "fit", lambda c: c.update(fit="AUTO")),
            ("appearance", "slot", lambda o: o.update(material="Artwork")),
            ("appearance", "alpha", lambda o: o["rgba"].pop()),
            ("appearance", "roughness", lambda o: o.update(roughness=0.6)),
        )
        for dimension, name, change in cases:
            with self.subTest(name=name):
                data = read(DEFAULT / "capture.json")
                change(data["cameras" if dimension == "camera" else "objects"][0])
                self.put("capture.json", data)
                result = self.result()
                self.assertEqual(result[dimension], "FAIL")
                self.assertEqual(result["binding"], "FAIL")
                for key in {"geometry", "camera", "appearance", "rgb"} - {dimension}:
                    self.assertEqual(result[key], "MATCH")

    def test_missing_and_ambiguous_capture(self):
        path = self.run_dir / "capture.json"
        data = read(path)
        del data["objects"][0]["rgba"]
        self.put(path.name, data)
        self.assertEqual(self.result()["appearance"], "BLOCKED")
        for raw in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":1e500}', ""):
            path.write_text(raw)
            self.assertEqual(self.result()["geometry"], "BLOCKED")
        path.unlink()
        self.assertEqual(self.result()["camera"], "BLOCKED")
        self.assertEqual(set(self.result(1).values()), {"MATCH"})

    def test_lens(self):
        data = read(DEFAULT / "facts.json")
        data["camera"]["lensMm"] = 37.999
        self.put("facts.json", data)
        self.assertEqual(self.result()["camera"], "FAIL")

    def test_expired_missing_or_conflicting_consent(self):
        for why in ("expired", "missing", "wrong tint", "rollback"):
            with self.subTest(why=why):
                history = read(DEFAULT / "history.json")
                if why == "expired":
                    history[12]["at"] = history[11]["proposal"]["expires"]
                elif why == "missing":
                    del history[12]
                elif why == "wrong tint":
                    history[11]["proposal"]["color"] = CASES[1].tint
                else:
                    history[18]["result"] = history[12]["result"]
                self.put("history.json", history)
                result = self.result()
                self.assertEqual(result["appearance"], "BLOCKED")
                self.assertEqual(result["binding"], "BLOCKED")
                self.assertEqual(result["geometry"], "MATCH")

    def test_rehashed_pixel(self):
        path = self.run_dir / "still.png"
        with Image.open(path) as original:
            edited = original.copy()
        r, g, b = edited.getpixel((0, 0))
        edited.putpixel((0, 0), (r ^ 1, g, b))
        edited.save(path)
        data = read(DEFAULT / "capture.json")
        data["png"] = digest(path.read_bytes())
        self.put("capture.json", data)
        result = self.result()
        self.assertEqual(result["rgb"], "FAIL")
        self.assertEqual(result["binding"], "FAIL")
        self.assertEqual(result["appearance"], "MATCH")

    def test_resealed_wrong_material_with_positive_report(self):
        data = read(DEFAULT / "capture.json")
        data["objects"][0]["rgba"] = read(DEFAULT / "detail-capture.json")["objects"][
            0
        ]["rgba"]
        report = read(DEFAULT / "report.json")
        report["capture"] = digest(data)
        report.pop("id")
        report["id"] = digest(report)
        history = read(DEFAULT / "history.json")
        history[17]["report"] = report
        self.put("history.json", history)
        self.put("capture.json", data)
        self.put("report.json", report)
        result = self.result()
        self.assertEqual(result["binding"], "MATCH")
        self.assertEqual(result["rgb"], "MATCH")
        self.assertEqual(result["appearance"], "FAIL")

    def test_report_and_attempt(self):
        data = read(DEFAULT / "capture.json")
        data["job"] = read(DEFAULT / "detail-capture.json")["job"]
        self.put("capture.json", data)
        self.assertEqual(self.result()["binding"], "FAIL")
        (self.run_dir / "report.json").unlink()
        self.assertEqual(self.result()["binding"], "BLOCKED")

    def test_resealed_contradictory_verdict(self):
        def mismatch(r):
            job = r["job"]
            job["diagnostics"]["image"]["reason"] = "RASTER_MISMATCH"
            job["events"][-1]["diagnostics"] = job["diagnostics"]

        for change in (
            mismatch,
            lambda r: r["job"]["usage"].update(completed=0),
            lambda r: r["job"]["events"][-1].update(seq=1),
            lambda r: r["job"]["events"][-1].update(at=False),
            lambda r: r["job"]["events"][1].update(diagnostics={"geometry": "FAIL"}),
            lambda r: r["job"]["events"][0].update(seq=True),
            lambda r: r.pop("geometry"),
            lambda r: r.update(camera=False),
            lambda r: r["job"]["diagnostics"].update(geometry="FAIL"),
            lambda r: r["job"]["events"][-1]["diagnostics"].update(camera="FAIL"),
            lambda r: r["job"].update(attempt=True),
        ):
            report = read(DEFAULT / "report.json")
            history = read(DEFAULT / "history.json")
            change(report)
            report.pop("id")
            report["id"] = digest(report)
            history[17]["report"] = report
            self.put("history.json", history)
            self.put("report.json", report)
            self.assertEqual(self.result()["binding"], "FAIL")

    def test_failed_consent_verification(self):
        for index in (12, 18):
            history = read(DEFAULT / "history.json")
            history[index]["verification"]["appearance"] = 1
            self.put("history.json", history)
            self.assertEqual(self.result()["binding"], "BLOCKED")

    def test_archived_transitions_bound_to_report(self):
        for key, value in (
            ("status", "CANCELLED"),
            ("attempt", True),
            ("at", 0),
            ("id", "other"),
        ):
            with self.subTest(key=key):
                history = read(DEFAULT / "history.json")
                history[14][key] = value
                self.put("history.json", history)
                self.assertEqual(self.result()["binding"], "FAIL")
                self.assertEqual(self.result(1)["binding"], "MATCH")
