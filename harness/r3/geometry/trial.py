"""E09-09. Reconcile R1 with a simulated, separately retained execution trace."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path

from harness.r2.calibration import calibrate as r2

replay = r2.replay
lab = replay.lab
ROOT = Path(__file__).resolve().parents[2]
PINS = {
    **r2.PINS,
    "r2/calibration/calibrate.py": "005021d59769a1b5e75a485b12bc166eea64e634a88c9c05018dc684b5f59397",
    "r2/calibration/evidence.json": "769f4ae7e165b9c7ddf52eeecb5e5828a7aa3c5a5a5ea4678e1a48df0adc7356",
}
METHODS = {
    "divide": lambda mm: mm / 1000,
    "multiply": lambda mm: mm * 0.001,
    "via-cm": lambda mm: mm / 10 / 100,
}
DIMS = ("geometry", "camera")


def capture(base, name, fmt, method, attempt, transform=None):
    """Synthetic producer. Record conversion output *before* any downstream work."""
    child = r2.snapshot(name, fmt, METHODS[method])
    child["baseline"] = deepcopy(base["baseline"])
    receipt = dict(
        attempt=attempt,
        manifest=lab.digest(lab.manifest(base)),
        source=base["source"]["sha256"],
        generator=PINS["r2/calibration/calibrate.py"],
        method=method,
        converted=lab.digest(child),
        downstream=transform is not None,
    )
    if transform is not None:
        transform(child["scene"])
    receipt["output"] = lab.digest(child)
    return child, receipt


def diagnose(base, child, receipt, *, pin, anchor, attempt):
    """Anchor and expected attempt are supplied out of band by the lab controller."""
    blocked = dict.fromkeys(DIMS, "BLOCKED")
    try:
        raw = replay.compare(base, child, pinned=pin)
        if (
            not receipt
            or not attempt
            or lab.digest(receipt) != anchor
            or receipt["attempt"] != attempt
        ):
            return blocked
        name, fmt = base["scene"]["name"], base["source"]["format"]
        if base != r2.snapshot(name, fmt, METHODS["divide"]):
            return blocked
        reference = r2.snapshot(name, fmt, METHODS[receipt["method"]])
        converted = dict(reference, baseline=base["baseline"])
        if (
            receipt["manifest"] != pin
            or receipt["source"] != base["source"]["sha256"]
            or receipt["generator"] != PINS["r2/calibration/calibrate.py"]
            or receipt["converted"] != lab.digest(converted)
            or receipt["output"] != lab.digest(child)
            or type(receipt["downstream"]) is not bool
            or receipt["downstream"] != (receipt["converted"] != receipt["output"])
            or child["baseline"] != base["baseline"]
        ):
            return blocked
        # A diagnostic shadow reference only. Never replace the immutable baseline.
        shadow = replay.compare(
            reference,
            dict(child, baseline=reference["baseline"]),
            pinned=lab.digest(lab.manifest(reference)),
        )
        if raw["delivery"] != "BLOCKED" or shadow["delivery"] != "BLOCKED":
            return blocked
        result = {}
        for dim in DIMS:
            a, b = raw["comparison"][dim], shadow["comparison"][dim]
            if "BLOCKED" in (a, b):
                result[dim] = "BLOCKED"
            elif b == "SAME" and receipt["downstream"]:
                # No downgrades on mixed conversion and unexplained edits.
                result[dim] = "BLOCKED" if a == "CHANGED" else "SAME"
            else:
                result[dim] = b
        return result
    except (KeyError, ValueError, TypeError, IndexError, OverflowError, AttributeError):
        return blocked


def thicken(scene):
    for v in scene["meshes"][0]["vertices"]:
        if v[2]:
            v[2] = math.nextafter(v[2], math.inf)


def slide(scene):
    for k in ("world", "local"):
        scene["objects"][2][k][7] += 0.001


def near(scene):
    c = scene["cameras"][0]
    c["clip_start"] = math.nextafter(c["clip_start"], math.inf)


def open_shell(scene):
    scene["meshes"][0]["faces"].pop()


def challenges(base, name, fmt, pin):
    attempt = "challenge-1"
    child, r = capture(base, name, fmt, "multiply", attempt)
    anchor = lab.digest(r)
    edited, post = capture(base, name, fmt, "multiply", attempt, near)
    same_value, other = capture(base, name, fmt, "divide", attempt, near)
    # The near plane field alone is indistinguishable.
    if same_value["scene"]["cameras"] != child["scene"]["cameras"]:
        raise ValueError("ambiguity control changed")
    for label, candidate, proof, expected_anchor in [
        ("missing", child, None, anchor),
        (
            "unobservable-step",
            child,
            dict(r, downstream=True),
            lab.digest(dict(r, downstream=True)),
        ),
        ("swapped-receipt", same_value, r, anchor),
        ("stale-attempt", child, r, anchor),
        ("rewritten-method", child, dict(r, method="divide"), anchor),
        ("unrecorded-post-edit", edited, r, anchor),
        (
            "false-conversion-only",
            edited,
            dict(post, downstream=False),
            lab.digest(dict(post, downstream=False)),
        ),
        (
            "wrong-source",
            child,
            dict(r, source="0" * 64),
            lab.digest(dict(r, source="0" * 64)),
        ),
        ("post-edit", edited, post, lab.digest(post)),
        ("ambiguous-near", same_value, None, lab.digest(other)),
    ]:
        actual = diagnose(
            base,
            candidate,
            proof,
            pin=pin,
            anchor=expected_anchor,
            attempt="challenge-2" if label == "stale-attempt" else attempt,
        )
        yield dict(case=label, actual=actual, candidate=lab.digest(candidate))


def run():
    for file, pin in PINS.items():
        if sha256((ROOT / file).read_bytes()).hexdigest() != pin:
            raise ValueError("changed input " + file)
    prior = json.loads((ROOT / "r2/calibration/evidence.json").read_text())
    if r2.run() != prior:
        raise ValueError("R2 replay mismatch")
    counts = {dim: Counter() for dim in DIMS}
    batches = []
    for batch in prior["runs"]:
        name, fmt, pin = batch["model"], batch["mock"], batch["manifest"]
        base = r2.snapshot(name, fmt, METHODS["divide"])
        rows = []
        # Producer schedule follows R2 creation order. No oracle passed to diagnose.
        jobs = [(method, None) for method in METHODS] + [
            ("divide", fn) for fn in (thicken, slide, near, open_shell)
        ]
        for i, (method, fn) in enumerate(jobs):
            attempt = f"{name}-{fmt}-{i}"
            child, r = capture(base, name, fmt, method, attempt, fn)
            anchor = lab.digest(r)
            result = diagnose(base, child, r, pin=pin, anchor=anchor, attempt=attempt)
            originals = [x for x in batch["rows"] if x["candidate"] == r["output"]]
            if len(originals) != (1 if fn else 2):
                raise ValueError("original candidate mismatch")
            for row in originals:
                dim = row["dimension"]
                counts[dim][r2.score(row["expected"], result[dim])] += 1
            rows.append(
                dict(
                    receipt=r,
                    anchor=anchor,
                    actual=result,
                    scored=[
                        {
                            k: v
                            for k, v in x.items()
                            if k in ("case", "dimension", "expected", "r1")
                        }
                        for x in originals
                    ],
                )
            )
        batches.append(
            dict(
                model=name,
                mock=fmt,
                jobs=rows,
                challenges=list(challenges(base, name, fmt, pin)),
            )
        )
    return dict(
        pins=PINS,
        runs=batches,
        scores=counts,
        delivery="BLOCKED",
        scope="simulated conversion provenance only",
    )


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
