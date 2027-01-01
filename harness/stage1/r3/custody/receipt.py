"""One-use detached receipts for the synthetic Stage 1 bundle only."""

import json
from io import BytesIO
from PIL import Image
from prototype.render.verify import unique
import re
import secrets
import stat
import os
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from threading import Lock

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from harness.stage1.exit.lineage import WORKERS

APP = Path(__file__).resolve().parents[4] / "prototype"
FILES = frozenset(
    """
approval.png audit.json audit.png baseline.json blocked.png capture.json
detail-capture.json detail-report.json detail-still.png detail.png facts.json
history.json laptop.png manifest.json phone-render.png phone.png report.json
rollback.png running.png saved.png still.png
""".split()
)
SCRIPTS = {**WORKERS, "inventory": "inventory.py", "provenance": "provenance.py"}
REFERENCES = (
    *SCRIPTS.values(),
    "importer/room.fbx",
    "importer/expected.json",
    "importer/pins.json",
    "importer/facts.json",
    "render/raster.json",
    "server.py",
    "web/index.html",
)
TTL = 60


class Denied(Exception):
    """Local rehearsal failed. No approval or release side effects."""


def canonical(value) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def snapshot(folder: Path) -> dict[str, bytes]:
    try:
        if folder.is_symlink() or {p.name for p in folder.iterdir()} != FILES:
            raise Denied("FILE_SET")
        data = {}
        for name in sorted(FILES):
            path = folder / name
            if path.is_symlink():
                raise Denied("FILE_TYPE_OR_SIZE")
            with os.fdopen(
                os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb"
            ) as source:
                info = os.fstat(source.fileno())
                limit = 8 * 1024**2
                if (
                    not stat.S_ISREG(info.st_mode)
                    or info.st_nlink != 1
                    or not 0 < info.st_size <= limit
                ):
                    raise Denied("FILE_TYPE_OR_SIZE")
                data[name] = source.read(limit + 1)
                if (
                    len(data[name]) != info.st_size
                    or os.fstat(source.fileno()).st_ctime_ns != info.st_ctime_ns
                ):
                    raise Denied("BUNDLE_CHANGED")
        return data
    except OSError as exc:
        raise Denied("READ_FAILED") from exc


def describe(data: dict[str, bytes]) -> dict:
    if data.keys() != FILES:
        raise Denied("FILE_SET")
    try:
        refs = {name: digest((APP / name).read_bytes()) for name in REFERENCES}
        workers = {key: refs[name] for key, name in SCRIPTS.items()}
        files = {name: digest(value) for name, value in data.items()}
        project = None
        for prefix in ("", "detail-"):
            report = json.loads(data[prefix + "report.json"])
            path = report["lineage"]
            if (
                path["workers"] != workers
                or path["source"] != refs["importer/room.fbx"]
                or path["facts"] != refs["importer/facts.json"]
                or path["delivery"] != "BLOCKED"
                or path["missing"] != []
                or not re.fullmatch(r"[a-f0-9]{32}", path["project"])
                or project not in (None, path["project"])
                or report["png"] != files[prefix + "still.png"]
                or report["capture"] != files[prefix + "capture.json"]
                or any(
                    path[k] != files[k + ".json"]
                    for k in ("baseline", "audit", "manifest", "facts")
                )
            ):
                raise Denied("REFERENCE_MISMATCH")
            project = path["project"]
        return dict(project=project, build=refs, files=files)
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        raise Denied("REFERENCE_INVALID") from exc


@dataclass(frozen=True)
class Trust:
    public_key: Ed25519PublicKey
    revoked: frozenset[str]  # SHA-256 of raw public key or canonical receipt


def validate_contents(data):
    """Validate the initial synthetic snapshot before a signer sees any request."""
    try:
        for name, raw in data.items():
            if name.endswith(".json"):
                value = json.loads(raw, object_pairs_hook=unique)
                canonical(value)
                continue
            if name.endswith("still.png"):
                continue  # render verification and capture binding are part of replay
            with Image.open(BytesIO(raw), formats=["PNG"]) as image:
                phone = name in ("phone.png", "phone-render.png", "rollback.png")
                if (
                    image.width != (390 if phone else 1440)
                    or not 1 <= image.height <= 12000
                    or image.mode != "RGB"
                    or image.is_animated
                ):
                    raise Denied("INVALID_CONTENT")
                image.verify()
            with Image.open(BytesIO(raw), formats=["PNG"]) as image:
                image.load()
    except (
        Image.DecompressionBombError,
        OSError,
        SyntaxError,
        ValueError,
        RecursionError,
    ) as exc:
        raise Denied("INVALID_CONTENT") from exc


class Challenge:
    """A local verifier fixes the expected bytes, time and audience before signing."""

    def __init__(self, data: dict[str, bytes], issued: int):
        if type(issued) is not int or issued < 0:
            raise Denied("INVALID_TIME")
        self._expected = describe(data)
        validate_contents(data)
        self._issued = issued
        self._nonce = secrets.token_hex(32)
        self._lock = Lock()
        self._used = False

    @property
    def bundle_digest(self) -> str:
        return digest(canonical(self._expected))

    def request(self, public_key: Ed25519PublicKey) -> bytes:
        return canonical(
            dict(
                schema="modellock-synthetic-custody/1",
                audience="stage1-local-review",
                scope="atrium01-synthetic-only",
                delivery="BLOCKED",
                challenge=self._nonce,
                key=digest(public_key.public_bytes_raw()),
                issued=self._issued,
                expires=self._issued + TTL,
                **self._expected,
            )
        )

    def verify(
        self, folder: Path, receipt: bytes, signature: bytes, trust: Trust, now: int
    ):
        with self._lock:
            if self._used:
                raise Denied("REPLAY")
            # Even a failed attempt retires this challenge, including after clock rollback.
            self._used = True
        if type(now) is not int or not self._issued <= now < self._issued + TTL:
            raise Denied("INVALID_TIME")
        if (
            type(trust) is not Trust
            or not isinstance(trust.public_key, Ed25519PublicKey)
            or type(trust.revoked) is not frozenset
            or any(
                type(item) is not str or not re.fullmatch(r"[a-f0-9]{64}", item)
                for item in trust.revoked
            )
        ):
            raise Denied("TRUST_REQUIRED")
        if (
            type(receipt) is not bytes
            or type(signature) is not bytes
            or len(signature) != 64
        ):
            raise Denied("RECEIPT_INVALID")
        key = trust.public_key
        if (
            digest(key.public_bytes_raw()) in trust.revoked
            or digest(receipt) in trust.revoked
        ):
            raise Denied("REVOKED")
        try:
            key.verify(signature, receipt)
        except InvalidSignature as exc:
            raise Denied("BAD_SIGNATURE") from exc
        # Byte equality also denies duplicate keys, alternate encodings and extra claims.
        if receipt != self.request(key):
            raise Denied("CONTEXT_MISMATCH")
        if describe(snapshot(folder)) != self._expected:
            raise Denied("BUNDLE_CHANGED")
