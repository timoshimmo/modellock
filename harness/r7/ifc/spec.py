"""Original synthetic room subset. Coordinates in right-handed Z-up metres."""

from hashlib import sha256
from pathlib import Path
import json
import itertools
import struct

HERE = Path(__file__).resolve().parent
PIN = "cdb5ce6d0a37919e598d7ba199aa2f0822a50699550b3e37cc2058c57d119a76"
# product order: z fastest, x slowest. All triangles oriented outwards.
FACES = [
    (0, 1, 3),
    (0, 3, 2),
    (4, 6, 7),
    (4, 7, 5),
    (0, 4, 5),
    (0, 5, 1),
    (2, 3, 7),
    (2, 7, 6),
    (0, 2, 6),
    (0, 6, 4),
    (1, 5, 7),
    (1, 7, 3),
]


def design(case):
    data = (HERE.parents[1] / "r6/oracle/evidence.json").read_bytes()
    if sha256(data).hexdigest() != PIN:
        raise ValueError("unreviewed design")
    return json.loads(data)["designs"][case]


def vertices(d, name):
    p = d["points"]
    return [
        [x / 1000 for x in xyz]
        for xyz in itertools.product(
            *zip(p[name + ".min"], p[name + ".max"], strict=True)
        )
    ]


def single(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def swatch(rgb):
    return [
        single(
            (c / 255) / 12.92
            if c / 255 <= 0.04045
            else ((c / 255 + 0.055) / 1.055) ** 2.4
        )
        for c in rgb
    ]
