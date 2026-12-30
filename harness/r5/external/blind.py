"""Prepare blinded review IDs offline. The custodian keeps the key private."""

import csv
import json
from pathlib import Path
import secrets
import sys

FIELDS = (
    "material_uv",
    "lighting_shadow",
    "reflection_transparency",
    "detail_noise",
    "colour",
)


def prepare(folder):
    folder.mkdir(mode=0o700)
    evidence = json.loads(
        (Path(__file__).resolve().parents[1] / "appearance/evidence.json").read_text()
    )
    key = {}
    for name in ("reviewer1", "reviewer2"):
        with (folder / (name + ".csv")).open("x") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["candidate", *FIELDS, "defect_reference", "limitations"])
            rows = []
            for variant in ("authoredCoat", "importedCoat"):
                candidates = []
                for engine, data in evidence["engines"].items():
                    token = secrets.token_hex(12)
                    key[token] = dict(
                        reviewer=name,
                        engine=engine,
                        variant=variant,
                        rgb16=data[variant]["rgb16"],
                    )
                    candidates.append([token] + [""] * 7)
                secrets.SystemRandom().shuffle(candidates)
                rows.append(candidates)
            secrets.SystemRandom().shuffle(rows)
            for pair in rows:
                w.writerows(pair)
    (folder / "private.json").write_text(json.dumps(key, sort_keys=True, indent=2))
    return key


def compare(key, returns):
    """No averaging or grade. Returns paired disagreements for adjudication."""
    if len(key) != 8 or set(returns) != set(key):
        raise ValueError("incomplete")
    scores = {}
    for token, meta in key.items():
        row = returns[token]
        if row.keys() != set(FIELDS) or any(
            type(n) is not int or not 0 <= n <= 3 for n in row.values()
        ):
            raise ValueError("score")
        k = meta["rgb16"]
        scores.setdefault(k, {})[meta["reviewer"]] = row
    if len(scores) != 4 or any(
        set(pair) != {"reviewer1", "reviewer2"} for pair in scores.values()
    ):
        raise ValueError("pairing")
    return {
        k: [f for f in FIELDS if v["reviewer1"][f] != v["reviewer2"][f]]
        for k, v in scores.items()
    }


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
