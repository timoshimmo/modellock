"""Private five-view Quick Preview review rehearsal. No eligibility or sharing."""

from hashlib import sha256
from io import BytesIO
import json
import re
from unicodedata import normalize
from pathlib import Path
import secrets
import sys

from PIL import Image, PngImagePlugin
from harness.r8.blind.packet import (
    ENGINES,
    FIELDS,
    SLOTS,
    document,
    read,
    require,
    save,
)

SOURCE = Path(__file__).resolve().parents[2] / "r10/views"
PLATE = "d83d1b572a15124298426824efc8596dc65c2241843907ac785c042408b10394"
REPORT = "d9e8222a338e565958c184658689a31fe9b6416dcb22257d8e07482afd91944c"
VIEWS = ("FX01", "FX02", "FX03", "FX04A", "FX04B")
COUNT = len(VIEWS) * len(ENGINES)


def digest(data):
    return sha256(data).hexdigest()


def inventory():
    report = document(SOURCE / "evidence.json", REPORT)
    data = read(SOURCE / "raw.png", 5 * 1024 * 1024)
    require(digest(data) == report["plates"]["raw"] == PLATE)
    require(report["approval"] == "PENDING" and report["delivery"] == "BLOCKED")
    result = {}
    with Image.open(BytesIO(data)) as plate:
        require(
            plate.mode == "RGB"
            and plate.size == (1280, 1800)
            and plate.info["srgb"] == 0
        )
        for i, view in enumerate(VIEWS):
            for j, engine in enumerate(ENGINES):
                tile = plate.crop((640 * j, 360 * i, 640 * (j + 1), 360 * (i + 1)))
                # Recreate the image without ancillary metadata, preserving sRGB intent.
                fresh = Image.frombytes("RGB", tile.size, tile.tobytes())
                info = PngImagePlugin.PngInfo()
                info.add(b"sRGB", b"\0")
                buf = BytesIO()
                fresh.save(buf, format="PNG", pnginfo=info)
                with Image.open(buf) as check:
                    require(
                        check.info == {"srgb": 0} and check.tobytes() == tile.tobytes()
                    )
                result[f"{view}-{engine}"] = buf.getvalue()
    require(len(set(result.values())) == COUNT)
    return result


def prepare(root):
    images = inventory()
    root.mkdir(mode=0o700)
    rng = secrets.SystemRandom()
    index = {}
    for slot in SLOTS:
        folder = root / slot
        folder.mkdir(mode=0o700)
        rows = []
        assignments = {}
        for view in rng.sample(VIEWS, len(VIEWS)):
            pair = secrets.token_hex(16)
            for engine in rng.sample(ENGINES, len(ENGINES)):
                label = f"{view}-{engine}"
                token = secrets.token_hex(16)
                data = images[label]
                with (folder / (token + ".png")).open("xb") as f:
                    f.write(data)
                assignments[token] = dict(pair=pair, label=label, sha256=digest(data))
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
        index[slot] = assignments
    return save(root / "private.json", dict(report=REPORT, plate=PLATE, slots=index))


def summary():
    images = inventory()
    return dict(
        plate=PLATE,
        report=REPORT,
        profile="Quick Preview",
        views=list(VIEWS),
        candidates=len(images),
        reviewers_required=len(SLOTS),
        dimensions=list(FIELDS),
        tile_set=digest("".join(sorted(map(digest, images.values()))).encode()),
        human_returns=0,
        review="NOT_RUN",
        delivery="BLOCKED",
    )


def validate(root, index_pin, receipts):
    """Receipts by slot are independent (reviewer reference, returned sheet SHA-256)."""
    require(not root.is_symlink())
    manifest = document(root / "private.json", index_pin)
    require(set(manifest) == {"report", "plate", "slots"})
    require(manifest["report"] == REPORT and manifest["plate"] == PLATE)
    index = manifest["slots"]
    images = inventory()
    require(set(index) == set(receipts) == set(SLOTS))
    readers = set()
    assignments = set()
    pair_ids = set()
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
        require(len(index[slot]) == len(sheet["candidates"]) == COUNT)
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
            require(set(expected) == {"pair", "label", "sha256"})
            require(
                expected["pair"] == row["pair"]
                and re.fullmatch("[0-9a-f]{32}", row["pair"])
            )
            name = expected["label"]
            require(name in images and slot not in results[name])
            require(sha256(images[name]).hexdigest() == expected["sha256"])
            require(read(folder / (token + ".png"), 1024 * 1024) == images[name])
            groups.setdefault(row["pair"], []).append(name)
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
        require(not pair_ids.intersection(groups))
        pair_ids.update(groups)
        require(
            sorted(sorted(v) for v in groups.values())
            == [[f"{view}-{engine}" for engine in ENGINES] for view in VIEWS]
        )
    require(len(readers) == 2)
    diff = {
        name: [f for f in FIELDS if pair["A"][f] != pair["B"][f]]
        for name, pair in results.items()
    }
    return dict(disagreements=diff, review="ADJUDICATION_PENDING", delivery="BLOCKED")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(json.dumps(summary(), sort_keys=True, indent=2))
    else:
        print(prepare(Path(sys.argv[1])))
