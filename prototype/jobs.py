"""Fixed local adapters, no caller-provided paths or executable settings."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any

ROOT = Path(__file__).resolve().parent
LAB = ROOT.parent / "harness"
IMPORT = ROOT / "importer/worker.py"
RENDER = ROOT / "render/worker.py"
VERIFY = ROOT / "render/verify.py"
SAMPLE = ROOT / "importer/room.fbx"
BLOCKED = "9260afd610040c392079aa444557b338facde14b2715b06f2a08a4ca41af39a4"
BLENDER = Path("/usr/bin/blender")
PROFILE = "room-cpu-v1"


class Denied(Exception):
    """Stable denial code, safe to show locally."""


def need(condition: bool, code: str = "INTEGRITY_FAILURE"):
    if not condition:
        raise Denied(code)


def encode(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest(value: Any) -> str:
    return sha(encode(value))


def pins():
    return json.loads((ROOT / "importer/pins.json").read_bytes())


def execute(script: Path, folder: Path):
    limit = LAB / ("lab09/limit.py" if script == RENDER else "lab06/worker.py")
    cmd = [sys.executable, "-IS", str(limit)]
    if script == VERIFY:
        cmd.extend([sys.executable, "-IS", str(script)])
    else:
        cmd.extend(
            [
                str(BLENDER),
                "-b",
                "--factory-startup",
                "--disable-autoexec",
                "-t",
                "2",
                "--python-exit-code",
                "1",
                "-P",
                str(script),
            ]
        )
    env = dict(
        PATH="/usr/bin:/bin",
        HOME=str(folder),
        TMPDIR=str(folder),
        LC_ALL="C.UTF-8",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
    )
    try:
        subprocess.run(
            cmd,
            cwd=folder,
            env=env,
            timeout=180 if script == RENDER else 45,
            check=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise Denied("WORKER_BLOCKED") from exc


def import_room(source: bytes) -> dict:
    need(
        sha(source) == pins()["source"]
        and source.startswith(b"Kaydara FBX Binary  \x00\x1a\x00"),
        "UNSUPPORTED_FIXTURE",
    )
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "source.fbx").write_bytes(source)
        execute(IMPORT, folder)
        scene = json.loads((folder / "scene.json").read_bytes())
        need(digest(scene) == pins()["scene"], "SCENE_DRIFT")
        return scene


def still(scene: dict) -> tuple[bytes, bytes, dict]:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        request = encode(scene)
        (folder / "scene.json").write_bytes(request)
        execute(RENDER, folder)
        png = (folder / "still.png").read_bytes()
        capture = (folder / "capture.json").read_bytes()
        need(
            (folder / "scene.json").read_bytes() == request
            and not (folder / "checks.json").exists()
        )
        with tempfile.TemporaryDirectory() as verification:
            clean = Path(verification)
            for name, data in (
                ("scene.json", request),
                ("still.png", png),
                ("capture.json", capture),
            ):
                (clean / name).write_bytes(data)
            execute(VERIFY, clean)
            checks = json.loads((clean / "checks.json").read_bytes())
            validate_checks(png, checks)
            return png, capture, checks


def validate_checks(png: bytes, checks: dict):
    need(
        png.startswith(b"\x89PNG\r\n\x1a\n")
        and encode(checks)
        == encode(dict(geometry=True, camera=True, appearance=True, png=sha(png))),
        "VERIFICATION_BLOCKED",
    )
