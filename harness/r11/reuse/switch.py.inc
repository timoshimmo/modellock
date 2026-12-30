# Appended to the pinned R10 scene builder within the isolated lab worker.
params = mi.traverse(sensor)
records = []
for index, view_job in enumerate(json.loads(Path("views.json").read_text())):
    if index:
        params["to_world"] = mi.Transform4f(
            T.look_at(origin=view_job["eye"], target=view_job["target"], up=[0, 0, 1])
        )
        params.update()
    before = capture()
    image = mi.render(world, spp=job["samples"], seed=job["seeds"][0])
    mi.Bitmap(image).convert(
        mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.Float16, False
    ).write(f"{index}.exr")
    if before != capture():
        raise ValueError("camera or mesh drift")
    records.append(before)
Path("captures.json").write_text(json.dumps(records, allow_nan=False))
