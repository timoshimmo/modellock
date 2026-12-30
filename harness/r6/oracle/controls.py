"""Synthetic design coordinates in mm. No file intake, export or delivery."""

import csv
from copy import deepcopy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import struct
import re

HERE = Path(__file__).resolve().parent
UNITS = {"mm": Fraction(1), "m": Fraction(1000), "ft": Fraction(1524, 5)}
BASIS = ("RH_Z_UP", "RH_Y_UP")
FAMILIES = ("FX01", "FX02")


def bitmap(channel):
    """8 x 8 bottom-up BGR24. Row width already aligned to four bytes."""
    if channel not in ("chart", "roughness"):
        raise ValueError(channel)
    pixels = bytearray()
    for y in range(8):
        for x in range(8):
            if channel == "chart":
                pixels.extend((255 * ((x + y) % 2), 32 * y, 32 * x))
            else:
                pixels.extend([32 * x + 16] * 3)
    return (
        struct.pack("<2sIHHI", b"BM", 54 + len(pixels), 0, 0, 54)
        + struct.pack("<IiiHHIIiiII", 40, 8, 8, 1, 24, 0, len(pixels), 0, 0, 0, 0)
        + pixels
    )


def design(family):
    if family not in FAMILIES:
        raise ValueError("family")
    rich = family == "FX02"
    w, d, h, t, j, a, b = 6000, 4100, 3200, 200, 950, 1050, 2200
    points = {
        "origin": [0, 0, 0],
        "X": [w, 0, 0],
        "Y": [0, d, 0],
        "Z": [0, 0, h],
        "void_low": [j, 0, 0],
        "void_high": [j + a, t, b],
    }
    solids = {}
    slots = {}

    def box(
        name, low, high, surface="plaster", parent="L00", symbol="solid", mirror=False
    ):
        points[name + ".min"] = low
        points[name + ".max"] = high
        solids[name] = dict(parent=parent, symbol=symbol, mirrorX=mirror)
        if rich:
            slots[name] = surface

    box("deck", [0, 0, -t], [w, d, 0], "oak")
    box("west", [0, t, 0], [t, d - t, h])
    box("east", [w - t, t, 0], [w, d - t, h])
    box("rear", [0, d - t, 0], [w, d, h])
    box("left", [0, 0, 0], [j, t, h])
    box("right", [j + a, 0, 0], [w, t, h])
    box("lintel", [j, 0, b], [j + a, t, h])
    box("lid", [0, 0, h], [w, d, h + t], parent="L01")
    # Two L-shaped nested components sharing a family. Reflect the second in X.
    groups = {}
    for k, x in enumerate((1200, 3600)):
        group = f"unit{k}"
        groups[group] = dict(parent="L00", symbol="Bench", mirrorX=bool(k))
        box(group + ".seat", [x, 2500, 0], [x + 900, 3000, 450], "oak", group, "Seat")
        end = x + 800 * k
        box(
            group + ".arm",
            [end, 2500, 450],
            [end + 100, 3000, 700],
            "metal",
            group,
            "Arm",
        )
    if rich:
        points.update(
            eye=[3000, 650, 1500], target=[3000, 3100, 1500], lamp=[3000, 2200, 2800]
        )
    inventory = dict(
        levels={"L00": "origin", "L01": "Z"},
        groups=groups,
        solids=solids,
        void=["void_low", "void_high"],
    )
    camera = {}
    look = {}
    if rich:
        camera["Primary"] = dict(
            eye="eye",
            target="target",
            upLandmark="Z",
            lens_mm=14,
            sensor_mm=[36, 24],
            shift=[0, 0],
            near_mm=100,
            far_mm=10000,
            projection="perspective",
            active=True,
        )
        assets = {}
        for key, transport, space in (
            ("chart", "embedded", "sRGB"),
            ("roughness", "linked", "linear"),
        ):
            payload = bitmap(key)
            assets[key] = dict(
                transport=transport,
                space=space,
                bytes=len(payload),
                sha256=hashlib.sha256(payload).hexdigest(),
            )
        look = dict(
            assets=assets,
            slots=slots,
            light=dict(type="point", position="lamp", lumens=800, kelvin=3500),
            swatches=dict(
                plaster=dict(rgb8=[222, 215, 210], metallic=0, roughness=0.8),
                oak=dict(rgb8=[153, 104, 60], metallic=0, roughnessMap="roughness"),
                metal=dict(rgb8=[162, 109, 90], metallic=1, roughness=0.24),
            ),
            chartFace=dict(
                face="rear.-Y",
                channel="baseColor",
                texture="chart",
                corners=["left-bottom", "right-bottom", "right-top", "left-top"],
                uv=[[0, 0], [1, 0], [1, 1], [0, 1]],
            ),
        )
    return dict(
        family=family,
        points=points,
        inventory=inventory,
        camera=camera,
        appearance=look,
    )


def encode(family, unit, basis):
    control = design(family)
    for label, (x, y, z) in control["points"].items():
        axes = {"RH_Z_UP": (x, y, z), "RH_Y_UP": (x, z, -y)}
        control["points"][label] = [str(v / UNITS[unit]) for v in axes[basis]]
    return dict(unit=unit, basis=basis, **control)


def equal_schema(actual, expected):
    if type(actual) is not type(expected):
        return False
    if type(expected) is dict:
        return actual.keys() == expected.keys() and all(
            equal_schema(actual[k], v) for k, v in expected.items()
        )
    if type(expected) is list:
        return len(actual) == len(expected) and all(map(equal_schema, actual, expected))
    return True


def compare(family, sample):
    expected = design(family)
    result = dict.fromkeys(("geometry", "camera", "appearance"), "BLOCKED")
    try:
        if (
            type(sample) is not dict
            or type(sample.get("points")) is not dict
            or set(sample) != set(expected) | {"unit", "basis"}
            or family != sample["family"]
        ):
            return result
        factor = UNITS[sample["unit"]]
        basis = sample["basis"]
        if basis not in BASIS or set(sample["points"]) != set(expected["points"]):
            return result
        points = {}
        for label, coords in sample["points"].items():
            if (
                type(coords) is not list
                or len(coords) != 3
                or not all(
                    type(v) is str
                    and len(v) <= 32
                    and re.fullmatch(r"-?[0-9]+(?:/[1-9][0-9]*)?", v)
                    for v in coords
                )
            ):
                return result
            x, y, z = [Fraction(v) * factor for v in coords]
            points[label] = [x, y, z] if basis == "RH_Z_UP" else [x, -z, y]
    except (ValueError, TypeError, KeyError, ZeroDivisionError):
        return result
    for dimension, key in (
        ("geometry", "inventory"),
        ("camera", "camera"),
        ("appearance", "appearance"),
    ):
        if not equal_schema(sample[key], expected[key]):
            continue
        labels = {
            "geometry": points.keys() - {"eye", "target", "lamp"},
            "camera": {"eye", "target", "origin", "Z"} if family == "FX02" else set(),
            "appearance": {"lamp"},
        }[dimension]
        same = sample[key] == expected[key] and all(
            points[k] == expected["points"][k] for k in labels & points.keys()
        )
        result[dimension] = "EXACT_CONTROL" if same else "CHANGED"
    return result


def trial():
    with (HERE.parents[2] / "docs/stage-0/fixture-catalogue.csv").open(newline="") as f:
        requests = [
            r["Fixture ID"]
            for r in csv.DictReader(f)
            if r["Route ID"] in {"R01-IFC", "R01-FBX"}
        ]
    if set(requests) != {
        f"{family}-R01-{fmt}" for family in FAMILIES for fmt in ("IFC", "FBX")
    }:
        raise ValueError("catalogue mismatch")
    controls = {}
    for family in FAMILIES:
        for unit in UNITS:
            for basis in BASIS:
                controls[f"{family}-{unit}-{basis}"] = compare(
                    family, encode(family, unit, basis)
                )
    base = encode("FX02", "ft", "RH_Y_UP")
    changes = {}
    for name, path, value in (
        ("scale", ("unit",), "m"),
        ("axis", ("basis",), "RH_Z_UP"),
        ("opening", ("points", "void_high", 0), "9"),
        ("mirror", ("inventory", "groups", "unit1", "mirrorX"), False),
        ("parent", ("inventory", "solids", "unit1.arm", "parent"), "unit0"),
        ("lens", ("camera", "Primary", "lens_mm"), 24),
        ("eye", ("points", "eye", 2), "4"),
        ("asset", ("appearance", "assets", "roughness", "sha256"), "0" * 64),
        ("binding", ("appearance", "slots", "deck"), "metal"),
        ("uv", ("appearance", "chartFace", "uv", 0, 0), 1),
        ("unknown_basis", ("basis",), "unknown"),
        ("missing_view", ("camera",), {}),
        ("missing_look", ("appearance",), {}),
        ("missing_mesh", ("inventory", "solids"), {}),
    ):
        variant = deepcopy(base)
        node = variant
        for part in path[:-1]:
            node = node[part]
        node[path[-1]] = value
        changes[name] = compare("FX02", variant)
    return dict(
        designs={f: design(f) for f in FAMILIES},
        requests=dict.fromkeys(requests, "NOT_RUN"),
        synthetic=controls,
        diagnostics=changes,
        delivery="BLOCKED",
        scope="authoring specification only",
    )


if __name__ == "__main__":
    print(json.dumps(trial(), sort_keys=True, indent=2))
