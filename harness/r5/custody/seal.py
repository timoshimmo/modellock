"""Detached local rehearsal. There is no publication or approval interface."""

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import secrets
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

BASE = Path(__file__).resolve().parents[2]
PUB = BASE / "r5/publication"
FIXTURE = BASE / "r4/FX01"
CASES = {"private-control": "STORED_PRIVATE", "delayed-after-revoke": "BLOCKED"}
TRACE = ["MODELLOCK-PRD-008 v1.3", "RND-FR-008", "RND-QA-008"]
SCOPE = "R5/E07/R07-IFC/FX01/B"
POLICY = "private-synthetic-replay-only"
ROLES = ("index", "review")
FILES = {"run.json", "source.json", "native.json", "publication.json", "runs.json"}


def check(ok):
    if not ok:
        raise ValueError("custody blocked")


def encode(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(data):
    return sha256(data).hexdigest()


def manifest(payload):
    check(set(payload) == FILES and len(payload) == len(FILES))
    return encode(
        [
            dict(
                path=name,
                bytes=len(data),
                sha256=digest(data),
                media="application/json",
                classification="private-synthetic",
            )
            for name, data in sorted(payload.items())
        ]
    )


def capture():
    started = datetime.now(timezone.utc)
    report = subprocess.check_output(
        [sys.executable, "-B", str(PUB / "trial.py")], timeout=90
    )
    check(report == (PUB / "evidence.json").read_bytes())
    finished = datetime.now(timezone.utc)
    run = dict(
        id=secrets.token_hex(16),
        scope=SCOPE,
        gate="10",
        attempt=1,
        actor="local scripted rehearsal",
        trace=TRACE,
        assertions=CASES,
        start=started.isoformat(),
        finish=finished.isoformat(),
        service=digest((PUB / "service.py").read_bytes()),
        trial=digest((PUB / "trial.py").read_bytes()),
        status="BLOCKED",
        review="pending",
        reference="harness/r5/custody/README.md",
    )
    return {
        "run.json": encode(run),
        "source.json": (FIXTURE / "source.json").read_bytes(),
        "native.json": (FIXTURE / "native.json").read_bytes(),
        "runs.json": (BASE / "r4/runs.json").read_bytes(),
        "publication.json": report,
    }


def statement(role, index):
    return encode([role, index])


def seal(payload):
    # Authority inputs are kept separate from the bundle. Private keys stay transient.
    keys = {role: Ed25519PrivateKey.generate() for role in ROLES}
    run = json.loads(payload["run.json"])
    sealed = manifest(payload)
    start = datetime.fromisoformat(run["finish"])
    index = dict(
        run=run["id"],
        scope=SCOPE,
        generation=secrets.token_hex(16),
        manifest=digest(sealed),
        policy=POLICY,
        issued=start.isoformat(),
        expires=(start + timedelta(hours=1)).isoformat(),
        retain_until=(start + timedelta(hours=2)).isoformat(),
        review="LOCAL_REHEARSAL_ONLY",
    )
    signatures = {r: k.sign(statement(r, index)) for r, k in keys.items()}
    pins = {r: k.public_key() for r, k in keys.items()}
    return (
        dict(index=index, signatures=signatures, manifest=sealed, payload=payload),
        pins,
        dict(index),
    )


def verify(bundle, pins, expected, now, permitted):
    check(
        permitted is True
        and set(pins) == set(ROLES)
        and len({k.public_bytes_raw() for k in pins.values()}) == 2
    )
    check(set(bundle) == {"index", "signatures", "manifest", "payload"})
    idx = bundle["index"]
    check(idx == expected and idx["scope"] == SCOPE and idx["policy"] == POLICY)
    check(set(bundle["signatures"]) == set(ROLES))
    for role in ROLES:
        pins[role].verify(bundle["signatures"][role], statement(role, idx))
    issued, end, retention = (
        datetime.fromisoformat(idx[k]) for k in ("issued", "expires", "retain_until")
    )
    check(issued <= now < end <= retention)
    payload = bundle["payload"]
    check(
        manifest(payload) == bundle["manifest"]
        and digest(bundle["manifest"]) == idx["manifest"]
    )
    run = json.loads(payload["run.json"])
    check(
        run["id"] == idx["run"]
        and run["scope"] == SCOPE
        and run["trace"] == TRACE
        and run["assertions"] == CASES
    )
    check(run["status"] == "BLOCKED" and run["review"] == "pending")
    check(
        datetime.fromisoformat(run["start"])
        <= datetime.fromisoformat(run["finish"])
        == issued
    )
    for key in ("service", "trial"):
        check(run[key] == digest((PUB / (key + ".py")).read_bytes()))
    check(payload["runs.json"] == (BASE / "r4/runs.json").read_bytes())
    files = json.loads(payload["runs.json"])[1]["FX01"]["files"]
    for name in ("native.json", "source.json"):
        check(
            files[name] == dict(bytes=len(payload[name]), sha256=digest(payload[name]))
        )
    report = json.loads(payload["publication.json"])
    check(payload["publication.json"] == (PUB / "evidence.json").read_bytes())
    check(
        report["external_delivery"] == "BLOCKED" and report["scope"] == "R07-IFC/FX01/B"
    )
    check(all(report["cases"][case] == result for case, result in CASES.items()))
    return dict(
        trace=TRACE,
        scope=SCOPE,
        cases=CASES,
        review="PENDING",
        external_delivery="BLOCKED",
        result="REHEARSAL_MATCH",
        digests={
            name: digest(data)
            for name, data in sorted(payload.items())
            if name != "run.json"
        },
    )


if __name__ == "__main__":
    package, pins, anchor = seal(capture())
    print(
        json.dumps(
            verify(package, pins, anchor, datetime.now(timezone.utc), True),
            sort_keys=True,
            indent=2,
        )
    )
