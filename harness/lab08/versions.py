"""E05, one admitted synthetic FBX snapshot per local append-only lab ledger.

The trusted harness supplies identity, policy, clock and explicit approval events.
SQL triggers protect against unintended writes, not a privileged database owner.
"""

from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import time


def encode(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(value):
    return sha256(encode(value)).hexdigest()


def bind(snapshot, manifest, files):
    payload = dict(snapshot)
    baseline = payload.pop("baseline")
    if digest([payload, baseline["previous"]]) != baseline["id"]:
        raise ValueError("snapshot digest")
    if manifest["baseline"] != baseline["id"]:
        raise ValueError("manifest baseline")
    source = snapshot["source"]
    if source["format"] != "FBX7400" or source["fixture"] != "FX02":
        raise ValueError("expected FX02 FBX")
    expected = {"model.fbx": source["sha256"]}
    for asset in snapshot["scene"]["assets"]:
        if asset["state"] != "local" or asset["id"] in expected:
            raise ValueError("ambiguous or missing asset")
        expected[asset["id"]] = asset["sha256"]
    actual = {name: sha256(blob).hexdigest() for name, blob in files.items()}
    observed = source["metadata"]["observed"]
    if (
        actual != expected
        or set(files) != {"model.fbx", "texture.png"}
        or actual["model.fbx"] != observed["sha256"]
        or len(files["model.fbx"]) != observed["bytes"]
        or actual["texture.png"] != observed["texture_sha256"]
    ):
        raise ValueError("source package mismatch")
    return {
        "project": snapshot["project"]["id"],
        "baseline": baseline["id"],
        "snapshot": digest(snapshot),
        "manifest": digest(manifest),
        "files": actual,
    }


class Ledger:
    policy = "strict-tint-v1"

    def __init__(self, path, clock=time.time):
        self.path = path
        self.clock = clock

    def connect(self):
        db = sqlite3.connect(self.path)
        db.execute("PRAGMA recursive_triggers=ON")
        return db

    def create(self, snapshot, manifest, files, owner):
        anchor = bind(snapshot, manifest, files)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "CREATE TABLE archive(name TEXT PRIMARY KEY, data BLOB NOT NULL)"
            )
            db.execute(
                "CREATE TABLE approvals(id TEXT PRIMARY KEY, payload BLOB NOT NULL)"
            )
            db.execute("CREATE TABLE revoked(id TEXT PRIMARY KEY REFERENCES approvals)")
            db.execute("""CREATE TABLE history(
                revision INTEGER PRIMARY KEY, parent INTEGER, approval TEXT UNIQUE,
                request TEXT UNIQUE, overlays BLOB NOT NULL)""")
            for table in ("archive", "approvals", "revoked", "history"):
                for op in ("UPDATE", "DELETE"):
                    db.execute(f"""CREATE TRIGGER deny_{table}_{op} BEFORE {op} ON {table}
                                 BEGIN SELECT RAISE(ABORT, 'immutable'); END""")
            rows = {
                **files,
                "snapshot": encode(snapshot),
                "manifest": encode(manifest),
                "context": encode(dict(anchor, owner=owner)),
            }
            db.executemany("INSERT INTO archive VALUES (?,?)", rows.items())
            db.execute("INSERT INTO history VALUES (0,NULL,NULL,NULL,?)", (encode([]),))

    @staticmethod
    def _verified(db):
        blobs = dict(db.execute("SELECT name,data FROM archive"))
        snapshot = json.loads(blobs.pop("snapshot"))
        manifest = json.loads(blobs.pop("manifest"))
        context = json.loads(blobs.pop("context"))
        if context != dict(bind(snapshot, manifest, blobs), owner=context["owner"]):
            raise ValueError("archive inconsistent")
        return snapshot, context

    def inspect(self):
        with closing(self.connect()) as db:
            snapshot, context = self._verified(db)
            rows = db.execute("SELECT * FROM history ORDER BY revision")
            return dict(
                context,
                geometry=digest(snapshot["scene"]),
                history=[
                    dict(
                        revision=r,
                        parent=p,
                        approval=a,
                        request=k,
                        overlays=json.loads(v),
                    )
                    for r, p, a, k, v in rows
                ],
            )

    @staticmethod
    def _operation(db, snapshot, op):
        if set(op) == {"restore"}:
            target = op["restore"]
            if type(target) is not int:
                raise ValueError("revision")
            record = db.execute(
                "SELECT overlays FROM history WHERE revision=?", (target,)
            ).fetchone()
            if record is None:
                raise ValueError("unknown revision")
            return json.loads(record[0])
        if set(op) != {"objectId", "slot", "tint"}:
            raise ValueError("strict scope")
        targets = [o for o in snapshot["scene"]["objects"] if o["id"] == op["objectId"]]
        slot, tint = op["slot"], op["tint"]
        if (
            len(targets) != 1
            or targets[0]["kind"] != "MESH"
            or type(slot) is not int
            or not 0 <= slot < len(targets[0]["materials"])
            or type(tint) is not list
            or len(tint) != 3
            or any(type(c) not in (int, float) or not 0 <= c <= 1 for c in tint)
        ):
            raise ValueError("invalid target or tint")
        prior = json.loads(
            db.execute(
                "SELECT overlays FROM history ORDER BY revision DESC LIMIT 1"
            ).fetchone()[0]
        )
        return [
            o for o in prior if (o["objectId"], o["slot"]) != (op["objectId"], slot)
        ] + [op]

    def _plan(self, db, actor, operation, expires):
        snapshot, ctx = self._verified(db)
        if actor != ctx["owner"]:
            raise PermissionError("owner")
        if type(expires) not in (float, int) or self.clock() >= expires:
            raise ValueError("expired")
        revision, previous = db.execute(
            "SELECT revision,overlays FROM history ORDER BY revision DESC LIMIT 1"
        ).fetchone()
        return dict(
            ctx,
            actor=actor,
            permission="appearance-only",
            policy=self.policy,
            head=revision,
            operation=operation,
            expires=expires,
            version=1,
            before=json.loads(previous),
            after=self._operation(db, snapshot, operation),
        )

    def propose(self, actor, operation, expires):
        with closing(self.connect()) as db:
            db.execute("BEGIN")
            return self._plan(db, actor, operation, expires)

    def _validate(self, db, actor, plan):
        expected = self._plan(db, actor, plan["operation"], plan["expires"])
        if expected["head"] != plan["head"]:
            raise ValueError("stale")
        if encode(expected) != encode(plan):
            raise ValueError("plan mismatch")

    def approve(self, actor, plan):
        payload = encode(plan)
        token = sha256(payload).hexdigest()
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            self._validate(db, actor, json.loads(payload))
            db.execute("INSERT INTO approvals VALUES (?,?)", (token, payload))
        return token

    def revoke(self, actor, token):
        with closing(self.connect()) as db, db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            if actor != self._verified(db)[1]["owner"]:
                raise PermissionError("owner")
            db.execute("INSERT INTO revoked VALUES (?)", (token,))

    def commit(self, actor, plan, token, key, *, interrupt=False):
        if not isinstance(key, str) or not key.strip():
            raise ValueError("request key")
        payload = encode(plan)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if actor != self._verified(db)[1]["owner"]:
                raise PermissionError("owner")
            saved = db.execute(
                "SELECT payload FROM approvals WHERE id=?", (token,)
            ).fetchone()
            if not saved or saved[0] != payload:
                raise ValueError("approval mismatch")
            if db.execute("SELECT 1 FROM revoked WHERE id=?", (token,)).fetchone():
                raise ValueError("revoked")
            retry = db.execute(
                "SELECT revision,approval FROM history WHERE request=?", (key,)
            ).fetchone()
            if retry:
                if retry[1] != token:
                    raise ValueError("conflicting replay")
                return retry[0]
            frozen = json.loads(payload)
            self._validate(db, actor, frozen)
            revision = frozen["head"] + 1
            db.execute(
                "INSERT INTO history VALUES (?,?,?,?,?)",
                (revision, frozen["head"], token, key, encode(frozen["after"])),
            )
            if interrupt:
                raise InterruptedError("simulated interruption before commit")
            return revision


def demo(directory: Path, snapshot: dict, manifest: dict, files: dict[str, bytes]):
    """Synthetic owner and deterministic clock. Return audit plus pre-restore overlays."""
    directory.mkdir(parents=True, exist_ok=True)
    ledger = Ledger(directory / "versions.sqlite", clock=lambda: 10)
    actor = "synthetic-owner"
    ledger.create(snapshot, manifest, files, actor)
    initial = ledger.inspect()
    target = next(o for o in snapshot["scene"]["objects"] if o["name"] == "UnitA")
    operation = {"objectId": target["id"], "slot": 0, "tint": [0.2, 0.4, 0.6]}
    plan = ledger.propose(actor, operation, 20)
    token = ledger.approve(actor, plan)
    revision = ledger.commit(actor, plan, token, "apply")
    replay = ledger.commit(actor, plan, token, "apply")
    applied = ledger.inspect()
    overrides = applied["history"][-1]["overlays"]
    restore = ledger.propose(actor, {"restore": 0}, 20)
    ledger.commit(actor, restore, ledger.approve(actor, restore), "restore")
    final = ledger.inspect()
    immutable = all(
        initial[k] == applied[k] == final[k] for k in initial if k != "history"
    )
    if (
        not immutable
        or revision != replay
        or overrides != [operation]
        or len(final["history"]) != 3
        or final["history"][-1]["overlays"]
    ):
        raise ValueError("E05 lineage failure")
    return dict(
        final,
        immutable=immutable,
        plans=[plan, restore],
        replayRevision=replay,
        sceneDigests=[x["geometry"] for x in (initial, applied, final)],
    ), overrides
