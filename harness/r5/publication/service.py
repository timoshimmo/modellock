"""Single-scope private report trial. All transport is local, framed JSON."""

import hashlib
import json
import os
import secrets
import sqlite3
import sys
import time

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

SCOPE = dict(
    project="r5-lab",
    revision="R07-IFC/FX01/B",
    source="905789681fe52d91a4c874254d26b798c25c07d6f2752de4470eec35487fd67f",
    report="e4e3e1711426d31890069afe1e1ed4da26db36841e04d0a5767f4eecf095b8d5",
    policy="r5/private-diagnostic-only/v1",
)
ROLES = {"issuer", "verifier", "store"}


def encode(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def require(condition):
    if not condition:
        raise ValueError("blocked")


class Service:
    def __init__(self, role, database="objects.db"):
        self.role = role
        self.key = Ed25519PrivateKey.generate()
        self.public = self.key.public_key().public_bytes_raw().hex()
        self.disabled = False
        self.pending = None
        if role == "store":
            self.db = sqlite3.connect(database)
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS objects(epoch TEXT PRIMARY KEY, payload TEXT NOT NULL)"
            )

    def configure(self, pins):
        require(
            set(pins) == ROLES
            and pins[self.role] == self.public
            and len(set(pins.values())) == 3
        )
        self.keys = {
            r: Ed25519PublicKey.from_public_bytes(bytes.fromhex(v))
            for r, v in pins.items()
        }
        self.epoch = hashlib.sha256(encode(pins)).hexdigest()

    def sign(self, kind, data):
        body = dict(epoch=self.epoch, scope=SCOPE, kind=kind, data=data)
        return dict(body=body, signature=self.key.sign(encode(body)).hex())

    def check(self, role, kind, envelope):
        body = envelope["body"]
        self.keys[role].verify(bytes.fromhex(envelope["signature"]), encode(body))
        require(
            body == dict(epoch=self.epoch, scope=SCOPE, kind=kind, data=body["data"])
        )
        return body["data"]

    def dispatch(self, action, **args):
        if self.role == "verifier" and action == "verify":
            report = args["report"]
            require(
                digest(args["source"]) == SCOPE["source"]
                and digest(report) == SCOPE["report"]
            )
            observation = json.loads(report)
            require(
                observation["native_ids_match"] is True
                and observation["validation_statements"] == 0
            )
            require(
                len(observation["objects"]) == 2
                and all(
                    o["oriented_triangles_equal"] is True
                    for o in observation["objects"]
                )
            )
            return self.sign("observation", "MATCHED_CAPTURE")
        if self.role == "issuer":
            if action == "revoke":
                self.disabled = True
                return self.sign("fence", "REVOKED")
            if action == "confirm":
                require(
                    self.disabled
                    and self.check("store", "ack", args["ack"]) == "FENCED"
                )
                return "FENCED"
            if action == "approve":
                require(not self.disabled)
                challenge = self.check("store", "challenge", args["challenge"])
                require(
                    self.check("verifier", "observation", args["proof"])
                    == "MATCHED_CAPTURE"
                )
                return self.sign("permission", challenge)
        if self.role == "store":
            return self.store(action, args)
        raise ValueError()

    def store(self, action, args):
        if action == "count":
            return self.db.execute("SELECT count(*) FROM objects").fetchone()[0]
        if action == "fence":
            require(self.check("issuer", "fence", args["message"]) == "REVOKED")
            self.disabled = True
            self.pending = None
            return self.sign("ack", "FENCED")
        require(not self.disabled)
        if action == "challenge":
            require(args["method"] in ("put", "inspect"))
            self.pending = dict(
                method=args["method"],
                nonce=secrets.token_hex(32),
                deadline=time.monotonic_ns() + 15_000_000_000,
            )
            return self.sign("challenge", self.pending)
        # Every completion attempt consumes the nonce, including missing replies.
        challenge, self.pending = self.pending, None
        require(
            action == "complete"
            and challenge is not None
            and time.monotonic_ns() < challenge["deadline"]
        )
        require(self.check("issuer", "permission", args["permission"]) == challenge)
        require(
            self.check("verifier", "observation", args["proof"]) == "MATCHED_CAPTURE"
        )
        with self.db:
            if challenge["method"] == "put":
                report = args["report"]
                require(digest(report) == SCOPE["report"])
                changed = self.db.execute(
                    "INSERT OR IGNORE INTO objects VALUES (?,?)", (self.epoch, report)
                ).rowcount
                require(changed == 1)
                return "STORED_PRIVATE"
            row = self.db.execute(
                "SELECT payload FROM objects WHERE epoch=?", (self.epoch,)
            ).fetchone()
            require(row and digest(row[0]) == SCOPE["report"])
            return "INSPECTED_PRIVATE"


def main():
    os.umask(0o077)
    service = Service(sys.argv[1])
    print(json.dumps(service.public), flush=True)
    service.configure(json.loads(input()))
    for line in sys.stdin:
        try:
            result = service.dispatch(**json.loads(line))
        except (
            KeyError,
            TypeError,
            ValueError,
            AttributeError,
            InvalidSignature,
            sqlite3.Error,
        ):
            result = "BLOCKED"
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
