"""Cycles CPU adapter for the isolated synthetic lab09 box benchmark only."""

from pathlib import Path
from time import perf_counter
import json
import math

import bpy
from mathutils import Matrix, Vector


def add_object(scene, name, data):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    return obj


def make_box(item, image):
    bpy.ops.mesh.primitive_cube_add(size=1, location=item["center"])
    obj = bpy.context.object
    obj.name = item["id"]
    obj.scale = item["size"]
    material = bpy.data.materials.new(item["id"])
    material.use_nodes = True
    nodes = material.node_tree.nodes
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = item["roughness"]
    shader.inputs["Metallic"].default_value = item["metallic"]
    base = shader.inputs["Base Color"]
    if item["texture"]:
        texture = nodes.new("ShaderNodeTexImage")
        texture.image = image
        texture.extension = "REPEAT"
        texture.interpolation = "Linear"
        material.node_tree.links.new(texture.outputs["Color"], base)
        # Drop the normal axis on both +/- faces, in absolute scene metres.
        mesh = obj.data
        uv = mesh.uv_layers.active.data
        for face in mesh.polygons:
            axis = max(range(3), key=lambda i: abs(face.normal[i]))
            for loop in face.loop_indices:
                point = mesh.vertices[mesh.loops[loop].vertex_index].co
                uv[loop].uv = tuple(
                    point[i] * obj.scale[i] + obj.location[i]
                    for i in range(3)
                    if i != axis
                )
    else:
        base.default_value = (*item["color"], 1)
    obj.data.materials.append(material)
    return obj


def set_camera(scene, spec):
    eye = Vector(spec["eye"])
    forward = (Vector(spec["target"]) - eye).normalized()
    right = forward.cross(Vector((0, 0, 1))).normalized()
    if not right.length:
        raise ValueError("Camera requires a nonvertical viewing direction")
    up = right.cross(forward)
    camera = add_object(scene, "Camera", bpy.data.cameras.new("Camera"))
    camera.matrix_world = Matrix((right, up, -forward)).transposed().to_4x4()
    camera.location = eye
    camera.data.sensor_fit = "HORIZONTAL"
    camera.data.angle_x = math.radians(spec["fov"])
    camera.data.clip_start = 0.001
    camera.data.clip_end = 10000
    scene.camera = camera


def bounds(obj, graph):
    evaluated = obj.evaluated_get(graph)
    points = [evaluated.matrix_world @ v.co for v in evaluated.data.vertices]
    return [[op(p[i] for p in points) for i in range(3)] for op in (min, max)]


def main():
    start = perf_counter()
    job = json.loads(Path("job.json").read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    render = scene.render
    render.engine = "CYCLES"
    render.resolution_x = job["width"]
    render.resolution_y = job["height"]
    render.resolution_percentage = 100
    render.image_settings.file_format = "OPEN_EXR"
    render.image_settings.color_mode = "RGB"
    render.image_settings.color_depth = "16"
    render.image_settings.exr_codec = "ZIP"
    render.filepath = str(Path("raw.exr").resolve())
    scene.view_settings.view_transform = "Standard"
    cycles = scene.cycles
    cycles.device = "CPU"
    cycles.samples = job["spp"]
    cycles.seed = job["seed"]
    cycles.max_bounces = 4
    cycles.pixel_filter_type = "BOX"
    cycles.use_denoising = False
    cycles.use_adaptive_sampling = False
    cycles.sample_clamp_direct = cycles.sample_clamp_indirect = 0.0

    scene.world = bpy.data.worlds.new("Uniform")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (1, 1, 1, 1)
    background.inputs["Strength"].default_value = job["world"]
    for item in job["lights"]:
        light = bpy.data.lights.new("Point", "POINT")
        light.energy = item["power"]
        light.shadow_soft_size = 0
        add_object(scene, "Point", light).location = item["position"]

    image = None
    if any(item["texture"] for item in job["boxes"]):
        image = bpy.data.images.load(str(Path("texture.png").resolve()))
        image.colorspace_settings.name = "sRGB"
    objects = {item["id"]: make_box(item, image) for item in job["boxes"]}
    if len(objects) != len(job["boxes"]):
        raise ValueError("Duplicate object ID")
    set_camera(scene, job["camera"])
    graph = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera.evaluated_get(graph)
    result = {
        "bounds": {key: bounds(obj, graph) for key, obj in objects.items()},
        "sensor": [list(row) for row in camera.matrix_world],
        "fov": math.degrees(camera.data.angle_x),
        "version": bpy.app.version_string,
        "engine": render.engine,
        "device": cycles.device,
        "spp": cycles.samples,
        "seed": cycles.seed,
        "max_bounces": cycles.max_bounces,
        "filter": cycles.pixel_filter_type,
        "resolution": [render.resolution_x, render.resolution_y],
    }
    ready = perf_counter()
    if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
        raise RuntimeError("Cycles did not finish")
    result.update(prep_s=ready - start, render_s=perf_counter() - ready)
    Path("result.json").write_text(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
