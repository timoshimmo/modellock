"""Fresh local diagnostic verification, real stage and worker interruption. No release path."""

from hashlib import sha256
import json
from pathlib import Path
import secrets
import os
import select
import subprocess
import sys
import tempfile
import time
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from compare import capture, HERE, LAB


def key(data):
    return sha256(data).hexdigest()


def encoded(obj):
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def verify_worker():
    private = Ed25519PrivateKey.generate()
    print(private.public_key().public_bytes_raw().hex(), flush=True)
    nonce = input()
    report = capture()
    if key(Path("stage.png").read_bytes()) != report["inputs"]["plate"]:
        raise ValueError("staged plate changed")
    body = dict(
        nonce=nonce,
        report=key(encoded(report)),
        plate=report["inputs"]["plate"],
        delivery="BLOCKED",
    )
    print(
        json.dumps(dict(body=body, signature=private.sign(encoded(body)).hex())),
        flush=True,
    )
    # Wait for the supervisor to close the attempt after the signed statement.
    input()


class Attempt:
    def __init__(self, folder, expected):
        self.stage = folder / "stage.png"
        with self.stage.open("xb") as f:
            f.write((LAB / "render/pair.png").read_bytes())
        self.worker = subprocess.Popen(
            [sys.executable, "-B", str(HERE / "receipt.py"), "worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            cwd=folder,
            text=True,
        )
        self.closed = False
        self.nonce = secrets.token_hex(24)
        self.expected = expected
        self.deadline = time.monotonic() + 20

    def line(self):
        stream = self.worker.stdout
        raw = bytearray()
        while len(raw) < 2048:
            remaining = self.deadline - time.monotonic()
            if remaining <= 0 or not select.select([stream], [], [], remaining)[0]:
                raise TimeoutError("no timely receipt")
            part = os.read(stream.fileno(), 2048 - len(raw))
            if not part:
                raise ValueError("lost worker")
            raw.extend(part)
            if raw.endswith(b"\n"):
                return raw.decode("ascii").strip()
        raise ValueError("oversized receipt")

    def request(self):
        self.pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(self.line()))
        self.worker.stdin.write(self.nonce + "\n")
        self.worker.stdin.flush()
        return json.loads(self.line())

    def consume(self, reply):
        if self.closed:
            return "BLOCKED"
        self.closed = True
        try:
            if type(reply) is not dict or set(reply) != {"body", "signature"}:
                return "BLOCKED"
            body = reply["body"]
            self.pub.verify(bytes.fromhex(reply["signature"]), encoded(body))
            if (
                body
                == dict(
                    nonce=self.nonce,
                    report=key(encoded(self.expected)),
                    plate=key(self.stage.read_bytes()),
                    delivery="BLOCKED",
                )
                and body["plate"] == self.expected["inputs"]["plate"]
                and self.worker.poll() is None
                and time.monotonic() < self.deadline
            ):
                return "DIAGNOSTIC_ONLY"
        except (InvalidSignature, TypeError, ValueError, KeyError, OSError):
            pass
        return "BLOCKED"

    def close(self):
        self.closed = True
        if self.worker.poll() is None:
            self.worker.kill()
        self.worker.communicate(timeout=5)


def campaign():
    reference = json.loads((HERE / "evidence.json").read_bytes())
    if reference != capture():
        raise ValueError("unexpected source")
    cases = {}
    for name in (
        "control",
        "interrupted",
        "expired",
        "changed",
        "cross_attempt",
        "lost",
        "tampered",
    ):
        with tempfile.TemporaryDirectory() as folder:
            task = Attempt(Path(folder), reference)
            try:
                reply = task.request()
                if name == "control":
                    prior = reply
                if name == "interrupted":
                    task.worker.kill()
                    task.worker.wait(timeout=5)
                elif name == "expired":
                    # Hold the authentic callback past an explicitly shortened lab deadline.
                    task.deadline = time.monotonic() + 0.01
                    time.sleep(0.02)
                elif name == "changed":
                    task.stage.write_bytes(b"replaced")
                elif name == "cross_attempt":
                    reply = prior
                elif name == "lost":
                    reply = None
                elif name == "tampered":
                    reply["body"]["delivery"] = "PASS"
                cases[name] = task.consume(reply)
                if name == "control":
                    cases["replay"] = task.consume(reply)
            finally:
                task.close()
    if cases["control"] != "DIAGNOSTIC_ONLY" or any(
        v != "BLOCKED" for k, v in cases.items() if k != "control"
    ):
        raise RuntimeError("receipt policy drift")
    return dict(
        cases=cases,
        report=key(encoded(reference)),
        plate=reference["inputs"]["plate"],
        delivery="BLOCKED",
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["worker"]:
        verify_worker()
    else:
        print(json.dumps(campaign(), sort_keys=True, indent=2))
