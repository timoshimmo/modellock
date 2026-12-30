"""One-shot offline test producer. Sign only the result computed here."""

import hashlib
import json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def encode(value):
    return json.dumps(
        value, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()


def convert(source, method):
    scale = {
        "divide": lambda mm: mm / 1000,
        "multiply": lambda mm: mm * 0.001,
        "via-cm": lambda mm: (mm / 10) / 100,
    }[method]
    for obj in source["geometry"]:
        for point in obj["vertices"]:
            point[:] = [scale(x) for x in point]
    for view in source["camera"]["views"].values():
        for row in view["world"][:3]:
            row[3] = scale(row[3])
        view["clip"] = list(map(scale, view["clip"]))
    return source


def main():
    key = Ed25519PrivateKey.generate()
    print(key.public_key().public_bytes_raw().hex(), flush=True)
    request = json.loads(input())
    source = request.pop("input")
    request["source"] = hashlib.sha256(encode(source)).hexdigest()
    model = convert(source, request["method"])
    request["converted"] = hashlib.sha256(encode(model)).hexdigest()
    print(
        json.dumps(
            dict(
                receipt=request, signature=key.sign(encode(request)).hex(), model=model
            )
        )
    )


if __name__ == "__main__":
    main()
