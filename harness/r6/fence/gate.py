"""Local one-report protocol using R5 identities and immutable capture scope."""

import json
import os
from pathlib import Path
import secrets
import sqlite3
import sys
import time

from cryptography.exceptions import InvalidSignature

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from harness.r5.publication.service import Service, require, digest, SCOPE  # noqa: E402


def bootstrap(path):
    """Trusted controller only. Never infer permission from an empty database."""
    path.touch(exist_ok=False)
    with sqlite3.connect(path) as db:
        db.execute(
            "CREATE TABLE policy(id INTEGER PRIMARY KEY, epoch TEXT, revoked INTEGER, indexed INTEGER)"
        )
        db.execute("INSERT INTO policy VALUES(1,NULL,0,0)")
    db.close()


class Gate(Service):
    def __init__(self, role):
        super().__init__(role)
        if role == "issuer":
            self.db = sqlite3.connect("file:policy.db?mode=rw", uri=True, timeout=1)

    def configure(self, pins):
        super().configure(pins)
        if self.role == "issuer":
            with self.db:
                self.db.execute(
                    "UPDATE policy SET epoch=? WHERE id=1 AND epoch IS NULL AND revoked=0",
                    (self.epoch,),
                )

    def dispatch(self, action, **args):
        if self.role == "verifier":
            return super().dispatch(action, **args)
        if self.role == "store":
            return self.stage(action, args)
        require(self.role == "issuer")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            epoch, revoked, indexed = self.db.execute(
                "SELECT epoch, revoked, indexed FROM policy WHERE id=1"
            ).fetchone()
            if action == "revoke":
                self.db.execute("UPDATE policy SET revoked=1 WHERE id=1")
                self.pending = None
                return self.sign("quarantine", "STOP")
            if action == "state":
                return dict(
                    revoked=revoked, indexed=indexed, current=epoch == self.epoch
                )
            require(epoch == self.epoch and revoked == 0)
            if action == "open":
                method = args["method"]
                require((method, indexed) in (("record", 0), ("inspect", 1)))
                require(
                    self.check("verifier", "observation", args["proof"])
                    == "MATCHED_CAPTURE"
                )
                self.pending = dict(
                    method=method,
                    nonce=secrets.token_hex(32),
                    expires=time.monotonic_ns() + 15_000_000_000,
                )
                return self.sign("r6.prepare", self.pending)
            pending, self.pending = self.pending, None
            require(action == "finish" and pending is not None)
            require(self.check("store", "r6.attest", args["receipt"]) == pending)
            require(
                self.check("verifier", "observation", args["proof"])
                == "MATCHED_CAPTURE"
            )
            require(time.monotonic_ns() < pending["expires"])
            if pending["method"] == "record":
                require(indexed == 0)
                self.db.execute("UPDATE policy SET indexed=1 WHERE id=1")
                return "INDEXED_PRIVATE"
            require(indexed == 1)
            return "INSPECTED_PRIVATE"

    def stage(self, action, args):
        if action == "stop":
            require(self.check("issuer", "quarantine", args["message"]) == "STOP")
            self.disabled = True
            return "STOPPED"
        require(action == "attest" and not self.disabled)
        request = self.check("issuer", "r6.prepare", args["request"])
        require(time.monotonic_ns() < request["expires"])
        with self.db:
            if request["method"] == "record":
                require(digest(args["report"]) == SCOPE["report"])
                self.db.execute(
                    "INSERT OR IGNORE INTO objects VALUES (?,?)",
                    (self.epoch, args["report"]),
                )
            row = self.db.execute(
                "SELECT payload FROM objects WHERE epoch=?", (self.epoch,)
            ).fetchone()
            require(row and digest(row[0]) == SCOPE["report"])
        return self.sign("r6.attest", request)


if __name__ == "__main__":
    os.umask(0o077)
    worker = Gate(sys.argv[1])
    print(json.dumps(worker.public), flush=True)
    worker.configure(json.loads(input()))
    for line in sys.stdin:
        try:
            response = worker.dispatch(**json.loads(line))
        except (
            InvalidSignature,
            KeyError,
            TypeError,
            ValueError,
            AttributeError,
            sqlite3.Error,
        ):
            response = "BLOCKED"
        print(json.dumps(response), flush=True)
