"""Fixed local adapters, no caller-provided paths or executable settings."""

import hashlib
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import os
import signal
import stat
import time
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


def execute(script: Path, folder: Path, cancelled=None):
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
        supervise(cmd, folder, env, 360 if script == RENDER else 45, cancelled)
    except OSError as exc:
        raise Denied(
            "VERIFIER_UNAVAILABLE" if script == VERIFY else "WORKER_CRASH"
        ) from exc


def supervise(cmd, folder, env, timeout, cancelled):
    deadline = time.monotonic() + timeout
    with subprocess.Popen(
        cmd,
        cwd=folder,
        env=env,
        start_new_session=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ) as child:
        try:
            # Keep the group leader unreaped until cleanup so its PID cannot
            # be recycled between observing exit and signalling the group.
            while not os.waitid(
                os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT
            ):
                need(not cancelled or not cancelled(), "STALE_ATTEMPT")
                left = deadline - time.monotonic()
                need(left > 0, "WORKER_TIMEOUT")
                time.sleep(min(0.1, left))
        finally:
            # A worker may exit successfully while a same-group helper is live.
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait()
        need(
            child.returncode == 0,
            "WORKER_CRASH" if child.returncode < 0 else "WORKER_BLOCKED",
        )


def output(path: Path, limit: int, code="INVALID_OUTPUT") -> bytes:
    """Open once, never follow a final link or block on a pipe. Bound the read
    independently of the worker's write limit. The private parent is trusted.
    """
    try:
        with os.fdopen(
            os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb"
        ) as stream:
            info = os.fstat(stream.fileno())
            need(
                stat.S_ISREG(info.st_mode)
                and info.st_nlink == 1
                and 0 < info.st_size <= limit,
                code,
            )
            data = stream.read(limit + 1)
            after = os.fstat(stream.fileno())
            need(
                len(data) == info.st_size == after.st_size
                and after.st_nlink == 1
                and info.st_ctime_ns == after.st_ctime_ns,
                code,
            )
            return data
    except OSError as exc:
        raise Denied(code) from exc


def output_json(path, limit, code):
    from .render.verify import unique

    try:
        record = json.loads(output(path, limit, code), object_pairs_hook=unique)
        need(type(record) is dict, code)
        encode(record)  # reject NaN and Infinity
        return record
    except (ValueError, RecursionError) as exc:
        raise Denied(code) from exc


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
        need(output(folder / "source.fbx", len(source)) == source, "SOURCE_CHANGED")
        scene = output_json(folder / "scene.json", 256 * 1024, "SCENE_DRIFT")
        need(digest(scene) == pins()["scene"], "SCENE_DRIFT")
        from .inventory import fact_bytes

        facts = folder / "facts.json"
        need(
            output(facts, 64 * 1024, "IMPORT_FACTS_INVALID") == fact_bytes(),
            "IMPORT_FACTS_INVALID",
        )
        return scene


def still(
    scene: dict, profile=PROFILE, stage=None, cancelled=None
) -> tuple[bytes, bytes, dict]:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        request = encode(scene)
        (folder / "scene.json").write_bytes(request)
        (folder / "profile.txt").write_text(profile)
        binding = stage("RENDERING") if stage else None
        if binding:
            (folder / "job.txt").write_text(binding)
        execute(RENDER, folder, cancelled)
        if stage:
            stage("VERIFYING")
        png = output(folder / "still.png", 4 * 1024 * 1024)
        capture = output(folder / "capture.json", 256 * 1024)
        need(
            output(folder / "scene.json", len(request)) == request
            and output(folder / "profile.txt", 64) == profile.encode()
            and (not binding or output(folder / "job.txt", 64) == binding.encode())
            and not os.path.lexists(folder / "checks.json"),
            "INVALID_OUTPUT",
        )
        with tempfile.TemporaryDirectory() as verification:
            clean = Path(verification)
            for name, data in (
                ("scene.json", request),
                ("still.png", png),
                ("capture.json", capture),
            ):
                (clean / name).write_bytes(data)
            (clean / "profile.txt").write_text(profile)
            if binding:
                (clean / "job.txt").write_text(binding)
            need(VERIFY.is_file(), "VERIFIER_UNAVAILABLE")
            try:
                execute(VERIFY, clean, cancelled)
            except Denied as exc:
                if str(exc) == "WORKER_BLOCKED":
                    raise Denied("VERIFICATION_BLOCKED") from exc
                raise
            checks = output_json(clean / "checks.json", 4096, "VERIFICATION_BLOCKED")
            image = checks.pop("image", None)
            need(type(image) is dict, "VERIFICATION_BLOCKED")
            if image.get("reason") == "INVALID_PNG":
                raise VerificationDenied(dict(unavailable("INVALID_PNG"), image=image))
            from .render.verify import reference

            independent = validate_checks(
                png, checks, profile, reference(scene, profile)
            )
            need(encode(independent["image"]) == encode(image), "VERIFICATION_BLOCKED")
            return png, capture, checks


@lru_cache(maxsize=2)
def image_diagnostic(png: bytes, profile: str, expected: str | None) -> bytes:
    # Immutable keys and values. A different raster requires a new decode.
    from .render.verify import image_check

    return encode(image_check(png, profile, expected))


class VerificationDenied(Denied):
    def __init__(self, diagnostics):
        super().__init__("VERIFICATION_BLOCKED")
        self.diagnostics = diagnostics


def unavailable(reason):
    return dict(
        geometry="NOT_RUN",
        camera="NOT_RUN",
        appearance="NOT_RUN",
        image=dict(status="NOT_RUN", reason=reason),
    )


def validate_checks(
    png: bytes, checks: dict, profile: str | None = None, expected: str | None = None
):
    if profile is None:
        # Standalone callers have no job. Require a known diagnostic raster.
        from .render.verify import PROFILES

        dimensions = (
            int.from_bytes(png[16:20], "big"),
            int.from_bytes(png[20:24], "big"),
        )
        profile = next(
            (
                key
                for key, value in PROFILES.items()
                if tuple(value["resolution"][:2]) == dimensions
            ),
            None,
        )
        need(profile is not None, "VERIFICATION_BLOCKED")
    image = json.loads(image_diagnostic(png, profile, expected))
    need(
        checks.get("png") == sha(png)
        and set(checks) == {"png", "geometry", "camera", "appearance"},
        "VERIFICATION_BLOCKED",
    )
    need(
        isinstance(image, dict) and image.get("status") in ("PASS", "FAIL"),
        "VERIFICATION_BLOCKED",
    )
    diagnostics = {
        axis: (
            "PASS"
            if checks[axis] is True
            else "FAIL"
            if checks[axis] is False
            else "NOT_RUN"
        )
        for axis in ("geometry", "camera", "appearance")
    }
    if set(diagnostics.values()) != {"PASS"} or image["status"] != "PASS":
        raise VerificationDenied(dict(diagnostics, image=image))
    return dict(diagnostics, image=image)
