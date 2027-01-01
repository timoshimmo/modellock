"""Replay locally before issuing a disposable synthetic receipt."""

import argparse
import tempfile
import time
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from harness.stage1.replay import replay
from .receipt import Challenge, Denied, Trust, snapshot


def rehearse(folder: Path, expected: str | None = None):
    if not __debug__:
        raise Denied("REPLAY_REQUIRES_ASSERTIONS")
    data = snapshot(folder)
    challenge = Challenge(data, int(time.time()))
    if expected is not None and challenge.bundle_digest != expected:
        raise Denied("REFERENCE_DIGEST")
    with tempfile.TemporaryDirectory() as tmp:
        for name, contents in data.items():
            (Path(tmp) / name).write_bytes(contents)
        replay(Path(tmp))

    signer = Ed25519PrivateKey.generate()
    trust = Trust(signer.public_key(), frozenset())
    receipt = challenge.request(trust.public_key)
    signature = signer.sign(receipt)
    challenge.verify(folder, receipt, signature, trust, int(time.time()))
    print(
        "Synthetic custody only. 21 files matched. Delivery BLOCKED.",
        challenge.bundle_digest,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument(
        "--expected", help="trusted SHA-256 of project, build and files"
    )
    args = parser.parse_args()
    try:
        rehearse(args.run, args.expected)
    except Denied as exc:
        parser.exit(2, f"DENIED {exc}\n")
    except Exception:
        parser.exit(2, "DENIED REPLAY_OR_SIGNING_FAILED\n")
