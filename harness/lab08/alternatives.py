"""E06 bounded geometry comparison experiment on two immutable LAB snapshots."""

from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import platform
from statistics import median
from time import perf_counter_ns
import tracemalloc

INPUT = Path(__file__).resolve().parents[1] / "lab07"
REPEATS = 21
METHODS = ("digest", "indexed", "spatial")
# Binary-exact synthetic probe, not a route tolerance. Every deliberate
# displacement remains labelled prohibited, including below this radius.
RADIUS = 2.0**-20
OFFSETS = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]


def digest(data):
    encoded = json.dumps(
        data, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()
    return hashlib.sha256(encoded).hexdigest()


def protected(scene):
    fields = (
        "id",
        "sourceId",
        "kind",
        "name",
        "parent",
        "mesh",
        "local",
        "world",
        "visible",
        "materials",
        "faceSlots",
    )
    objects = [
        {k: o[k] for k in fields} for o in scene["objects"] if o["kind"] != "CAMERA"
    ]
    meshes = [{k: m[k] for k in ("id", "vertices", "faces")} for m in scene["meshes"]]
    return {"objects": objects, "meshes": meshes}


def cases(scene):
    # Independent author labels. Each child starts from pristine source data.
    for name, label in [
        ("unchanged", False),
        ("colour-only", False),
        ("vertex-renumber", False),
        ("below-radius", True),
        ("at-radius", True),
        ("above-radius", True),
        ("winding", True),
        ("connectivity", True),
        ("translated", True),
        ("removed", True),
        ("extra", True),
        ("duplicate-id", None),
        ("missing-mesh", None),
    ]:
        child = deepcopy(scene)
        obj = next(o for o in child["objects"] if o["kind"] == "MESH")
        mesh = next(m for m in child["meshes"] if m["id"] == obj["mesh"])
        points, faces = mesh["vertices"], mesh["faces"]
        if name == "colour-only":
            child["materials"][0]["rgb"] = [0.09, 0.25, 0.68]
        elif name == "vertex-renumber":
            points.reverse()
            for face in faces:
                face[:] = [len(points) - 1 - i for i in face]
        elif name.endswith("-radius"):
            # Both controls start on a local z=0 or z=-0.5 plane.
            points[0][2] += (
                RADIUS * {"below-radius": 0.5, "at-radius": 1, "above-radius": 2}[name]
            )
        elif name == "winding":
            faces[0].reverse()
        elif name == "connectivity":
            faces[0][0] = next(i for i in range(len(points)) if i not in faces[0])
        elif name == "translated":
            obj["world"][3] += 0.1
        elif name == "removed":
            child["objects"].remove(obj)
        elif name in ("extra", "duplicate-id"):
            extra = deepcopy(obj)
            if name == "extra":
                extra["id"] += "-copy"
                extra["sourceId"] += "-copy"
            child["objects"].append(extra)
        elif name == "missing-mesh":
            child["meshes"].remove(mesh)
        yield name, label, child


def bucket(p):
    return tuple(math.floor(x / RADIUS) for x in p)


def index(points):
    bins = defaultdict(list)
    for i, p in enumerate(points):
        bins[bucket(p)].append(i)
    return bins


def candidates(points, bins, p):
    x, y, z = bucket(p)
    return [
        i
        for a, b, c in OFFSETS
        for i in bins.get((x + a, y + b, z + c), ())
        if math.dist(points[i], p) <= RADIUS
    ]


def correspond(src, dst):
    bins = index(src)
    mapping = []
    used = set()
    for p in dst:
        matches = candidates(src, bins, p)
        if not matches:
            return "changed", None
        if len(matches) != 1 or matches[0] in used:
            return "blocked", None
        used.add(matches[0])
        mapping.append(matches[0])
    return "same", mapping


def keyed(snapshot):
    objects, meshes = [{x["id"]: x for x in snapshot[k]} for k in ("objects", "meshes")]
    if (
        len(objects) != len(snapshot["objects"])
        or len(meshes) != len(snapshot["meshes"])
        or len({o["sourceId"] for o in objects.values()}) != len(objects)
        or any(
            o["kind"] == "MESH" and o["mesh"] not in meshes for o in objects.values()
        )
    ):
        return None
    return objects, meshes


def compare(left, right, method):
    original, child = keyed(left), keyed(right)
    if not original or not child:
        return "blocked"
    a, m = original
    b, n = child
    if method == "digest":
        return "same" if digest(original) == digest(child) else "changed"
    if a != b or m.keys() != n.keys():
        return "changed"
    for key, mesh in m.items():
        src, dst = mesh["vertices"], n[key]["vertices"]
        if len(src) != len(dst):
            return "changed"
        faces = n[key]["faces"]
        if method == "spatial":
            status, mapping = correspond(src, dst)
            if mapping is None:
                return status
            faces = [[mapping[i] for i in face] for face in faces]
        elif any(math.dist(x, y) > RADIUS for x, y in zip(src, dst)):
            return "changed"
        if mesh["faces"] != faces:
            return "changed"
    return "same"


def benchmark(fn):
    samples = []
    for _ in range(REPEATS):
        start = perf_counter_ns()
        result = fn()
        samples.append(perf_counter_ns() - start)
    tracemalloc.start()
    try:
        fn()
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return result, {"median_ns": median(samples), "peak_python_bytes": peak}


def probe(points):
    bins, build = benchmark(lambda: index(points))

    def query():
        return [len(candidates(points, bins, p)) for p in points]

    counts, lookup = benchmark(query)
    return dict(
        points=len(points),
        build=build,
        query=lookup,
        total_candidates=sum(counts),
        ambiguous_queries=sum(c > 1 for c in counts),
        result=correspond(points, points)[0],
    )


def rate(errors, correct):
    return errors / (errors + correct) if errors + correct else None


def run(path):
    raw = path.read_bytes()
    snapshot = json.loads(raw)
    scene = snapshot["scene"]
    left = protected(scene)
    trials = list(cases(scene))
    records = []
    for name, label, candidate in trials:
        right = protected(candidate)
        record = dict(case=name, prohibited=label, child_scene_sha256=digest(candidate))
        for method in METHODS:
            outcome, cost = benchmark(lambda: compare(left, right, method))
            if label is None:
                classification = (
                    "withheld" if outcome == "blocked" else "unknown_decided"
                )
            elif outcome == "blocked":
                classification = "blocked"
            else:
                positive = outcome == "changed"
                classification = ("T" if positive == label else "F") + (
                    "P" if positive else "N"
                )
            record[method] = dict(result=outcome, classification=classification, **cost)
        records.append(record)
    summary = {}
    for method in METHODS:
        metrics = [r[method] for r in records]
        counts = Counter(m["classification"] for m in metrics)
        summary[method] = dict(
            counts={
                k: counts[k]
                for k in (
                    "TP",
                    "TN",
                    "FP",
                    "FN",
                    "blocked",
                    "withheld",
                    "unknown_decided",
                )
            },
            false_positive_rate=rate(counts["FP"], counts["TN"]),
            false_negative_rate=rate(counts["FN"], counts["TP"]),
            median_case_ns=median(m["median_ns"] for m in metrics),
            peak_python_bytes=max(m["peak_python_bytes"] for m in metrics),
        )
    return dict(
        file_sha256=hashlib.sha256(raw).hexdigest(),
        baseline=snapshot["baseline"]["id"],
        schema=snapshot["schemaVersion"],
        adapter=snapshot["run"]["adapter"],
        geometry_sha256=digest(left),
        executed=len(records),
        planned=len(trials),
        not_run=0,
        summary=summary,
        records=records,
        spatial=[probe(m["vertices"]) for m in left["meshes"]],
    )


if __name__ == "__main__":
    print(
        json.dumps(
            dict(
                python=platform.python_version(),
                platform=platform.platform(),
                script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                repeats=REPEATS,
                probe_radius_m=RADIUS,
                controls={p: run(INPUT / p) for p in ("ifc.json", "scene.json")},
                dense=[probe([(0.0, 0.0, 0.0)] * n) for n in (16, 64, 256)],
            ),
            indent=2,
            allow_nan=False,
        )
    )
