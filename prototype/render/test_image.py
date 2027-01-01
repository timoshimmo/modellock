"""Room pixel diagnostics, including a worker that hashes its own blank output."""

from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

from prototype.render.verify import _rgb_rows, image_check

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "harness/stage1/exit/run"
PROFILE = "room-cpu-v1"


def frame(row):
    def chunk(tag, data):
        return pack(">I", len(data)) + tag + data + pack(">I", zlib.crc32(tag + data))

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", pack(">IIBBBBB", 800, 450, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress((b"\0" + row) * 450))
        + chunk(b"IEND", b"")
    )


class ImageDiagnostic(unittest.TestCase):
    def test_filter_vectors(self):
        # A two-pixel RGB row repeated vertically. All five
        # filters encode the same row differently, including byte wraparound.
        rgb = bytes([250, 40, 5, 10, 40, 255])
        rows = (
            b"\0"
            + rgb
            + bytes([1, 250, 40, 5, 16, 0, 250])
            + bytes([2, 0, 0, 0, 0, 0, 0])
            + bytes([3, 125, 20, 3, 136, 0, 125])
            + bytes([4, 0, 0, 0, 0, 0, 0])
        )
        self.assertEqual(list(_rgb_rows(rows, 7)), [rgb] * 5)

    def test_archived_profiles(self):
        for name, profile, measurements in (
            ("still.png", PROFILE, (61, 199, 165)),
            ("detail-still.png", "room-detail-v1", (60, 199, 162)),
        ):
            with self.subTest(profile=profile):
                result = image_check((ARCHIVE / name).read_bytes(), profile)
                low, high, levels = measurements
                self.assertEqual(
                    result,
                    dict(
                        status="PASS",
                        reason="PIXEL_VARIATION",
                        p05=low,
                        p95=high,
                        levels=levels,
                    ),
                )

    def test_degenerate(self):
        for row, reason in (
            (b"\xff" * 2400, "LOW_CONTRAST"),
            (b"\0\xff\x80" * 800, "LOW_CONTRAST"),
            (bytes(2397) + b"\xff" * 3, "LOW_CONTRAST"),
            (b"\x80" * 1200 + b"\x81" * 1200, "LOW_CONTRAST"),
            (bytes(1200) + b"\xff" * 1200, "TOO_FEW_LEVELS"),
        ):
            with self.subTest(reason=reason):
                result = image_check(frame(row), PROFILE)
                self.assertEqual((result["status"], result["reason"]), ("FAIL", reason))

    def test_invalid(self):
        png = frame(bytes(2400))
        for data, profile in (
            (png[:-5], PROFILE),
            (png, "room-detail-v1"),
            (png, "unknown"),
        ):
            self.assertEqual(
                image_check(data, profile),
                dict(
                    status="FAIL", reason="INVALID_PNG", p05=None, p95=None, levels=None
                ),
            )

    def test_worker_hashes_blank(self):
        capture = json.loads((ARCHIVE / "capture.json").read_bytes())
        report = json.loads((ARCHIVE / "report.json").read_bytes())
        scene = json.loads((HERE.parent / "importer/expected.json").read_bytes())
        accent = next(obj for obj in scene["objects"] if obj["id"] == "Accent")
        accent["color"] = report["lineage"]["operation"]["color"]
        blank = frame(bytes(2400))
        capture["png"] = sha256(blank).hexdigest()
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "still.png").write_bytes(blank)
            (folder / "job.txt").write_text(capture["job"])
            (folder / "scene.json").write_text(
                json.dumps(scene, sort_keys=True, separators=(",", ":"))
            )
            (folder / "capture.json").write_text(json.dumps(capture))
            subprocess.run(
                [sys.executable, "-IS", HERE / "verify.py"], cwd=folder, check=True
            )
            checks = json.loads((folder / "checks.json").read_bytes())
        self.assertEqual(
            checks.pop("image"),
            dict(status="FAIL", reason="LOW_CONTRAST", p05=0, p95=0, levels=1),
        )
        self.assertEqual(
            checks,
            dict(geometry=True, camera=True, appearance=True, png=capture["png"]),
        )
