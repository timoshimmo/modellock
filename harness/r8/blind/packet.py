"""Local R8 pair masking. The private index and score receipts stay with QA."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import secrets
import struct
import sys
from unicodedata import normalize
import zlib

from PIL import Image

QUALITY = Path(__file__).resolve().parents[1] / "quality"
ENGINES = ("cycles", "mitsuba")
SLOTS = ("A", "B")
PROFILES = ("24", "192")
FIELDS = (
    "material_uv",
    "lighting_shadow",
    "reflection_transparency",
    "detail_noise",
    "colour",
)


def require(ok):
    if not ok:
        raise ValueError("incomplete or inconsistent review evidence")


def unique(entries):
    obj = dict(entries)
    require(len(obj) == len(entries))
    return obj


def read(path, limit):
    require(
        path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= limit
    )
    with path.open("rb") as f:
        data = f.read(limit + 1)
    require(len(data) <= limit)
    return data


def document(path, pin):
    raw = read(path, 32768)
    require(sha256(raw).hexdigest() == pin)
    return json.loads(raw.decode("utf8"), object_pairs_hook=unique)


def save(path, obj):
    data = (json.dumps(obj, indent=2) + "\n").encode()
    with path.open("xb") as f:
        f.write(data)
    return sha256(data).hexdigest()


def inventory():
    result = {}
    for engine in ENGINES:
        for spp in PROFILES:
            label = f"{engine}-{spp}"
            data = read(QUALITY / (label + ".png"), 1024 * 1024)
            require(data.startswith(b"\x89PNG\r\n\x1a\n"))
            pos = 8
            chunks = []
            while pos + 12 <= len(data):
                size, kind = struct.unpack_from(">I4s", data, pos)
                end = pos + 8 + size
                require(end + 4 <= len(data))
                require(
                    zlib.crc32(data[pos + 4 : end])
                    == struct.unpack_from(">I", data, end)[0]
                )
                chunks.append(kind)
                pos = end + 4
            require(
                pos == len(data)
                and re.fullmatch(b"IHDR(?:IDAT)+IEND", b"".join(chunks))
            )
            with Image.open(BytesIO(data)) as im:
                require(im.mode == "RGB" and im.size == (288, 192))
                im.load()
            result[label] = data
    require(len(set(result.values())) == 4)
    return result


def prepare(root):
    """Create once, return a manifest digest for independent storage."""
    images = inventory()
    root.mkdir(mode=0o700)
    rng = secrets.SystemRandom()
    index = {}
    for slot in SLOTS:
        folder = root / slot
        folder.mkdir(mode=0o700)
        key = {}
        rows = []
        for engine in rng.sample(ENGINES, 2):
            pair = secrets.token_hex(8)
            for profile in rng.sample(PROFILES, 2):
                token = secrets.token_hex(16)
                label = f"{engine}-{profile}"
                data = images[label]
                with (folder / (token + ".png")).open("xb") as f:
                    f.write(data)
                key[token] = dict(
                    pair=pair, label=label, sha256=sha256(data).hexdigest()
                )
                rows.append(
                    dict(
                        pair=pair,
                        token=token,
                        scores=dict.fromkeys(FIELDS),
                        defect_ref="",
                        limitations="",
                    )
                )
        save(folder / "sheet.json", dict(candidates=rows))
        index[slot] = key
    return save(root / "private.json", index)


def validate(root, index_pin, receipts):
    """Receipts by slot are independent (reviewer reference, returned sheet SHA-256)."""
    index = document(root / "private.json", index_pin)
    images = inventory()
    require(set(index) == set(receipts) == set(SLOTS))
    readers = set()
    assignments = set()
    results = {name: {} for name in images}
    for slot in SLOTS:
        actor, pin = receipts[slot]
        require(type(actor) is str and actor.isprintable() and actor.strip())
        identity = normalize("NFKC", actor).strip().casefold()
        require(
            identity not in {"unknown", "pending", "tbd", "none", "n/a", "unassigned"}
        )
        readers.add(identity)
        folder = root / slot
        require(not folder.is_symlink())
        require(
            {p.name for p in folder.iterdir()}
            == {"sheet.json"} | {token + ".png" for token in index[slot]}
        )
        sheet = document(folder / "sheet.json", pin)
        require(set(sheet) == {"candidates"} and type(sheet["candidates"]) is list)
        require(len(index[slot]) == len(sheet["candidates"]) == 4)
        groups = {}
        for row in sheet["candidates"]:
            require(
                set(row) == {"pair", "token", "scores", "defect_ref", "limitations"}
            )
            token = row["token"]
            require(type(token) is str and re.fullmatch("[0-9a-f]{32}", token))
            require(token in index[slot] and token not in assignments)
            assignments.add(token)
            expected = index[slot][token]
            require(
                expected["pair"] == row["pair"]
                and re.fullmatch("[0-9a-f]{16}", row["pair"])
            )
            name = expected["label"]
            require(name in images and slot not in results[name])
            require(sha256(images[name]).hexdigest() == expected["sha256"])
            require(read(folder / (token + ".png"), 1024 * 1024) == images[name])
            groups.setdefault(row["pair"], []).append(name.split("-")[0])
            scores = row["scores"]
            require(type(scores) is dict and set(scores) == set(FIELDS))
            require(all(type(v) is int and 0 <= v <= 3 for v in scores.values()))
            require(
                all(
                    type(row[k]) is str and row[k].isprintable()
                    for k in ("defect_ref", "limitations")
                )
            )
            if min(scores.values()) < 3:
                require(row["defect_ref"].strip())
            results[name][slot] = scores
        require(sorted(sorted(v) for v in groups.values()) == [[e, e] for e in ENGINES])
    require(len(readers) == 2)
    diff = {
        name: [f for f in FIELDS if pair["A"][f] != pair["B"][f]]
        for name, pair in results.items()
    }
    return dict(disagreements=diff, review="ADJUDICATION_PENDING", delivery="BLOCKED")


if __name__ == "__main__":
    print(prepare(Path(sys.argv[1])))
