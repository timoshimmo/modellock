"""Original generated controls in metres. No external scene input."""

from itertools import product
from harness.r7.assurance.bind import bind, inputs
from harness.r7.render.trial import f, digest

VIEWS = ("FX01", "FX02", "FX03", "FX04A", "FX04B", "omitted")
ENGINES = ("cycles", "mitsuba")


def scene(view):
    if view not in VIEWS:
        raise ValueError("view")
    job = bind(*inputs())
    job.update(
        samples=16, resolution=[640, 360], seeds=[710], view=view, sky=0, extras=[]
    )
    if view == "FX02":
        return job
    objects = job["objects"] = {}
    mats = job["swatches"] = {}

    def paint(name, rgb, rough=0.55, metal=0):
        mats[name] = dict(color=rgb, roughness=rough, metallic=metal, texture="")

    def box(name, lo, hi, material="stone"):
        if (
            name in objects
            or material not in mats
            or any(a >= b for a, b in zip(lo, hi))
        ):
            raise ValueError("box")
        corners = [
            [f((lo, hi)[b][i]) for i, b in enumerate(bits)]
            for bits in product((0, 1), repeat=3)
        ]
        vertices = []
        faces = []
        for idx in [
            (0, 4, 5, 1),
            (2, 3, 7, 6),
            (0, 1, 3, 2),
            (4, 6, 7, 5),
            (0, 2, 6, 4),
            (1, 5, 7, 3),
        ]:
            n = len(vertices)
            vertices.extend(corners[i] for i in idx)
            faces.extend([[n, n + 1, n + 2], [n, n + 2, n + 3]])
        objects[name] = dict(
            vertices=vertices,
            faces=faces,
            material=material,
            uv=[[0, 0], [1, 0], [1, 1], [0, 1]] * 6,
        )

    paint("stone", [0.58, 0.58, 0.58])
    box("floor", [-8, -1, -0.2], [14, 10, 0])
    if view == "FX01":
        for i in range(5):
            box(f"step{i}", [0.5 + i, 2, 0], [1.5 + i, 3, 0.45 + i * 0.4])
        box("back", [-6, 5, 0], [12, 5.2, 6])
        return job
    paint("walnut", [0.31, 0.116, 0.047], 0.39)
    paint("brass", [0.74, 0.45, 0.17], 0.24, 1)
    paint("teal", [0.025, 0.16, 0.14])
    paint("chalk", [0.83, 0.77, 0.65])
    paint("clay", [0.54, 0.13, 0.048])
    if view in ("FX03", "omitted"):
        job.update(sky=0.003, lamp=[-12, -4, 12], watts=72, light=[1, 0.86, 0.65])
        box("plinth", [-1, 3, 0], [7, 6, 0.28])
        box("facade", [-0.7, 4.7, 0.28], [6.7, 5, 2.9], "teal")
        box("canopy", [-1, 3, 2.9], [7, 6, 3.15], "chalk")
        for i in range(9):
            x = -0.8 + i * 0.92
            box(f"post{i}", [x, 3.1, 0.28], [x + 0.12, 3.25, 2.9], "walnut")
        for i in range(13):
            x = 2 + i * 0.15
            box(f"lath{i}", [x, 4.58, 0.28], [x + 0.07, 4.7, 2.9], "clay")
        if view != "omitted":
            box("caster", [-2, 0.2, 0], [-0.4, 0.6, 4.2])
        return job
    job.update(lamp=[3, 2.6, 2.85], extras=[[1, 3.5, 2.7], [5, 3.5, 2.7], [3, 1, 2.6]])
    if view == "FX04B":
        job.update(eye=[4, 0.25, 1.25], target=[4, 3.25, 1.25])
    box("rear", [0, 4, 0], [6, 4.2, 3.2], "teal")
    box("lid", [0, 0, 3.2], [6, 4.2, 3.3], "chalk")
    box("west", [-0.2, 0, 0], [0, 4, 3.2], "chalk")
    box("east", [6, 0, 0], [6.2, 4, 3.2], "chalk")
    for i in range(32):
        x = 0.1 + i * 0.185
        box(f"rib{i}", [x, 3.91, 0], [x + 0.08, 4, 3.2], "walnut")
    box("panel", [1.65, 3.8, 0.68], [4.35, 3.91, 2.72], "chalk")
    for i in range(7):
        x = 1.82 + i * 0.34
        box(
            f"inlay{i}",
            [x, 3.76, 0.82],
            [x + 0.28, 3.8, 2.58 - abs(i - 3) * 0.31],
            ["teal", "clay", "brass"][i % 3],
        )
    box("base", [0.4, 3, 0], [5.6, 3.65, 0.52], "walnut")
    box("top", [0.35, 2.95, 0.52], [5.65, 3.7, 0.58], "chalk")
    for i in range(8):
        x = 0.44 + i * 0.64
        box(f"drawer{i}", [x, 2.97, 0.05], [x + 0.61, 3, 0.47], "teal")
        box(f"handle{i}", [x + 0.2, 2.94, 0.35], [x + 0.41, 2.97, 0.38], "brass")
    return job


def key(job):
    return digest(job)
