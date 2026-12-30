"""Use the same frozen world-space room for all camera observations."""

from pathlib import Path
from hashlib import sha256
import json
import bpy

LAB = Path(__file__).resolve().parents[2]
PALETTE = [
    (85, 85, 85),
    (170, 170, 85),
    (85, 170, 255),
    (255, 170, 85),
    (85, 255, 170),
    (255, 255, 170),
    (170, 255, 255),
    (170, 85, 85),
    (255, 85, 85),
    (85, 85, 255),
    (85, 255, 85),
    (170, 85, 255),
]
room = None


def render_frame(case, phase, spec, fx, capture):
    global room
    if phase == "source":
        meshes = fx.capture()["meshes"]
        observed = {k: (v["vertices"], v["faces"]) for k, v in meshes.items()}
        if room is None:
            room = observed
        fx.require(observed == room and len(room) == len(PALETTE))

    scene = bpy.context.scene
    camera = scene.objects["Primary"]
    isolated = bpy.data.scenes.new("Diagnostic")
    isolated.collection.objects.link(camera)
    isolated.camera = camera
    for i, name in enumerate(sorted(room)):
        coords, faces = room[name]
        mesh = bpy.data.meshes.new("proxy")
        mesh.from_pydata(coords, [], faces)
        mesh.update()
        obj = bpy.data.objects.new("proxy", mesh)
        isolated.collection.objects.link(obj)
        material = bpy.data.materials.new("label")
        material.use_nodes = True
        tree = material.node_tree
        emission = tree.nodes.new("ShaderNodeEmission")
        emission.inputs["Color"].default_value = [v / 255 for v in PALETTE[i]] + [1]
        tree.links.new(
            emission.outputs[0], tree.nodes["Material Output"].inputs["Surface"]
        )
        mesh.materials.append(material)

    settings = isolated.render
    settings.engine = "CYCLES"
    isolated.cycles.samples = 1
    isolated.cycles.seed = 711
    isolated.cycles.use_adaptive_sampling = False
    isolated.cycles.use_denoising = False
    isolated.cycles.pixel_filter_type = "BOX"
    isolated.cycles.max_bounces = 0
    settings.resolution_x, settings.resolution_y = spec["resolution"]
    settings.resolution_percentage = spec["percent"] // 5
    settings.pixel_aspect_x, settings.pixel_aspect_y = spec["pixel_aspect"]
    settings.use_border = spec["border"]
    settings.use_crop_to_border = spec["crop"]
    (
        settings.border_min_x,
        settings.border_min_y,
        settings.border_max_x,
        settings.border_max_y,
    ) = spec["region"]
    settings.image_settings.file_format = "PNG"
    settings.image_settings.color_mode = "RGB"
    settings.image_settings.color_depth = "8"
    settings.dither_intensity = 0
    isolated.view_settings.view_transform = "Raw"
    settings.filepath = str(Path(f"{case}-{phase}.png").resolve())
    fx.finished(bpy.ops.render.render(scene=isolated.name, write_still=True))
    bpy.data.scenes.remove(isolated)
    fx.require(bpy.context.scene == scene and capture() == spec)


# Keep the original R10 camera setup, FBX flags and reversible staging.
path = LAB / "r10/camera/worker.py"
source = path.read_bytes()
if (
    sha256(source).hexdigest()
    != "0b4f20318698868e061476bc4e3a6acfe2367dcd162f8c26cc7ff638d5bbfdd1"
):
    raise ValueError("camera fixture drift")
script = source.decode()
for line, phase, spec in [
    ("fx.require(before == capture())", "source", "before"),
    ("imported = capture()", "imported", "imported"),
    ("staged = capture()", "staged", "staged"),
]:
    if script.count(line) != 1:
        raise ValueError("capture anchor")
    script = script.replace(
        line, line + f'\n    render_frame(case,"{phase}",{spec}, fx, capture)'
    )
exec(compile(script, str(path), "exec"))
Path("labels.json").write_text(
    json.dumps(dict(zip(sorted(room), PALETTE)), sort_keys=True)
)
