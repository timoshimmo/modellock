"""VER-FR-008/009 local custody controls with ephemeral test keys."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from .receipt import Challenge, Denied, Trust, TTL, canonical, digest, snapshot

RUN = Path(os.getenv("ML_CUSTODY_RUN", Path(__file__).resolve().parents[1] / "run"))
NOW = 1000


class Custody(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = snapshot(RUN)

    def setUp(self):
        self.signer = Ed25519PrivateKey.generate()
        self.key = self.signer.public_key()
        self.trust = Trust(self.key, frozenset())

    def issue(self):
        self.challenge = Challenge(self.data, NOW)
        self.payload = self.challenge.request(self.key)
        self.signature = self.signer.sign(self.payload)

    def verify(self, folder=RUN, now=NOW):
        self.challenge.verify(folder, self.payload, self.signature, self.trust, now)

    def test_one_use(self):
        self.issue()
        self.assertEqual(len(json.loads(self.payload)["files"]), 21)
        self.verify(now=NOW + TTL - 1)
        with self.assertRaisesRegex(Denied, "REPLAY"):
            self.verify()
        self.challenge = Challenge(self.data, NOW)
        with self.assertRaisesRegex(Denied, "CONTEXT_MISMATCH"):
            self.verify()

    def test_concurrent_use(self):
        self.issue()
        with ThreadPoolExecutor(2) as pool:
            results = [pool.submit(self.verify) for _ in range(2)]
        self.assertCountEqual([str(f.exception()) for f in results], ["None", "REPLAY"])

    def test_expiry_and_rollback(self):
        for time in (NOW - 1, NOW + TTL, True, float("nan")):
            self.issue()
            with self.assertRaisesRegex(Denied, "INVALID_TIME"):
                self.verify(now=time)
            with self.assertRaisesRegex(Denied, "REPLAY"):
                self.verify()

    def test_revocation(self):
        for target in ("key", "receipt"):
            self.issue()
            revoked = digest(
                self.payload if target == "receipt" else self.key.public_bytes_raw()
            )
            self.trust = Trust(self.key, frozenset([revoked]))
            with self.assertRaisesRegex(Denied, "REVOKED"):
                self.verify()

    def test_malformed_revocations(self):
        self.issue()
        self.trust = Trust(self.key, frozenset(["invalid"]))
        with self.assertRaisesRegex(Denied, "TRUST_REQUIRED"):
            self.verify()

    def test_untrusted_and_missing(self):
        self.issue()
        self.signature = Ed25519PrivateKey.generate().sign(self.payload)
        with self.assertRaisesRegex(Denied, "BAD_SIGNATURE"):
            self.verify()
        self.issue()
        self.payload += b" "
        with self.assertRaisesRegex(Denied, "BAD_SIGNATURE"):
            self.verify()
        for field in ("payload", "signature", "trust"):
            self.issue()
            setattr(self, field, None)
            with self.assertRaises(Denied):
                self.verify()

    def test_signed_substitutions(self):
        for field, value in dict(
            project="other",
            audience="external",
            scope="production",
            issued=True,
            expires=NOW + TTL + 1,
            delivery="GRANTED",
            build={},
            files={},
            extra="unsupported",
        ).items():
            with self.subTest(field=field):
                self.issue()
                self.payload = canonical({**json.loads(self.payload), field: value})
                self.signature = self.signer.sign(self.payload)
                with self.assertRaisesRegex(Denied, "CONTEXT_MISMATCH"):
                    self.verify()
        self.issue()
        self.payload = b'{"delivery":"GRANTED",' + self.payload[1:]
        self.signature = self.signer.sign(self.payload)
        with self.assertRaisesRegex(Denied, "CONTEXT_MISMATCH"):
            self.verify()

    def test_initial_contents(self):
        key = b'"action":'
        duplicate = self.data["history.json"].replace(
            key, b'"action":"untrusted",' + key, 1
        )
        for name, raw in (
            ("history.json", duplicate),
            ("phone.png", self.data["laptop.png"]),
            ("approval.png", b"invalid"),
            ("saved.png", self.data["saved.png"][:80]),
        ):
            with (
                self.subTest(name=name),
                self.assertRaisesRegex(Denied, "INVALID_CONTENT"),
            ):
                Challenge({**self.data, name: raw}, NOW)

    def test_worker_drift(self):
        report = json.loads(self.data["detail-report.json"])
        report["lineage"]["workers"]["executor"] = "0" * 64
        with self.assertRaisesRegex(Denied, "REFERENCE_MISMATCH"):
            Challenge({**self.data, "detail-report.json": canonical(report)}, NOW)

    def test_returned_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = shutil.copytree(RUN, Path(tmp) / "run")

            def deny(code):
                self.issue()
                with self.assertRaisesRegex(Denied, code):
                    self.verify(copy)

            (copy / "phone.png").write_bytes(self.data["laptop.png"])
            deny("BUNDLE_CHANGED")
            (copy / "still.png").write_bytes(self.data["detail-still.png"])
            deny("REFERENCE_MISMATCH")
            report = copy / "report.json"
            report.rename(Path(tmp) / "moved")
            deny("FILE_SET")
            report.symlink_to(Path(tmp) / "moved")
            deny("FILE_TYPE_OR_SIZE")
            (copy / "extra").touch()
            deny("FILE_SET")
