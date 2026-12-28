"""FX02-only source oracle. No adapter, matrix or IFC library dependencies."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "docs/stage-0/geometry/evidence/ifc.manifest.json"
SOURCE = "3e41b94059281f2be8e6c87ac41c4c48be8726586770972c39fa1511431e1f90"

# Independent transcription from the source construction and STEP references.
# Each pose is (east, north, height, quarter turns counterclockwise about Z).
# World landmarks are declared separately to challenge inherited placement.
ZERO = (0, 0, 0, 0)
STOREY = (3, 5, 1, 0)
AUTHOR = {
    "FX02": (9, "GROUP", None, ZERO, ZERO, None),
    "House": (11, "GROUP", "FX02", ZERO, ZERO, None),
    "Level 01": (15, "STOREY", "House", STOREY, STOREY, None),
    "Bench A": (
        30,
        "MESH",
        "Level 01",
        ZERO,
        STOREY,
        [[2.4, 4.75, 1], [3.6, 5.25, 1.8]],
    ),
    "Bench B": (
        39,
        "MESH",
        "Level 01",
        (2, 0, 0, 1),
        (5, 5, 1, 1),
        [[4.75, 4.4, 1], [5.25, 5.6, 1.8]],
    ),
    "Pendant": (
        53,
        "MESH",
        "Level 01",
        (1, 0, 2, 0),
        (4, 5, 3, 0),
        [[3.9, 4.9, 3], [4.1, 5.1, 3.1]],
    ),
}


def digest(value):
    return sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def source_id(name):
    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
    uid = uuid5(NAMESPACE_URL, "MODELLOCK/LAB/FX02/" + name).int
    return "".join(alphabet[(uid >> (6 * i)) & 63] for i in reversed(range(22)))


def occurrence(name):
    return "o" + digest(["lab", "ifc", SOURCE, source_id(name)])[:20]


def pose(spec):
    x, y, z, r = spec
    c, s = 1 - r, r
    return [c, -s, 0, x, s, c, 0, y, 0, 0, 1, z, 0, 0, 0, 1]


def oracle():
    return {
        name: dict(
            id=occurrence(name),
            sourceId=source_id(name),
            kind=kind,
            parent=occurrence(parent) if parent else None,
            local=pose(local),
            world=pose(world),
            boundsM=bounds,
        )
        for name, (_, kind, parent, local, world, bounds) in AUTHOR.items()
    }


def compare(manifest):
    errors = []
    if manifest["source"] != SOURCE:
        errors.append("source hash")
    records = manifest["objects"]
    actual = {o["sourceId"]: o for o in records}
    if len(actual) != len(records) or len({o["id"] for o in records}) != len(records):
        errors.append("duplicate ID")
    expected = oracle()
    if set(actual) - {o["sourceId"] for o in expected.values()}:
        errors.append("unexpected occurrence")
    for name, spec in expected.items():
        found = actual.get(spec["sourceId"])
        if found is None:
            errors.append(name + ": missing")
            continue
        for key, value in spec.items():
            if key not in found or found[key] != value:
                errors.append(name + ": " + key)
    return errors


def challenge(manifest):
    reports = {}
    for case, expected in [
        ("original", []),
        ("missing storey", ["Level 01: missing"]),
        ("reparent storey to project", ["Level 01: parent"]),
        ("corrupt ancestor local", ["House: local"]),
        ("corrupt inherited position", ["Bench B: world"]),
    ]:
        trial = deepcopy(manifest)
        rows = {o["sourceId"]: o for o in trial["objects"]}
        if case == "missing storey":
            trial["objects"].remove(rows[source_id("Level 01")])
        elif case == "reparent storey to project":
            rows[source_id("Level 01")]["parent"] = occurrence("FX02")
        elif case == "corrupt ancestor local":
            rows[source_id("House")]["local"][3] += 1
        elif case == "corrupt inherited position":
            rows[source_id("Bench B")]["world"][7] += 1
        observed = compare(trial)
        if observed != expected:
            raise ValueError((case, expected, observed))
        reports[case] = dict(
            expected=expected, observed=observed, manifestDigest=digest(trial)
        )
    return reports


if __name__ == "__main__":
    print(json.dumps(challenge(json.loads(MANIFEST.read_bytes())), indent=2))
