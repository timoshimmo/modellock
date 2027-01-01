"""Reproduce local raster references with Pillow as a second decoder."""

from hashlib import sha256
from io import BytesIO
import json

from PIL import Image

from prototype import jobs
from prototype.render import verify


def render(scene, profile):
    return jobs.still(scene, profile)[0]


def audit(source=render):
    for profile in sorted(verify.PROFILES):
        for tint in ("#436486", "#668676", "#ba684c", "#d7bc94"):
            scene = json.loads((jobs.ROOT / "importer/expected.json").read_bytes())
            (accent,) = [o for o in scene["objects"] if o["id"] == "Accent"]
            accent["color"] = tint
            png = source(scene, profile)
            expected = verify.reference(scene, profile)
            if verify.image_check(png, profile, expected)["status"] != "PASS":
                raise ValueError("diagnostic failed")
            with Image.open(BytesIO(png)) as image:
                actual = sha256(image.tobytes()).hexdigest()
                if image.mode != "RGB" or actual != expected:
                    raise ValueError("reference drift")
            print(profile, tint, actual, flush=True)


if __name__ == "__main__":
    audit()
