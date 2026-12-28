"""Read only scalar FBX 7400 records for the locally authored R07 probe.

No Blender imports, no geometry decoding, external asset resolution or decompression.
Run under lab06 worker.py. Never dispatch untrusted input to this diagnostic.
"""

from struct import unpack_from, calcsize
from pathlib import Path
import json

HEADER = b"Kaydara FBX Binary  \x00\x1a\x00" + (7400).to_bytes(4, "little")


def scalar_values(data, n):
    values = []
    pos = 0
    for _ in range(n):
        tag = chr(data[pos])
        pos += 1
        if tag == "S":
            length = unpack_from("<I", data, pos)[0]
            pos += 4
            value = data[pos : pos + length].decode()
            pos += length
        else:
            fmt = {"D": "<d", "F": "<f", "I": "<i", "L": "<q", "C": "<?", "Y": "<h"}[
                tag
            ]
            value = unpack_from(fmt, data, pos)[0]
            pos += calcsize(fmt)
        values.append(value)
    if pos != len(data):
        raise ValueError("inconsistent property byte count")
    return values


def children(data, pos, limit):
    while pos < limit:
        if pos + 13 > limit:
            raise ValueError("truncated record")
        end, count, size, length = unpack_from("<IIIB", data, pos)
        if end == 0 and data[pos : pos + 13] == bytes(13):
            return
        start = pos + 13 + length
        if not pos < start <= start + size <= end <= limit:
            raise ValueError("bad node bounds")
        key = data[pos + 13 : start].decode()
        yield key, pos, count, data[start : start + size], start + size, end
        pos = end


def records(data):
    if not data.startswith(HEADER) or len(data) > 1 << 20:
        raise ValueError("expected small binary FBX 7400")
    for root, _, _, _, begin, end in children(data, len(HEADER), len(data)):
        if root not in ("GlobalSettings", "Objects", "Connections"):
            continue
        for key, offset, n, props, b, e in children(data, begin, end):
            if key not in ("Properties70", "NodeAttribute", "Model", "C"):
                continue
            vals = scalar_values(props, n)
            if key == "C":
                if vals[0] == "OO":
                    yield key, offset, vals
                continue
            if key == "Properties70":
                tables = [(b, e)]
            else:
                if vals[-1] != "Camera":
                    continue
                yield key, offset, vals
                tables = [
                    (i, j)
                    for k, _, _, _, i, j in children(data, b, e)
                    if k == "Properties70"
                ]
            for i, j in tables:
                for k, o, n, p, _, _ in children(data, i, j):
                    if k == "P":
                        yield key + ".P", o, scalar_values(p, n)


if __name__ == "__main__":
    rows = list(records(Path("model.fbx").read_bytes()))
    Path("import.json").write_text(json.dumps(rows, allow_nan=False))
