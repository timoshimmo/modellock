"""Generated room, fresh scene per export and import. Blender only."""

from pathlib import Path
import json
import sys
from hashlib import sha256
import bpy

sys.dont_write_bytecode = True
LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB / "r7/fbx"))
import job as fx  # noqa: E402


def capture():
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    r = scene.render
    graph = bpy.context.evaluated_depsgraph_get()
    cameras = [o for o in scene.objects if o.type == "CAMERA"]
    fx.require(len(cameras) == 1 and cameras[0].name == "Primary")
    obj = cameras[0].evaluated_get(graph)
    c = obj.data
    fx.require(c.type == "PERSP")
    matrix = obj.calc_matrix_camera(
        graph,
        x=r.resolution_x * r.resolution_percentage // 100,
        y=r.resolution_y * r.resolution_percentage // 100,
        scale_x=r.pixel_aspect_x,
        scale_y=r.pixel_aspect_y,
    )
    return dict(
        active=scene.camera.name if scene.camera else None,
        name=obj.name,
        logical_id=obj.get("logical_id"),
        world=[list(row) for row in obj.matrix_world],
        type=c.type,
        lens=c.lens,
        sensor=[c.sensor_width, c.sensor_height],
        fit=c.sensor_fit,
        clip=[c.clip_start, c.clip_end],
        shift=[c.shift_x, c.shift_y],
        resolution=[r.resolution_x, r.resolution_y],
        percent=r.resolution_percentage,
        pixel_aspect=[r.pixel_aspect_x, r.pixel_aspect_y],
        border=r.use_border,
        crop=r.use_crop_to_border,
        region=[r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y],
        projection=[list(row) for row in matrix],
    )


def apply_framing(spec):
    # Private diagnostic only. Never replace active selection, pose or clipping.
    scene = bpy.context.scene
    scene.objects["Primary"].data.sensor_fit = spec["fit"]
    r = scene.render
    r.resolution_x, r.resolution_y = spec["resolution"]
    r.resolution_percentage = spec["percent"]
    r.pixel_aspect_x, r.pixel_aspect_y = spec["pixel_aspect"]
    r.use_border = spec["border"]
    r.use_crop_to_border = spec["crop"]
    r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = spec["region"]


def trial(case, design):
    fx.finished(bpy.ops.wm.read_factory_settings(use_empty=True))
    fx.author(design)
    s = bpy.context.scene
    if case != "control":
        s.camera.data.shift_x = 0.125
        s.camera.data.shift_y = -0.0625
    if case == "crop":
        s.camera.data.sensor_fit = "VERTICAL"
        r = s.render
        r.pixel_aspect_y = 1.25
        r.resolution_percentage = 80
        r.use_border = True
        r.use_crop_to_border = True
        r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = (
            0.125,
            0.25,
            0.875,
            0.75,
        )
    before = capture()
    native = str(Path(case + ".blend").resolve())
    fx.finished(bpy.ops.wm.save_as_mainfile(filepath=native))
    fx.finished(
        bpy.ops.wm.open_mainfile(filepath=native, load_ui=False, use_scripts=False)
    )
    fx.require(capture() == before)
    path = str(Path(case + ".fbx").resolve())
    fx.finished(
        bpy.ops.export_scene.fbx(
            filepath=path, **fx.EXPORT, path_mode="COPY", embed_textures=True
        )
    )
    fx.require(before == capture())
    fx.finished(bpy.ops.wm.read_factory_settings(use_empty=True))
    fx.require(fx.parse_fbx.parse(path)[1] == 7400)
    fx.finished(bpy.ops.import_scene.fbx(filepath=path, **fx.IMPORT))
    imported = capture()
    apply_framing(before)
    staged = capture()
    apply_framing(imported)
    fx.require(capture() == imported)
    return dict(source=before, imported=imported, staged=staged)


fx.require(not list(Path.cwd().iterdir()))
fx.require(
    bpy.app.version_string == "4.3.2"
    and tuple(fx.io_scene_fbx.bl_info["version"]) == (5, 12, 5)
)
raw = (fx.ROOT / "evidence.json").read_bytes()
fx.require(
    sha256(raw).hexdigest()
    == "cdb5ce6d0a37919e598d7ba199aa2f0822a50699550b3e37cc2058c57d119a76"
)
design = json.loads(raw)["designs"]["FX02"]
data = {case: trial(case, design) for case in ("control", "shift", "crop")}
Path("observations.json").write_text(json.dumps(data, sort_keys=True, allow_nan=False))
