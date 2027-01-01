"""Single-host verifier for synthetic Stage 1 receipts. No release authority."""

from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
import re
import secrets
import sqlite3
from typing import Callable

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from harness.stage1.r3.custody.receipt import (
    Denied,
    TTL,
    canonical,
    describe,
    digest,
    snapshot,
)


def fingerprint(value):
    if type(value) is not str or not re.fullmatch("[a-f0-9]{64}", value):
        raise Denied("INVALID_DIGEST")
    return value


def key_id(key):
    if not isinstance(key, Ed25519PublicKey):
        raise Denied("TRUST_REQUIRED")
    return digest(key.public_bytes_raw())


def request(pin, nonce, issued, signer):
    return canonical(
        dict(
            schema="modellock-synthetic-custody/2",
            audience="stage1-local-review",
            scope="atrium01-synthetic-only",
            delivery="BLOCKED",
            bundle=pin,
            challenge=nonce,
            issued=issued,
            expires=issued + TTL,
            key=signer,
        )
    )


def observe(db, clock):
    """Sample the verifier clock under the write lock, retaining even expiry times."""
    now = clock()
    if type(now) is not int or not 0 <= now < 2**63 - TTL:
        raise Denied("INVALID_TIME")
    changed = db.execute(
        "UPDATE clock SET latest=? WHERE id=1 AND latest<=?", (now, now)
    )
    if changed.rowcount != 1:
        raise Denied("CLOCK_ROLLBACK")
    return now


@dataclass(frozen=True)
class Ledger:
    path: Path
    folder: Path
    pin: str
    key: Ed25519PublicKey
    clock: Callable[[], int]

    @contextmanager
    def transaction(self, create=False):
        uri = self.path.absolute().as_uri() + ("?mode=rwc" if create else "?mode=rw")
        try:
            with closing(sqlite3.connect(uri, uri=True)) as db, db:
                db.execute("PRAGMA synchronous=FULL")
                db.execute("BEGIN IMMEDIATE")
                yield db
        except sqlite3.Error as exc:
            raise Denied("STORAGE") from exc

    def initialize(self):
        # Reinitialization must never erase a previous use or revocation.
        with self.transaction(create=True) as db:
            db.execute(
                "CREATE TABLE clock(id INTEGER PRIMARY KEY CHECK(id=1),"
                " latest INTEGER NOT NULL) STRICT"
            )
            db.execute("INSERT INTO clock VALUES (1,0)")
            db.execute(
                "CREATE TABLE revoked(kind TEXT, target TEXT,"
                " PRIMARY KEY(kind,target)) STRICT"
            )
            db.execute(
                "CREATE TABLE issued(nonce TEXT PRIMARY KEY, issued INTEGER NOT NULL,"
                " receipt TEXT NOT NULL, used INTEGER NOT NULL CHECK(used IN (0,1))) STRICT"
            )

    def revoke(self, kind, target):
        if kind not in ("key", "receipt"):
            raise Denied("INVALID_KIND")
        with self.transaction() as db:
            db.execute(
                "INSERT INTO revoked VALUES (?,?) ON CONFLICT DO NOTHING",
                (kind, fingerprint(target)),
            )

    def check_bundle(self):
        if fingerprint(self.pin) != digest(canonical(describe(snapshot(self.folder)))):
            raise Denied("REFERENCE_DIGEST")

    def issue(self):
        self.check_bundle()
        signer = key_id(self.key)
        nonce = secrets.token_hex(32)
        with self.transaction() as db:
            if db.execute(
                "SELECT 1 FROM revoked WHERE kind='key' AND target=?", (signer,)
            ).fetchone():
                raise Denied("REVOKED")
            issued = observe(db, self.clock)
            body = request(self.pin, nonce, issued, signer)
            db.execute(
                "INSERT INTO issued VALUES (?,?,?,0)", (nonce, issued, digest(body))
            )
        return nonce, body

    def verify(self, nonce, body, signature):
        """The verifier supplies the nonce separately from the untrusted response."""
        with self.transaction() as db:
            row = db.execute(
                "SELECT issued,receipt,used FROM issued WHERE nonce=?",
                (fingerprint(nonce),),
            ).fetchone()
            if not row:
                raise Denied("UNKNOWN_CHALLENGE")
            issued, expected, used = row
            if used:
                raise Denied("REPLAY")
            db.execute("UPDATE issued SET used=1 WHERE nonce=?", (nonce,))
            failure = None
            try:
                signer = key_id(self.key)
                if db.execute(
                    "SELECT 1 FROM revoked WHERE (kind='key' AND target=?)"
                    " OR (kind='receipt' AND target=?)",
                    (signer, expected),
                ).fetchone():
                    raise Denied("REVOKED")
                if (
                    type(body) is not bytes
                    or type(signature) is not bytes
                    or len(signature) != 64
                    or body != request(self.pin, nonce, issued, signer)
                    or digest(body) != expected
                ):
                    raise Denied("CONTEXT_MISMATCH")
                try:
                    self.key.verify(signature, body)
                except InvalidSignature as exc:
                    raise Denied("BAD_SIGNATURE") from exc
                self.check_bundle()
            except Denied as exc:
                failure = exc
            try:
                now = observe(db, self.clock)
                if not issued <= now < issued + TTL:
                    raise Denied("EXPIRED")
            except Denied as exc:
                failure = exc
        # Commit consumption and high-water mark before reporting either result.
        if failure:
            raise failure
