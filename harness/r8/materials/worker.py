"""Capture the actual no-frame R7 adapter state, in its engine process."""

import json
import runpy
import sys
from pathlib import Path
from hashlib import sha256
import numpy as np


def texture(rgb, space, sampling):
    rgb = np.array(rgb, dtype=float)
    if rgb.shape != (8, 8, 3) or not np.isfinite(rgb).all():
        raise ValueError("texture")
    result = dict(
        buffer=sha256(rgb.astype("<f4").tobytes()).hexdigest(),
        space=space,
        sampling=sampling,
    )
    if space == "linearized sRGB":
        rgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)
    if np.min(rgb) < 0 or np.max(rgb) > 1:
        raise ValueError("out of range")
    result["decoded8"] = sha256(
        np.rint(rgb * 255).astype("uint8").tobytes()
    ).hexdigest()
    return result


def cycles(w):
    graph = w["bpy"].context.evaluated_depsgraph_get()
    rows = {}
    lights = []
    for item in w["s"].objects:
        m = item.evaluated_get(graph)
        if m.type == "LIGHT":
            lights.append(
                dict(
                    kind=m.data.type,
                    position=list(m.matrix_world.translation),
                    color=list(m.data.color),
                    power=m.data.energy,
                    radius=m.data.shadow_soft_size,
                )
            )
        elif m.type == "MESH":
            mat = m.active_material
            nodes = mat.node_tree.nodes
            output = nodes["Material Output"]
            (link,) = output.inputs["Surface"].links
            bsdf = link.from_node
            if (
                bsdf.type != "BSDF_PRINCIPLED"
                or not output.is_active_output
                or link.is_muted
            ):
                raise ValueError("material output")
            row = dict(slot=mat.name)
            for key in ("Base Color", "Metallic", "Roughness"):
                inp = bsdf.inputs[key]
                if inp.links:
                    (link,) = inp.links
                    tex = link.from_node
                    if (
                        tex.type != "TEX_IMAGE"
                        or tex.inputs["Vector"].is_linked
                        or link.from_socket.name != "Color"
                        or link.is_muted
                    ):
                        raise ValueError("texture path")
                    img = tex.image
                    data = np.array(img.pixels[:]).reshape(8, 8, 4)[:, :, :3]
                    row[key] = texture(
                        data,
                        img.colorspace_settings.name,
                        [tex.interpolation, tex.extension],
                    )
                else:
                    row[key] = (
                        list(inp.default_value)[:3]
                        if key == "Base Color"
                        else inp.default_value
                    )
            rows[m.name] = row
    return rows, lights


def mits(w):
    mi = w["mi"]
    world = w["world"]
    rows = {}
    for obj in world.shapes():
        b = obj.bsdf()
        if b.class_name() != "Principled":
            raise ValueError("shader")
        params = mi.traverse(b)
        row = dict(slot=b.id())
        for key, attr in (
            ("Base Color", "base_color"),
            ("Metallic", "metallic"),
            ("Roughness", "roughness"),
        ):
            if attr + ".value" in params:
                raw = params[attr + ".value"].numpy().reshape(-1)
                row[key] = raw.tolist() if key == "Base Color" else float(raw[0])
            else:
                # Probe both sides of texel centres, plus outside the image.
                data = params[attr + ".data"].numpy()
                u, v = np.meshgrid(np.arange(-1, 9), np.arange(-1, 9))
                for f in (0.2, 0.8):
                    si = mi.SurfaceInteraction3f()
                    si.uv = mi.Point2f(((u + f) / 8).ravel(), ((v + f) / 8).ravel())
                    samples = b.eval_attribute_3(attr, si).numpy().T.reshape(10, 10, 3)
                    if not np.array_equal(
                        samples, np.pad(data, ((1, 1), (1, 1), (0, 0)), mode="edge")
                    ):
                        raise ValueError("sample mismatch")
                row[key] = texture(
                    data[::-1],
                    "linearized sRGB" if key == "Base Color" else "raw",
                    ["nearest", "clamp"],
                )
        rows[obj.id()] = row
    lights = []
    for light in world.emitters():
        p = mi.traverse(light)
        lights.append(
            dict(
                kind=light.class_name(),
                position=p["position"].numpy().reshape(-1).tolist(),
                intensity=p["intensity.value"].numpy().reshape(-1).tolist(),
            )
        )
    return rows, lights


if __name__ == "__main__":
    engine = sys.argv[-1]
    adapter = (
        Path(__file__).resolve().parents[2]
        / "r7/render"
        / ("cycles.py" if engine == "cycles" else "mits.py")
    )
    w = runpy.run_path(str(adapter))
    rows, lights = (cycles if engine == "cycles" else mits)(w)
    Path("runtime.json").write_text(
        json.dumps(dict(materials=rows, lights=lights), allow_nan=False, sort_keys=True)
    )
