"""Offline diagnostic only. Layer an exact same-baseline check over lab08."""

from copy import deepcopy
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1] / "lab08"
sys.path.insert(0, str(LAB))
import assurance as lab  # noqa: E402
from campaign import ifc_cases, measure, sweep, translation_sweep  # noqa: E402
from corpus import cases  # noqa: E402

POLICY = dict(
    id="strict-same-snapshot-01",
    status="PROPOSED",
    scope="lab08 preflight within the same frozen snapshot only",
    geometry="exact in candidate units after lab08 frame normalization",
    camera="exact pose and optics",
    delivery="BLOCKED",
)


def forward_mm(scene):
    # Comparing in the received units avoids introducing a second rounding.
    for o in scene["objects"]:
        for k in ("local", "world"):
            for i in (3, 7, 11):
                o[k][i] *= 1000
    for m in scene["meshes"]:
        for v in m["vertices"]:
            v[:] = [x * 1000 for x in v]
    for c in scene["cameras"]:
        c["clip_start"] *= 1000
        c["clip_end"] *= 1000


def compare(base, child, *, pinned, **kwargs):
    """Never turn a diagnostic discrepancy or missing evidence into SAME."""
    if not pinned:
        raise ValueError("an independently retained manifest digest is mandatory")
    legacy = lab.verify(base, child, pinned=pinned, **kwargs)
    state = legacy["comparison"].copy()
    differences = []
    if "SAME" in (state["geometry"], state["camera"]):
        x = deepcopy(child)
        try:
            a, b = base["scene"], x["scene"]
            if x["frame"]["unit"] == "mm":
                a = deepcopy(a)
                forward_mm(a)
                x["frame"]["unit"] = (
                    "m"  # suppress scaling, keep basis and index checks
                )
            lab.normalize(x)
            if state["camera"] == "SAME":
                cams = lab.index(b["cameras"], "objectId")
                for cam in a["cameras"]:
                    if cams[cam["objectId"]] != cam:
                        differences.append([cam["objectId"], "optics"])
                        state["camera"] = "CHANGED"
            lookup = {}
            for k in ("meshes", "objects"):
                if state["geometry"] == "SAME":
                    lookup[k] = lab.index(b[k])
                elif k == "objects":
                    lookup[k] = lab.index([o for o in b[k] if o["kind"] == "CAMERA"])
            for group, fields in (
                ("objects", ("local", "world")),
                ("meshes", ("vertices",)),
            ):
                for ref in a[group]:
                    dimension = "camera" if ref.get("kind") == "CAMERA" else "geometry"
                    if legacy["comparison"][dimension] != "SAME":
                        continue
                    match = lookup[group][ref["id"]]
                    for field in fields:
                        if match[field] != ref[field]:
                            differences.append([ref["id"], field])
                            if state[dimension] != "BLOCKED":
                                state[dimension] = "CHANGED"
        except (KeyError, TypeError, ValueError, OverflowError, IndexError):
            state = dict.fromkeys(lab.DIMS, "BLOCKED")
    return dict(
        candidate=legacy["candidate"],
        baseline=legacy["baseline"],
        profile=lab.digest([POLICY, legacy["profile"]]),
        manifest=legacy["manifest"],
        old=legacy["comparison"],
        comparison=state,
        additional_drift=differences,
        delivery="BLOCKED",
        finalRender="NOT_RUN",
        importFidelity="NOT_RUN",
    )


def node(scene, name):
    (item,) = (obj for obj in scene["scene"]["objects"] if obj["name"] == name)
    return item


def challenges(base, tool):
    """Independent binary64 controls and exact replay of the earlier two sweeps."""
    linear, shift = ("Lamp", "UnitB") if tool == "fbx" else ("Bench A", "Bench A")
    for group, name, index, key, prior in [
        ("linear", linear, 1, "delta", sweep(base)),
        ("translation", shift, 3, "requestedM", translation_sweep(base)),
    ]:
        for i, record in enumerate(prior):
            delta = record[key]
            c = deepcopy(base)
            for field in ("local", "world"):
                m = node(c, name)[field]
                m[index] = delta if group == "linear" else m[index] + delta
            if lab.digest(c) != record["candidate"]:
                raise ValueError("legacy sweep inputs differ")
            yield (
                f"{group}-{i}",
                c,
                "geometry",
                "CHANGED" if delta else "SAME",
                record["actual"],
            )
    for direction in (-math.inf, math.inf):
        side = "down" if direction < 0 else "up"
        c = deepcopy(base)
        p = c["scene"]["meshes"][0]["vertices"][0]
        p[0] = math.nextafter(p[0], direction)
        yield "vertex-" + side, c, "geometry", "CHANGED", None
        c = deepcopy(base)
        for field in ("local", "world"):
            m = node(c, shift)[field]
            m[3] = math.nextafter(m[3], direction)
        yield "pose-" + side, c, "geometry", "CHANGED", None
        if tool == "fbx":
            for key in ("lens", "shift_y", "clip_end", "sensor_width"):
                c = deepcopy(base)
                cam = c["scene"]["cameras"][0]
                cam[key] = math.nextafter(cam[key], direction)
                yield key + "-" + side, c, "camera", "CHANGED", None
            c = deepcopy(base)
            for field in ("local", "world"):
                m = node(c, "View")[field]
                m[3] = math.nextafter(m[3], direction)
            yield "camera-pose-" + side, c, "camera", "CHANGED", None
    if tool == "fbx":
        mm = next(x for k, _, x, _ in cases(base) if k == "M03")
        for field in ("local", "world"):
            m = node(mm, shift)[field]
            m[3] = math.nextafter(m[3], math.inf)
        yield "mm-up", mm, "geometry", "CHANGED", None
    c = deepcopy(base)
    node(c, linear)["world"][1] = -0.0
    yield "signed-zero", c, "geometry", "SAME", None
    c = deepcopy(base)
    c["scene"]["meshes"][0]["vertices"][0][1] = None
    yield "unknown-vertex", c, "geometry", "BLOCKED", None
    c = deepcopy(base)
    c["scene"]["cameras"].clear()
    yield "absent-camera", c, "camera", "BLOCKED", None


def replay(archive, evidence):
    def read(p):
        return json.loads(p.read_bytes())

    result = dict(
        policy=POLICY,
        scripts={
            p.name: lab.signature(p)
            for p in [
                Path(__file__),
                LAB / "assurance.py",
                LAB / "campaign.py",
                LAB / "corpus.py",
            ]
        },
        routes={},
    )
    for tool in ("fbx", "ifc"):
        vault = archive / ("archive-" + tool + "-" + evidence.name)
        base = read(vault / "baseline.json")
        pin = lab.digest(read(evidence / (tool + ".manifest.json")))
        if pin != lab.digest(lab.manifest(base)):
            raise ValueError("archive mismatch")
        previous = {r["id"]: r for r in read(evidence / (tool + ".runs.json"))}
        rows = []
        labels = cases(base) if tool == "fbx" else ifc_cases(base)
        for case, _, child, expected in labels:
            params = {}
            if case == "M02":
                params.update(
                    approved=read(evidence / "lineage.json")["audit"]["history"][1][
                        "overlays"
                    ],
                    revision=1,
                )
            if case == "M24":
                child.pop("fault")
                params.update(
                    observed=lab.binding(base, [], attempt="different-attempt")
                )
            r = compare(base, child, pinned=pin, **params)
            orig = previous.pop(case)
            if (
                r["candidate"] != orig["report"]["candidate"]
                or r["old"] != orig["report"]["comparison"]
                or expected != orig["expected"]
            ):
                raise ValueError("legacy evidence differs: " + case)
            rows.append(dict(id=case, expected=expected, report=r))
        if previous:
            raise ValueError("omitted legacy cases")
        probes = []
        for case, child, dimension, expected, prior in challenges(base, tool):
            r = compare(base, child, pinned=pin)
            if prior and prior != r["old"][dimension]:
                raise ValueError("legacy sweep outcome differs")
            probes.append(
                dict(
                    id=case,
                    dimension=dimension,
                    expected=expected,
                    actual=r["comparison"][dimension],
                    old=r["old"][dimension],
                    candidate=r["candidate"],
                    additional_drift=r["additional_drift"],
                )
            )
        result["routes"][tool] = dict(
            rows=rows, probes=probes, dimensions={k: measure(rows, k) for k in lab.DIMS}
        )
    return result


if __name__ == "__main__":
    print(
        json.dumps(
            replay(*map(Path, sys.argv[1:])), indent=2, allow_nan=False, sort_keys=True
        )
    )
