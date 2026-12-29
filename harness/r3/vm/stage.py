"""Read only the exact local R1 generation. Never build a supplied upload."""

import hashlib
import os
from pathlib import Path
import stat
import sys

PINS = {
    "model.ifc": (
        2773,
        "3e41b94059281f2be8e6c87ac41c4c48be8726586770972c39fa1511431e1f90",
    ),
    "model.fbx": (
        49964,
        "8ee38e0023dc1965c6850aaaecc369ee75640864798cf01a7b153dfcfedfb76f",
    ),
    "texture.png": (
        183,
        "995ec169510fcccafbb2a95ffc6f71be4afd7a27608a518dd2454cb34b1d7e5f",
    ),
}


def stage(src, dst, kind):
    names = {"ifc": ["model.ifc"], "fbx": ["model.fbx", "texture.png"]}[kind]
    files = {}
    for name in names:
        size, key = PINS[name]
        with os.fdopen(
            os.open(src / name, os.O_NOFOLLOW | os.O_NONBLOCK | os.O_RDONLY), "rb"
        ) as f:
            info = os.fstat(f.fileno())
            if (
                not stat.S_ISREG(info.st_mode)
                or info.st_nlink != 1
                or info.st_size != size
            ):
                raise ValueError("wrong input type or length")
            data = f.read(size + 1)
            if hashlib.sha256(data).hexdigest() != key:
                raise ValueError("wrong generation")
            files[name] = data
    dst.mkdir()
    for name, data in files.items():
        with (dst / name).open("xb") as out:
            out.write(data)


if __name__ == "__main__":
    stage(Path(os.environ["R3_INPUT"]), Path(sys.argv[1]), sys.argv[2])
