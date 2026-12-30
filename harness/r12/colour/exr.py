"""Strict EXR format diagnostic for trusted local MODELLOCK frames only."""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile

import numpy as np
import OpenEXR as exr


# Red, green, blue and D65 xy. The EXR chromaticities attribute uses float32.
XY = tuple(
    map(float, np.float32([0.640, 0.330, 0.300, 0.600, 0.150, 0.060, 0.3127, 0.3290]))
)
SIZES = {"cycles": (1080, 1920, 3), "mitsuba": (1080, 1920, 3), "fixture": (4, 8, 3)}
SPACE = "scene-linear RGB / Rec.709 primaries / D65"


def require(ok):
    if not ok:
        raise ValueError("blocked EXR format observation")


def metadata(pixels, job_hash, engine, spp):
    require(exr.__version__ == "3.3.7")
    require(isinstance(job_hash, str) and re.fullmatch("[0-9a-f]{64}", job_hash))
    require(type(spp) is int and 0 < spp <= 2**31 - 1)
    require(engine in SIZES and isinstance(pixels, np.ndarray))
    require(pixels.shape == SIZES[engine] and pixels.dtype == np.float16)
    require(np.isfinite(pixels).all() and pixels.min() >= 0 and pixels.any())
    return dict(
        type=exr.scanlineimage,
        compression=exr.ZIP_COMPRESSION,
        chromaticities=XY,
        modellockColour=SPACE,
        modellockDelivery="BLOCKED",
        modellockJobSHA256=job_hash,
        modellockRGB16SHA256=sha256(
            pixels.astype("<f2", copy=False).tobytes()
        ).hexdigest(),
        modellockEngine=engine,
        modellockSamples=spp,
        modellockWidth=pixels.shape[1],
        modellockHeight=pixels.shape[0],
    )


def verify(path, pixels, job_hash, engine, spp):
    expected = metadata(pixels, job_hash, engine, spp)
    path = Path(path)
    require(path.is_file() and not path.is_symlink())
    image = exr.File(str(path), separate_channels=True)
    require(len(image.parts) == 1)
    header = image.header()
    require(
        set(header)
        == set(expected)
        | {
            "channels",
            "dataWindow",
            "displayWindow",
            "lineOrder",
            "name",
            "pixelAspectRatio",
            "screenWindowCenter",
            "screenWindowWidth",
        }
    )
    for name, value in expected.items():
        require(type(header[name]) is type(value) and header[name] == value)
    require(header["lineOrder"] == exr.INCREASING_Y and header["name"] == "Part0")
    require(header["pixelAspectRatio"] == header["screenWindowWidth"] == 1.0)
    require(np.array_equal(header["screenWindowCenter"], [0, 0]))
    h, w, _ = pixels.shape
    for window in ("displayWindow", "dataWindow"):
        require(np.array_equal(header[window], [[0, 0], [w - 1, h - 1]]))
    channels = image.channels()
    require(set(channels) == set("RGB"))
    for index, name in enumerate("RGB"):
        channel = channels[name]
        require(
            channel.type() == exr.HALF and channel.xSampling == channel.ySampling == 1
        )
        require(not channel.pLinear and channel.pixels.shape == (h, w))
        require(channel.pixels.tobytes() == pixels[:, :, index].tobytes())
    return dict(
        job=job_hash,
        engine=engine,
        spp=spp,
        width=w,
        height=h,
        colour=SPACE,
        chromaticities=list(XY),
        rgb16=expected["modellockRGB16SHA256"],
        exr_sha256=sha256(path.read_bytes()).hexdigest(),
        delivery="BLOCKED",
        openexr=exr.__version__,
    )


def write(path, pixels, job_hash, engine, spp):
    """Validate in private scratch and link exclusively only after exact readback."""
    path = Path(path)
    header = metadata(pixels, job_hash, engine, spp)
    with tempfile.TemporaryDirectory(dir=path.parent) as scratch:
        candidate = Path(scratch) / "control.exr"
        exr.File(header, {"RGB": np.ascontiguousarray(pixels)}).write(str(candidate))
        candidate.chmod(0o600)
        result = verify(candidate, pixels, job_hash, engine, spp)
        os.link(candidate, path)
        return result


def fixture():
    pixels = np.arange(96, dtype=np.float16).reshape(4, 8, 3) / np.float16(16)
    pixels[0, 0] = [-0.0, np.finfo(np.float16).smallest_subnormal, 1.0]
    return pixels, sha256(b"MODELLOCK R12 RGB ramp v1").hexdigest(), "fixture", 1


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as root:
        print(
            json.dumps(
                write(Path(root) / "ramp.exr", *fixture()), sort_keys=True, indent=2
            )
        )
