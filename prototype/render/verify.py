"""Independent arithmetic for the pinned local room and its authorised tint."""

from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack, unpack
import zlib


def f32(value: float) -> float:
    return unpack("f", pack("f", value))[0]


PROFILE = dict(
    adaptive=False,
    aspect=[1.0, 1.0],
    blender="4.3.2",
    border=False,
    bounces=5,
    compositor=[True, True, "BILATERALBLUR", 1, f32(0.05), 2.0],
    denoise=False,
    device="CPU",
    engine="CYCLES",
    resolution=[800, 450, 100],
    samples=12,
    seed=1101,
    view="AgX",
)
GEOMETRY = ("id", "parent", "vertices", "faces")
APPEARANCE = ("id", "material", "rgba", "roughness")


def require(ok):
    if not ok:
        raise ValueError("missing or incompatible preview evidence")


def unique(items):
    obj = dict(items)
    require(len(items) == len(obj))
    return obj


def same(a, b):
    # Distinguish JSON booleans from numbers. Reject nonfinite results.
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(
        b, sort_keys=True, allow_nan=False
    )


def project(parts, fields):
    return [{k: part[k] for k in fields} for part in parts]


def color(code):
    require(re.fullmatch(r"#[a-fA-F0-9]{6}", code))
    values = []
    for channel in bytes.fromhex(code[1:]):
        s = channel / 255
        values.append(f32(s / 12.92 if channel <= 10 else ((s + 0.055) / 1.055) ** 2.4))
    return [*values, 1.0]


def check_baseline(job):
    # This profile allows just one visual channel. Approval belongs to the
    # coordinator. Here we compare every other field to the imported fixture.
    folder = Path(__file__).resolve().parents[1] / "importer"
    source = (folder / "expected.json").read_bytes()
    require(
        sha256(source).hexdigest()
        == json.loads((folder / "pins.json").read_bytes())["scene"]
    )
    expected = json.loads(source, object_pairs_hook=unique)
    (target,) = (part for part in job["objects"] if part["id"] == "Accent")
    (base,) = (part for part in expected["objects"] if part["id"] == "Accent")
    base["color"] = target["color"]
    require(same(expected, job))


def check_png(png):
    require(png.startswith(b"\x89PNG\r\n\x1a\n"))
    at = 8
    payload = bytearray()
    while True:
        size, kind = unpack(">I4s", png[at : at + 8])
        end = at + 8 + size
        block = png[at + 8 : end]
        require(png[end : end + 4] == pack(">I", zlib.crc32(png[at + 4 : end])))
        if at == 8:
            require(
                kind == b"IHDR" and block == pack(">IIBBBBB", 800, 450, 8, 2, 0, 0, 0)
            )
        elif kind == b"IEND":
            require(end + 4 == len(png) and size == 0)
            break
        elif kind == b"IDAT":
            payload.extend(block)
        else:
            require(kind[0] & 32)  # Only ancillary metadata allowed.
        at = end + 4
    stride = 1 + 800 * 3
    stream = zlib.decompressobj()
    rows = stream.decompress(payload, stride * 450 + 1)
    require(stream.eof and not stream.unused_data and len(rows) == stride * 450)
    require(all(tag <= 4 for tag in rows[::stride]))


def check(job_bytes: bytes, capture: dict, png: bytes) -> dict:
    job = json.loads(job_bytes, object_pairs_hook=unique)
    require(set(job) == {"objects", "cameras"})
    require(set(capture) == {"scene", "objects", "cameras", "profile", "png"})
    require(capture["scene"] == sha256(job_bytes).hexdigest())
    require(same(capture["profile"], PROFILE))
    digest = sha256(png).hexdigest()
    require(capture["png"] == digest)
    check_png(png)
    check_baseline(job)
    (view,) = job["cameras"]
    require(
        view["id"] == "Interior" and set(view) == {"id", "matrix", "near", "far", "fov"}
    )
    expected = dict(
        view, projection="PERSP", fit="HORIZONTAL", shift=[0.0, 0.0], dof=False
    )
    camera = same([expected], capture["cameras"])
    parts = sorted(job["objects"], key=lambda part: part["id"])
    actual = capture["objects"]
    require(all(set(part) == set(GEOMETRY) | set(APPEARANCE) for part in actual))
    geometry = same(project(parts, GEOMETRY), project(actual, GEOMETRY))
    materials = [
        dict(
            id=part["id"],
            material=part["id"],
            rgba=color(part["color"]),
            roughness=f32(0.6),
        )
        for part in parts
    ]
    return dict(
        geometry=geometry,
        camera=camera,
        appearance=same(materials, project(actual, APPEARANCE)),
        png=digest,
    )


if __name__ == "__main__":
    result = check(
        Path("scene.json").read_bytes(),
        json.loads(Path("capture.json").read_bytes(), object_pairs_hook=unique),
        Path("still.png").read_bytes(),
    )
    with Path("checks.json").open("x") as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
