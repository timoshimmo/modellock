"""Independent replay of the FX02 observations. Never authorizes publication."""

from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np


def digest(data):
    return sha256(
        json.dumps(
            data, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def compare(base, observed, engine, mode):
    scene = base["scene"]
    objects = {o["id"]: o for o in scene["objects"]}
    meshes = {m["id"]: m for m in scene["meshes"]}
    camera = scene["cameras"][0]
    pose = np.array(objects[camera["objectId"]]["world"]).reshape(4, 4)
    expected = {}
    colors = {}
    for o in objects.values():
        key = o["sourceId"]
        if engine == "cycles":
            row = dict(
                world=o["world"],
                parent=objects[o["parent"]]["sourceId"] if o["parent"] else None,
            )
            if o["mesh"]:
                mesh = meshes[o["mesh"]]
                row.update(
                    vertices=mesh["vertices"],
                    faces=mesh["faces"],
                    uv=mesh["uv"],
                    slots=o["faceSlots"],
                )
                colors[key] = [
                    np.float32(
                        [0.2, 0.4, 0.6, 1]
                        if key == "R07-UnitA" and j == 0 and mode != "plain"
                        else [0.8, 0.8, 0.8, 1]
                    ).tolist()
                    for j in range(len(o["materials"]))
                ]
            expected[key] = row
        elif engine == "mitsuba" and o["mesh"]:
            mesh = meshes[o["mesh"]]
            points = np.array(mesh["vertices"])
            matrix = np.array(o["world"]).reshape(4, 4)
            projected = points @ matrix[:3, :3].T + matrix[:3, 3]
            for j in range(len(o["materials"])):
                selected = np.where(np.array(o["faceSlots"]) == j)[0]
                faces = np.array(mesh["faces"])[selected]
                uv = np.array(mesh["uv"][0]).reshape(-1, 4, 2)[selected]
                uv[:, :, 1] = 1 - uv[:, :, 1]
                indices = np.arange(len(selected) * 4).reshape(-1, 4)[
                    :, [0, 1, 2, 0, 2, 3]
                ]
                expected[f"{key}_{j}"] = dict(
                    vertex_positions=projected[faces]
                    .astype("float32")
                    .ravel()
                    .tolist(),
                    vertex_texcoords=uv.astype("float32").ravel().tolist(),
                    faces=indices.ravel().tolist(),
                )
    items = {key: row.copy() for key, row in observed["items"].items()}
    if items.keys() != expected.keys():
        raise ValueError("inventory")
    if engine == "cycles":
        measured = items["R07-View"].pop("camera")
        lens = {
            k: camera[k]
            for k in (
                "lens",
                "type",
                "sensor_width",
                "clip_start",
                "clip_end",
                "shift_x",
                "shift_y",
            )
        }
        camera_ok = (
            observed["view"] == "R07-View"
            and digest(measured) == digest(lens)
            and items["R07-View"]["world"] == pose.ravel().tolist()
        )
        appearance = (
            "MATCH"
            if digest(colors) == digest({k: items[k].pop("colors") for k in colors})
            else "DIFFERENT"
        )
    elif engine == "mitsuba":
        fov = math.degrees(2 * math.atan(camera["sensor_width"] / (2 * camera["lens"])))
        camera_ok = (
            observed["pose"] == (pose * [-1, 1, -1, 1]).tolist()
            and observed["near"] == camera["clip_start"]
            and observed["far"] == camera["clip_end"]
            and abs(observed["fov"] - fov) < 1e-5
        )
        appearance = "NOT_RUN"
    else:
        raise ValueError("unknown adapter")
    return dict(
        geometry="MATCH" if digest(items) == digest(expected) else "DIFFERENT",
        camera="MATCH" if camera_ok else "DIFFERENT",
        baseColor=appearance,
    )


def validate(request):
    if set(request["files"]) != {
        "baseline.json",
        "model.fbx",
        "texture.png",
        "capture.json",
        "raw.exr",
    }:
        raise ValueError("incomplete artifact set")
    if request["engine"] not in {"cycles", "mitsuba"} or request["mode"] not in {
        "plain",
        "finish",
        "shift",
        "lens",
    }:
        raise ValueError("unknown trial")
    if not request["attempt"] or not request["manifest"] or not request["baseline"]:
        raise ValueError("missing scope")
    if (request["mode"] == "plain") != (request["approval"] is None):
        raise ValueError("approval scope")
    if request["mode"] != "plain" and not request["approval"]:
        raise ValueError("missing fixture approval")


def verify(folder, request):
    validate(request)
    for name, checksum in request["files"].items():
        if sha256((folder / name).read_bytes()).hexdigest() != checksum:
            raise ValueError("artifact drift")
    base = json.loads((folder / "baseline.json").read_bytes())
    if (
        base["baseline"]["id"] != request["baseline"]
        or base["source"]["sha256"] != request["files"]["model.fbx"]
        or base["scene"]["assets"][0]["sha256"] != request["files"]["texture.png"]
    ):
        raise ValueError("unbound baseline")
    observed = json.loads((folder / "capture.json").read_bytes())
    return dict(
        binding=digest(request),
        **compare(base, observed, request["engine"], request["mode"]),
    )


if __name__ == "__main__":
    request = json.loads(input())
    result = verify(Path.cwd(), request)
    print("READY", flush=True)
    if input() == "finish":
        print(json.dumps(result))
