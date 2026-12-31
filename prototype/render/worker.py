"""Fixed synthetic room adapter for Blender 4.3.2, local preview and detail only."""

from hashlib import sha256
import json
import math
import re
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def link(name, data):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    return obj


def linear(color):
    for value in bytes.fromhex(color[1:]):
        x = value / 255
        yield x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def build(job):
    objects = {}
    for part in job["objects"]:
        name = part["id"]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(part["vertices"], [], part["faces"])
        mesh.update()
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = [*linear(part["color"]), 1]
        shader.inputs["Roughness"].default_value = 0.6
        mesh.materials.append(mat)
        objects[name] = link(name, mesh)
    for part in job["objects"]:
        if part["parent"] is not None:
            objects[part["id"]].parent = objects[part["parent"]]

    (view,) = job["cameras"]
    data = bpy.data.cameras.new(view["id"])
    data.sensor_fit = "HORIZONTAL"
    data.sensor_width = 36
    data.angle_x = math.radians(view["fov"])
    data.clip_start, data.clip_end = view["near"], view["far"]
    scene.camera = link(view["id"], data)
    # Preserve the imported matrix without Euler decomposition and reconstruction.
    scene.camera.parent = link("Pose anchor", None)
    scene.camera.matrix_parent_inverse = Matrix(view["matrix"])


def studio():
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes["Background"]
    sky.inputs["Color"].default_value = (0.78, 0.88, 1.0, 1)
    sky.inputs["Strength"].default_value = 0.65
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.5
    sun.angle = math.radians(3.5)
    sun.color = (1.0, 0.84, 0.65)
    link("Sun", sun).rotation_euler = (
        Vector((1, 0.55, -0.48)).to_track_quat("-Z", "Y").to_euler()
    )
    fill = bpy.data.lights.new("Softbox", "AREA")
    fill.shape = "DISK"
    fill.size = 4.0
    fill.energy = 230
    fill.color = (1.0, 0.90, 0.78)
    light = link("Softbox", fill)
    light.location = (-0.5, -1.8, 2.9)
    light.rotation_euler = Vector((0, 1, -0.35)).to_track_quat("-Z", "Y").to_euler()


def studio_readback(graph):
    lights = []
    for item in scene.objects:
        if item.type != "LIGHT":
            continue
        ob = item.evaluated_get(graph)
        light = ob.data
        if ob.hide_render or light.use_nodes:
            raise ValueError("unexpected lighting state")
        record = dict(
            id=ob.name,
            type=light.type,
            energy=light.energy,
            color=list(light.color),
            matrix=[list(row) for row in ob.matrix_world],
        )
        if light.type == "SUN":
            record["angle"] = light.angle
        elif light.type == "AREA":
            record.update(shape=light.shape, size=light.size)
        lights.append(record)
    world = scene.world.evaluated_get(graph)
    (edge,) = world.node_tree.links
    if (
        not world.use_nodes
        or edge.from_node.type != "BACKGROUND"
        or edge.to_socket.name != "Surface"
        or edge.to_node.type != "OUTPUT_WORLD"
    ):
        raise ValueError("unexpected background")
    sky = edge.from_node
    return dict(
        version="atrium-studio/1",
        sky=list(sky.inputs["Color"].default_value),
        strength=sky.inputs["Strength"].default_value,
        lights=sorted(lights, key=lambda lamp: lamp["id"]),
    )


def capture():
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    parts = []
    for item in scene.objects:
        if item.type != "MESH":
            continue
        ob = item.evaluated_get(graph)
        mesh = ob.data
        (mat,) = mesh.materials
        (edge,) = mat.node_tree.links
        bsdf = edge.from_node
        if (
            len(mat.node_tree.nodes) != 2
            or bsdf.type != "BSDF_PRINCIPLED"
            or edge.to_node.type != "OUTPUT_MATERIAL"
            or edge.to_socket.name != "Surface"
            or ob.hide_render
            or not ob.visible_camera
            or ob.modifiers
        ):
            raise ValueError("unexpected shader or mesh state")
        parts.append(
            dict(
                id=ob.name,
                parent=ob.parent.name if ob.parent else None,
                vertices=[
                    list(ob.matrix_world @ vertex.co) for vertex in mesh.vertices
                ],
                faces=[list(poly.vertices) for poly in mesh.polygons],
                material=mat.name,
                rgba=list(bsdf.inputs["Base Color"].default_value),
                roughness=bsdf.inputs["Roughness"].default_value,
            )
        )
    cam = scene.camera.evaluated_get(graph)
    c = cam.data
    view = dict(
        id=cam.name,
        matrix=[list(row) for row in cam.matrix_world],
        fov=math.degrees(c.angle_x),
        near=c.clip_start,
        far=c.clip_end,
        projection=c.type,
        fit=c.sensor_fit,
        shift=[c.shift_x, c.shift_y],
        dof=c.dof.use_dof,
    )
    r = scene.render
    profile = dict(
        bounces=scene.cycles.max_bounces,
        compositor=[
            scene.use_nodes,
            r.use_compositing,
            blur.type,
            blur.iterations,
            blur.sigma_color,
            blur.sigma_space,
        ],
        id=profile_id,
        blender=bpy.app.version_string,
        build=dict(
            binary=binary_sha,
            commit=bpy.app.build_hash.decode(),
            platform=bpy.app.build_platform.decode(),
        ),
        material="opaque-principled-srgb/1",
        studio=studio_readback(graph),
        color=dict(
            display=scene.display_settings.display_device,
            look=scene.view_settings.look,
            exposure=scene.view_settings.exposure,
            gamma=scene.view_settings.gamma,
            curve=scene.view_settings.use_curve_mapping,
            management=r.image_settings.color_management,
            format=r.image_settings.file_format,
            mode=r.image_settings.color_mode,
            depth=r.image_settings.color_depth,
        ),
        engine=r.engine,
        device=scene.cycles.device,
        samples=scene.cycles.samples,
        seed=scene.cycles.seed,
        denoise=scene.cycles.use_denoising,
        adaptive=scene.cycles.use_adaptive_sampling,
        view=scene.view_settings.view_transform,
        resolution=[r.resolution_x, r.resolution_y, r.resolution_percentage],
        border=r.use_border,
        aspect=[r.pixel_aspect_x, r.pixel_aspect_y],
    )
    return dict(
        objects=sorted(parts, key=lambda a: a["id"]), cameras=[view], profile=profile
    )


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
request = Path("profile.txt")
profile_id = request.read_text() if request.exists() else "room-cpu-v1"
identity = Path("job.txt")
job_id = identity.read_text() if identity.exists() else None
if job_id is not None and not re.fullmatch("[a-f0-9]{64}", job_id):
    raise ValueError("invalid job digest")
width, height, samples = {
    "room-cpu-v1": (800, 450, 12),
    "room-detail-v1": (1280, 720, 32),
}[profile_id]
binary_sha = sha256(Path(bpy.app.binary_path).read_bytes()).hexdigest()
job_bytes = Path("scene.json").read_bytes()
build(json.loads(job_bytes))
studio()
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_adaptive_sampling = False
scene.cycles.use_denoising = False
scene.cycles.samples = samples
scene.cycles.seed = 1101
scene.cycles.max_bounces = 5
scene.view_settings.view_transform = "AgX"
scene.render.resolution_x = width
scene.render.resolution_y = height
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
output = Path("still.png")
scene.render.filepath = str(output.resolve())
scene.use_nodes = True
scene.view_layers[0].use_pass_diffuse_color = True
tree = scene.node_tree
src = tree.nodes["Render Layers"]
blur = tree.nodes.new("CompositorNodeBilateralblur")
blur.sigma_color = 0.05
blur.sigma_space = 2.0
tree.links.new(src.outputs["Image"], blur.inputs["Image"])
tree.links.new(src.outputs["DiffCol"], blur.inputs["Determinator"])
tree.links.new(blur.outputs[0], tree.nodes["Composite"].inputs["Image"])
before = capture()
if bpy.ops.render.render(write_still=True) != {"FINISHED"} or before != capture():
    raise ValueError("incomplete render or evaluated state changed")
before.update(
    scene=sha256(job_bytes).hexdigest(), png=sha256(output.read_bytes()).hexdigest()
)
if job_id is not None:
    before["job"] = job_id
with Path("capture.json").open("x") as stream:
    json.dump(before, stream, allow_nan=False, sort_keys=True, separators=(",", ":"))
