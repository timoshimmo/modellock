"""Original procedural architectural controls. No external assets."""

import numpy as np
from PIL import Image

VIEWS = ["FX01", "FX02", "FX03", "FX04a", "FX04b"]
PROFILES = {
    "draft": (320, 180, 4),
    "preview": (640, 360, 16),
    "final": (1920, 1080, 128),
}


def texture(path):
    rng = np.random.default_rng(1901)
    y, x = np.indices((1024, 1024))
    plank = y // 128
    grain = np.sin(y * 0.9 + np.sin(0.009 * x) * 2 + np.sin(y * 0.12) * 1.2)
    t = 1 + 0.06 * grain + 0.07 * rng.normal(size=x.shape) + 0.13 * np.cos(plank * 5)
    t[(y % 128 < 3) | ((x + plank * 317) % 1024 < 3)] = 0.24
    Image.fromarray(
        np.clip(t[:, :, None] * [202, 151, 108], 0, 255).astype("uint8")
    ).save(path)


def job(view, profile, seed):
    if view not in VIEWS:
        raise ValueError(view)
    w, h, spp = PROFILES[profile]
    boxes = []
    lights = []
    stone = [0.65, 0.63, 0.58]
    dark = [0.045, 0.065, 0.08]
    blue = [0.04, 0.19, 0.27]
    warm = [0.72, 0.21, 0.07]

    def box(name, c, size, color=stone, r=0.55, m=0, t=False):
        boxes.append(
            dict(
                id=name,
                center=c,
                size=size,
                color=color,
                roughness=r,
                metallic=m,
                texture=t,
            )
        )

    def lamp(x, y, z, power):
        lights.append(dict(position=[x, y, z], power=power))

    def camera(eye, target, fov):
        return dict(eye=eye, target=target, fov=fov)

    world = 0.14
    if view == "FX01":
        cam = camera([6, -8, 5], [0, 0, 1.2], 45)
        box("plinth", [0, 0, -0.12], [7, 5, 0.24])
        for i in range(5):
            box("pier" + str(i), [i - 2, 0, 1.4], [0.25, 1.6, 2.8])
        box("cap", [0, 0, 2.9], [5.5, 2, 0.2])
        lamp(-3, -4, 6, 800)
    elif view == "FX02":
        cam = camera([2.25, -5.3, 1.9], [0, 0.6, 1.18], 60)
        world = 0.28
        box("oak", [0, 0, -0.1], [9, 10, 0.2], t=True)
        box("rear", [0, 3, 1.9], [9, 0.22, 3.8])
        box("ceiling", [0, 0, 3.85], [9, 8, 0.15])
        box("side", [4, 0, 1.9], [0.2, 6, 3.8])
        for i in range(12):
            box("screen" + str(i), [-3.6, i * 0.41 - 2, 1.9], [0.2, 0.075, 3.8], t=True)
        for i in range(3):
            box(
                "panel" + str(i),
                [i * 1.27 - 1.27, 2.84, 2.1],
                [1.18, 0.05, 1.42],
                [dark, warm, blue][i],
            )
            box(
                "cushion" + str(i),
                [i * 1.25 - 1.25, 1.44, 0.45],
                [1.2, 1.2, 0.36],
                blue,
            )
        box("sofa", [0, 1.44, 0.2], [3.8, 1.3, 0.34], dark)
        box("back", [0, 2, 0.83], [3.78, 0.25, 0.7], blue)
        box("rug", [0, -0.38, 0.02], [4.7, 2.55, 0.04], [0.39, 0.31, 0.25])
        box("table", [0, -0.39, 0.42], [2.6, 1, 0.1], t=True)
        for i in [-1, 1]:
            box("leg" + str(i), [i, -0.39, 0.2], [0.12, 0.82, 0.4], dark)
        for i in range(4):
            box(
                "swatch" + str(i),
                [0.45 * i - 0.7, -0.4, 0.62],
                [0.28, 0.28, 0.30],
                [0.88, 0.61, 0.25],
                0.08 + 0.24 * i,
                1,
            )
        lamp(-2, -1, 2.9, 115)
        lamp(2.7, 0.4, 3, 80)
    elif view == "FX03":
        cam = camera([8, -12, 5], [0, 0, 1.3], 49)
        world = 0.34
        lamp(-8, -9, 15, 7200)
        box("ground", [0, 0, -0.1], [90, 90, 0.2], [0.3, 0.38, 0.23])
        box("base", [0, 0, 0.12], [10, 6, 0.24])
        box("core", [0, 0.7, 1.8], [7, 3, 3.3], dark)
        box("cantilever", [0, 0, 3.6], [10, 5.6, 0.36])
        for i in range(10):
            box(
                "batten" + str(i),
                [-3.9 + i * 0.38, -2.2, 1.8],
                [0.16, 0.55, 3.28],
                t=True,
            )
        box("post", [4, -2, 1.8], [0.23, 0.23, 3.3])
        box("offscreen", [-10, -5, 4], [3, 4, 8])
        for i in range(9):
            box("skyline" + str(i), [-22 + i * 4, 19, 2], [3, 4, 4 + i % 4], stone)
    else:
        cam = (
            camera([7, -10, 6], [0, 1, 1], 55)
            if view.endswith("a")
            else camera([-5, -6, 2.8], [0, 1, 1], 65)
        )
        world = 0.07
        box("floor", [0, 0, -0.1], [18, 18, 0.2], t=True)
        for i in range(12):
            for j in range(8):
                height = 0.4 + ((i * 7 + j * 17) % 11) * 0.20
                box(
                    f"block{i}_{j}",
                    [i - 0.5 * 11, j - 2, height / 2],
                    [0.67, 0.67, height],
                    [blue, stone, warm][(i + j) % 3],
                    0.12 + (j % 4) * 0.23,
                    int(i % 3 == 0),
                    i % 4 == 1,
                )
        for i in range(4):
            for j in range(3):
                lamp(i * 3 - 4.5, j * 3 - 2, 3.7, 70)
    return dict(
        boxes=boxes,
        lights=lights,
        camera=cam,
        world=world,
        width=w,
        height=h,
        spp=spp,
        seed=seed,
    )
