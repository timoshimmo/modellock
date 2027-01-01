"""Read-only second calculation for the two archived Atrium 01 stills."""

from copy import deepcopy
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import json
from math import atan, degrees
from pathlib import Path
from struct import pack, unpack

from PIL import Image


STAGE = Path(__file__).resolve().parents[2]
IMPORT = STAGE.parents[1] / "prototype/importer"
DEFAULT = STAGE / "r4/run"
SOURCE = "f47c9ebac52ed9cbe7e5631c69c463e1e753391967c4d48f65ff9f158d52ea15"
SCENE = "cecedc5c753af98d5631fa00459c2602740b1c6ffe14d84eaab38060124143fc"
BASE = "6f6d2e18f82f32201dba3fdb9b4cf10f82ba2db38bc07d035eaacbf7afa189ca"


@dataclass(frozen=True)
class Case:
    prefix: str
    profile: str
    size: tuple
    name: str
    tint: str
    rgb: str
    settings: str
    levels: int
    p05: int
    samples: int


# Decoded R1 controls and the fixed R3 Cycles CPU profile records.
CASES = (
    Case(
        "",
        "room-cpu-v1",
        (800, 450),
        "sage",
        "#668676",
        "3c526eefa2870044c184958f921cec566cabdff21b229c4dc823d1817e10700a",
        "b62a9fdadcd99edc329eabb2291c08ee42163744ce454899485754a200f011e3",
        165,
        61,
        12,
    ),
    Case(
        "detail-",
        "room-detail-v1",
        (1280, 720),
        "clay",
        "#ba684c",
        "d7c496e1b4d43459a27c5d66e755a49f57f2f8b9f5f686a05ba48a88ee9b1640",
        "b552d2ef1bc5e691b8365e8ca1f1d08d95f7d58506284d842ad099c7dac9c88d",
        162,
        60,
        32,
    ),
)


def digest(value):
    data = (
        value
        if isinstance(value, bytes)
        else json.dumps(
            value, separators=(",", ":"), sort_keys=True, allow_nan=False
        ).encode()
    )
    return sha256(data).hexdigest()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def read(path, pin=None):
    raw = path.read_bytes()
    if pin is not None:
        require(digest(raw) == pin)
    data = json.loads(raw, object_pairs_hook=unique)
    digest(data)  # Reject non-finite fields, even outside projected comparisons.
    return data


class Difference(Exception):
    pass


def require(condition):
    if not condition:
        raise Difference


def fields(record, *keys):
    return {key: record[key] for key in keys}


def fixture(run):
    base = read(run / "baseline.json", BASE)
    scene = read(IMPORT / "expected.json", SCENE)
    require(digest((IMPORT / "room.fbx").read_bytes()) == SOURCE)
    require(read(IMPORT / "pins.json") == dict(source=SOURCE, scene=SCENE))
    for name in ("manifest", "audit"):
        require(digest((run / f"{name}.json").read_bytes()) == base[name])
    return base, scene


def consent(run, reference, case):
    base, scene = reference
    history = read(run / "history.json")
    actions = [event["action"] for event in history]
    first, second = [i for i, action in enumerate(actions) if action == "approve"]
    (upload,) = [i for i, event in enumerate(history) if "importRun" in event]
    project = history[upload - 1]["project"]
    require(actions[upload - 1 : upload + 2] == ["create", "upload", "select"])
    require(history[upload]["importRun"] == digest(["import/1", project, BASE]))
    require(history[upload]["source"] == SOURCE and history[upload]["baseline"] == BASE)
    require(history[upload + 1] == dict(action="select", camera="Interior"))
    require(upload + 1 < first < second)
    require(
        actions[first:second]
        == ["approve", *["job"] * 4, "render", "rollback", "propose"]
    )
    require(actions[second : second + 6] == ["approve", *["job"] * 4, "render"])
    rollback = history[first + 6]
    require(rollback["id"] == history[first]["id"] and rollback["result"] == SCENE)
    require(rollback["baseline"] == BASE and rollback["project"] == project)
    require(
        rollback["actor"] == "local-owner"
        and rollback["scope"] == "owner.explicit-once"
    )
    require(rollback["version"] == history[first]["resultVersion"] + 1)
    require(
        rollback["resultVersion"]
        == rollback["version"] + 1
        == history[second - 1]["proposal"]["version"]
    )
    i = second if case.prefix else first
    turn, approval, queued = history[i - 1 : i + 2]
    for event in (approval, rollback):
        require(
            digest(event["verification"])
            == digest(dict(geometry=True, camera=True, appearance=True))
        )
    plan = turn["proposal"]
    require(
        turn["action"] == "propose" and turn["prompt"] == f"Make Accent {case.name}"
    )
    require(plan["id"] == digest({k: v for k, v in plan.items() if k != "id"}))
    require(plan["instruction"] == digest([None, turn["prompt"]]))
    require(
        digest(turn["grounding"])
        == digest(
            fields(
                plan, "baseline", "source", "camera", "manifest", "project", "version"
            )
        )
    )
    require(plan["id"] == approval["id"] and plan["operation"] == "appearance.tint/1")
    require(plan["permission"] == approval["scope"] == "owner.explicit-once")
    require(plan["actor"] == approval["actor"] == turn["actor"] == "local-owner")
    require(plan["issued"] == turn["at"] <= approval["at"] < plan["expires"])
    require(plan["project"] == approval["project"] == project)
    require(plan["baseline"] == approval["baseline"] == plan["rollback"] == BASE)
    require(plan["source"] == SOURCE and plan["manifest"] == base["manifest"])
    require(plan["camera"] == "Interior" and plan["target"] == "Accent")
    require(plan["property"] == "color" and plan["color"] == case.tint)
    require(approval["version"] == plan["version"] + 1)
    require(approval["resultVersion"] == approval["version"] + 1)
    require(approval["resultVersion"] == queued["request"]["version"])
    approved = deepcopy(scene)
    (accent,) = [o for o in approved["objects"] if o["id"] == plan["target"]]
    require(accent["color"] == plan["before"])
    accent["color"] = plan["color"]
    require(digest(approved) == approval["result"])
    return (
        approved,
        turn,
        approval,
        queued,
        history[i + 5]["report"],
        history[i + 2 : i + 5],
    )


def geometry(reference, capture):
    def rows(scene):
        return [
            fields(o, "id", "parent", "vertices", "faces") for o in scene["objects"]
        ]

    require(digest(rows(reference[1])) == digest(rows(capture)))


def single(value):
    return unpack(">f", pack(">f", float(value)))[0]


def camera(run, reference, capture):
    base, scene = reference
    facts = read(run / "facts.json")
    lens = facts["camera"]
    angle = degrees(single(2 * atan(lens["sensorWidthMm"] / (2 * lens["lensMm"]))))
    (view,) = scene["cameras"]
    require(lens["lensMm"] == 38 and lens["sensorWidthMm"] == 36)
    require(angle == lens["horizontalFovDeg"] == view["fov"])
    require(digest(facts) == base["facts"])
    expected = dict(
        view, projection="PERSP", fit="HORIZONTAL", dof=False, shift=[0.0, 0.0]
    )
    require(digest(capture["cameras"]) == digest([expected]))
    require(capture["profile"]["aspect"] == [1.0, 1.0])
    width, height, percent = capture["profile"]["resolution"]
    require(width * 9 == height * 16 and percent == 100 and width > 0)
    require(capture["profile"]["border"] is False)


def channel(byte):
    c = Decimal(byte) / 255
    if c <= Decimal("0.04045"):
        return single(c / Decimal("12.92"))
    return single(((c + Decimal("0.055")) / Decimal("1.055")) ** Decimal("2.4"))


def appearance(consented, capture):
    expected = []
    for o in consented[0]["objects"]:
        rgb = [channel(byte) for byte in bytes.fromhex(o["color"][1:])]
        expected.append(
            dict(
                id=o["id"], material=o["id"], rgba=rgb + [1.0], roughness=single("0.6")
            )
        )
    actual = [
        fields(o, "id", "material", "rgba", "roughness") for o in capture["objects"]
    ]
    require(digest(expected) == digest(actual))


def image(png, case):
    with Image.open(BytesIO(png), formats=["PNG"]) as im:
        require(im.mode == "RGB" and im.size == case.size and im.n_frames == 1)
        im.verify()
    with Image.open(BytesIO(png), formats=["PNG"]) as im:
        require(digest(im.tobytes()) == case.rgb)


def binding(run, case, consented, capture, png):
    approved, turn, approval, queued, archived, transitions = consented
    report = read(run / (case.prefix + "report.json"))
    require(digest(report) == digest(archived))
    require(report["id"] == digest({k: v for k, v in report.items() if k != "id"}))
    job, lineage = report["job"], report["lineage"]
    require(digest(lineage) == digest(queued["lineage"]) == job["binding"])
    require(digest([queued["request"], job["binding"]]) == job["id"])
    require(digest(fields(job, *queued["request"])) == digest(queued["request"]))
    require(
        job["status"] == "COMPLETE"
        and job["error"] is None
        and job["retryable"] is False
    )
    require(type(job["attempt"]) is int and job["attempt"] == 1)
    events = job["events"]
    require(
        [e["status"] for e in events]
        == ["QUEUED", "PREPARING", "RENDERING", "VERIFYING", "COMPLETE"]
    )
    require(all(type(e["attempt"]) is int and e["attempt"] == 1 for e in events))
    require(digest([e["seq"] for e in events]) == digest([1, 2, 3, 4, 5]))
    # Sequence, not wall time, determines order. Diagnostics belong to completion.
    fields_expected = {"at", "seq", "attempt", "reason", "status"}
    for idx, event in enumerate(events):
        require(
            set(event)
            == (fields_expected | {"diagnostics"} if idx == 4 else fields_expected)
        )
        require(type(event["at"]) in (int, float) and event["at"] >= 0)
    require([e["reason"] for e in events] == ["ACCEPTED", "", "", "", ""])
    require(digest(events[0]["at"]) == digest(queued["at"]))
    for recorded, event in zip(transitions, events[1:-1], strict=True):
        expected = dict(
            action="job",
            id=job["id"],
            at=event["at"],
            attempt=1,
            status=event["status"],
            reason="",
        )
        require(digest(recorded) == digest(expected))
    require(digest(events[-1]["diagnostics"]) == digest(job["diagnostics"]))
    for dimension in ("geometry", "camera", "appearance"):
        require(
            report.get(dimension) is True and job["diagnostics"][dimension] == "PASS"
        )
    image_stats = dict(
        status="PASS",
        reason="PIXEL_VARIATION",
        levels=case.levels,
        p05=case.p05,
        p95=199,
    )
    require(digest(job["diagnostics"]["image"]) == digest(image_stats))
    w, h = case.size
    require(
        digest(job["usage"])
        == digest(
            dict(
                charges=0, gpuSeconds=0, completed=1, pixelSamples=w * h * case.samples
            )
        )
    )
    require(capture["job"] == digest([job["id"], 1]))
    require(digest(capture) == report["capture"])
    require(digest(png) == report["png"] == capture["png"])
    require(lineage["expectedRGB"] == case.rgb)
    require(digest(capture["profile"]) == digest(lineage["settings"]) == case.settings)
    require(job["profile"] == lineage["profile"] == case.profile)
    require(job["view"] == lineage["camera"] == "Interior")
    require(digest(lineage["view"]["camera"]) == digest(approved["cameras"][0]))
    require(lineage["turn"] == digest(turn))
    require(digest(lineage["operation"]) == digest(turn["proposal"]))
    require(lineage["approvalId"] == digest(lineage["approval"]) == digest(approval))
    require(lineage["project"] == job["project"] == approval["project"])
    require(lineage["version"] == job["version"] == approval["resultVersion"])
    require(lineage["baseline"] == BASE and lineage["source"] == SOURCE)
    require(lineage["importRun"] == digest(["import/1", approval["project"], BASE]))
    for field in ("facts", "audit", "manifest"):
        require(lineage[field] == digest((run / f"{field}.json").read_bytes()))
    require(lineage["scene"] == capture["scene"] == digest(approved))
    require(lineage["missing"] == [] and lineage["delivery"] == "BLOCKED")
    require(set(capture) == {"job", "scene", "objects", "cameras", "profile", "png"})
    for obj in capture["objects"]:
        require(
            set(obj)
            == {"id", "parent", "vertices", "faces", "rgba", "material", "roughness"}
        )


def audit(run, case):
    results = {}

    def measure(key, fn, *args):
        try:
            if None in args:
                raise ValueError("missing dependency")
            value = fn(*args)
        except Difference:
            results[key] = "FAIL"
        except (
            LookupError,
            OSError,
            ValueError,
            TypeError,
            ArithmeticError,
            SyntaxError,
            RecursionError,
            Image.DecompressionBombError,
        ):
            results[key] = "BLOCKED"
        else:
            if key not in ("capture", "png"):
                results[key] = "MATCH"
            return value

    ref = measure("fixture", fixture, run)
    data = measure("capture", read, run / (case.prefix + "capture.json"))
    png = measure("png", (run / (case.prefix + "still.png")).read_bytes)
    approved = measure("consent", consent, run, ref, case)
    measure("geometry", geometry, ref, data)
    measure("camera", camera, run, ref, data)
    measure("appearance", appearance, approved, data)
    measure("rgb", image, png, case)
    measure("binding", binding, run, case, approved, data, png)
    return results
