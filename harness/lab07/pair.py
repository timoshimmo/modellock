"""Match independently declared synthetic references, never display labels."""

from pathlib import Path
import json
import sys
import uuid

import numpy as np
from adapters import build
from coordinates import point
from model import Snapshot


def guid(label):
    # The lab06 generator uses IfcOpenShell's 22-character encoding.
    value = uuid.uuid5(uuid.NAMESPACE_URL, f"MODELLOCK/LAB/FX01/{label}").int
    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
    return "".join(alphabet[(value >> i) & 63] for i in range(126, -1, -6))


def facts(snapshot, ref):
    obj = next(o for o in snapshot.scene.objects if o.sourceId == ref)
    mesh = next(m for m in snapshot.scene.meshes if m.id == obj.mesh)
    verts = np.array([point(obj.world, v) for v in mesh.vertices])
    volume = 0
    centered = verts - verts.mean(axis=0)
    for f in mesh.faces:
        for i in range(1, len(f) - 1):
            volume += np.linalg.det(centered[[f[0], f[i], f[i + 1]]]) / 6
    return verts, dict(
        sourceId=ref,
        id=obj.id,
        faces=len(mesh.faces),
        volumeM3=float(volume),
        boundsM=[verts.min(axis=0).tolist(), verts.max(axis=0).tolist()],
    )


def pair(ifc, fbx):
    scenes = []
    for tool, path in [("ifc", ifc), ("fbx", fbx)]:
        raw = json.loads(Path(path).read_bytes())
        if not raw["identical_reports"]:
            raise ValueError("worker replay")
        scenes.append(Snapshot.model_validate_json(build(raw, tool)))
    output = dict(inputs=[s.source.sha256 for s in scenes], pairs=[])
    for letter in "AB":
        a, left = facts(scenes[0], guid("Bench " + letter))
        b, right = facts(scenes[1], "R07-Unit" + letter)
        d = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)
        if len(a) != 8 or len(b) != 8 or len(set(d.argmin(axis=1))) != 8:
            raise ValueError("ambiguous correspondence")
        output["pairs"].append(
            dict(
                ifc=left,
                fbx=right,
                maxCornerDistanceM=float(d.min(axis=1).max()),
                volumeDifferenceM3=abs(left["volumeM3"] - right["volumeM3"]),
            )
        )
    return output


if __name__ == "__main__":
    print(json.dumps(pair(*sys.argv[1:]), indent=2))
