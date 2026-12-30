"""Blender subprocess, only the generated FX02 transport control in an empty folder."""

import json
from hashlib import sha256
from pathlib import Path
import sys
import bpy
sys.dont_write_bytecode = True

sys.path.insert(0, str(Path(__file__).resolve().parent))
from job import IMPORT, finished, require, capture  # noqa: E402

path = Path("only.fbx")
mode, pin = sys.argv[-2:]
require(list(Path.cwd().iterdir()) == [path.resolve()])
require(
    mode in {"embedded", "relative"} and sha256(path.read_bytes()).hexdigest() == pin
)
finished(bpy.ops.wm.read_factory_settings(use_empty=True))
finished(bpy.ops.import_scene.fbx(filepath=str(path.resolve()), **IMPORT))
images = {}
for img in bpy.data.images:
    if img.type != "IMAGE":
        continue
    packed = img.packed_file
    images[img.name] = dict(
        packed=bool(packed),
        size=list(img.size),
        external_exists=Path(bpy.path.abspath(img.filepath)).is_file(),
        sha256=sha256(packed.data).hexdigest() if packed else None,
    )
result = dict(
    images=images,
    meshes=len([o for o in bpy.context.scene.objects if o.type == "MESH"]),
    delivery="BLOCKED",
)
if mode == "embedded":
    actual = capture()
    control = json.loads(Path(__file__).with_name("evidence.json").read_bytes())[
        "FX02"
    ]["other"]["embedded"]
    require(actual == control)
    result["matches_with_companions"] = True
Path("result.json").write_text(json.dumps(result, sort_keys=True))
