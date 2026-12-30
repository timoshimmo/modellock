"""Local arithmetic diagnostic. Neither author intent nor release is certified."""

from collections import Counter
from copy import deepcopy
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import secrets
import select
import subprocess
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "producer.py"
FX = HERE.parents[1] / "r4/FX02"
PINS = {
    "source": "1c6a718a18a6a995a2985b8c91f3e32399a23019ebd6636ac8e615fbaf8a6811",
    "fbx": "d273b7d9c22c13fa276a0f8a12904513d8d446ffef9fe5b922c20d3800fc2a0a",
}
METHODS = ("divide", "multiply", "via-cm")
# Held out from the earlier synthetic R2/R3 models. Integer mm translations and near planes.
DESIGNS = (
    (-4117, 337, 701, 43),
    (698342019, -123931227, 2163, 181),
    (197, -941, -314, 747),
)
BLOCKED = {"geometry": "BLOCKED", "camera": "BLOCKED"}


def encode(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(value):
    return hashlib.sha256(encode(value)).hexdigest()


def fixture(name):
    data = (FX / (name + ".json")).read_bytes()
    if hashlib.sha256(data).hexdigest() != PINS[name]:
        raise ValueError("fixture drift")
    return json.loads(data)


def snapshot(objects, active, views):
    return dict(
        geometry=[{k: o[k] for k in ("name", "faces", "vertices")} for o in objects],
        camera=dict(active=active, views=views),
    )


def design(spec):
    base = fixture("source")
    model = snapshot(base["objects"], base["active"], fixture("fbx")["source_views"])

    def translated(x, i):
        mm = Fraction(x) * 1000
        if mm.denominator != 1:
            raise ValueError("non-integral author length")
        return int(mm) + spec[i]

    for obj in model["geometry"]:
        for v in obj["vertices"]:
            v[:] = [translated(x, i) for i, x in enumerate(v)]
    for camera in model["camera"]["views"].values():
        for i in range(3):
            camera["world"][i][3] = translated(camera["world"][i][3], i)
        camera["clip"] = [spec[3], 1000000]
    return model


def oracle(mm, method):
    """Exact rational operations, explicitly rounded at each binary64 boundary."""
    if type(mm) is not int or abs(mm) >= 2**53:
        raise ValueError("outside trial domain")
    if method == "divide":
        return float(Fraction(mm, 1000))
    if method == "multiply":
        return float(mm * Fraction.from_float(0.001))
    if method == "via-cm":
        intermediate = float(Fraction(mm, 10))
        return float(Fraction.from_float(intermediate) / 100)
    raise ValueError("method")


def expected(source, method):
    out = deepcopy(source)
    for obj in out["geometry"]:
        obj["vertices"] = [[oracle(x, method) for x in row] for row in obj["vertices"]]
    for view in out["camera"]["views"].values():
        view["clip"] = [oracle(v, method) for v in view["clip"]]
        for i in range(3):
            view["world"][i][-1] = oracle(view["world"][i][-1], method)
    return out


def issue(source, method):
    context = dict(
        protocol="R5-length-v1",
        method=method,
        attempt=secrets.token_hex(16),
        producer=hashlib.sha256(SCRIPT.read_bytes()).hexdigest(),
        fixture=PINS,
    )
    with subprocess.Popen(
        [sys.executable, "-IB", str(SCRIPT)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as worker:
        try:
            if not select.select([worker.stdout], [], [], 10)[0]:
                raise TimeoutError
            # Establish the local child's key before issuing the random challenge.
            key = Ed25519PublicKey.from_public_bytes(
                bytes.fromhex(worker.stdout.readline().decode())
            )
            raw, _ = worker.communicate(encode(dict(context, input=source)), timeout=10)
            if worker.returncode:
                raise RuntimeError("no usable producer response")
        finally:
            if worker.poll() is None:
                worker.kill()
    return key, context, json.loads(raw)


def authenticate(key, context, source, envelope):
    try:
        receipt = envelope["receipt"]
        key.verify(bytes.fromhex(envelope["signature"]), encode(receipt))
        shadow = expected(source, context["method"])
        required = dict(context, source=digest(source), converted=digest(shadow))
        if (
            encode(required) == encode(receipt)
            and digest(envelope["model"]) == required["converted"]
        ):
            return shadow
    except (
        InvalidSignature,
        KeyError,
        TypeError,
        ValueError,
        OverflowError,
        AttributeError,
    ):
        pass
    return None


def shape(reference, actual):
    if type(reference) is not type(actual):
        return False
    if isinstance(reference, dict):
        return actual.keys() == reference.keys() and all(
            shape(v, actual[k]) for k, v in reference.items()
        )
    if isinstance(reference, list):
        return len(reference) == len(actual) and all(
            shape(r, a) for r, a in zip(reference, actual)
        )
    if isinstance(reference, float):
        return math.isfinite(actual)
    return True


def diagnose(shadow, candidate):
    if (
        shadow is None
        or type(candidate) is not dict
        or candidate.keys() != shadow.keys()
    ):
        return BLOCKED.copy()
    result = BLOCKED.copy()
    for dim, reference in shadow.items():
        actual = candidate[dim]
        if not shape(reference, actual):
            continue
        if dim == "geometry":
            if [o["name"] for o in actual] != [o["name"] for o in reference]:
                continue
            if any(
                len(set(f)) != 3 or min(f) < 0 or max(f) >= len(o["vertices"])
                for o in actual
                for f in o["faces"]
            ):
                continue
        else:
            views = actual["views"]
            if actual["active"] not in views or any(
                v["id"] != reference["views"][name]["id"]
                or not 0 < v["clip"][0] < v["clip"][1]
                for name, v in views.items()
            ):
                continue
        result[dim] = "SAME" if encode(reference) == encode(actual) else "CHANGED"
    return result


def variants(model):
    yield "control", deepcopy(model)
    for case in ("vertex", "winding", "pose", "near", "selection", "open", "unbound"):
        scene = deepcopy(model)
        mesh = scene["geometry"][1]
        camera = scene["camera"]["views"]["Primary"]
        if case == "vertex":
            point = mesh["vertices"][0]
            point[0] = math.nextafter(point[0], math.inf)
        elif case == "winding":
            mesh["faces"][0].reverse()
        elif case == "pose":
            camera["world"][1][3] += 0.001
        elif case == "near":
            camera["clip"][0] = math.nextafter(camera["clip"][0], math.inf)
        elif case == "selection":
            scene["camera"]["active"] = "Alternate"
        elif case == "open":
            mesh["faces"].pop()
        else:
            scene["camera"]["active"] = None
        yield case, scene


def run():
    totals = {dim: Counter() for dim in BLOCKED}
    rows = []
    for spec in DESIGNS:
        source = design(spec)
        for method in METHODS:
            key, context, envelope = issue(source, method)
            shadow = authenticate(key, context, source, envelope)
            if shadow is None:
                raise RuntimeError("failed conversion verification")
            observations = []
            for case, candidate in variants(envelope["model"]):
                actual = diagnose(shadow, candidate)
                observations.append(
                    dict(case=case, snapshot=digest(candidate), actual=actual)
                )
                for dim, outcome in actual.items():
                    changes = (
                        ("vertex", "winding")
                        if dim == "geometry"
                        else ("pose", "near", "selection")
                    )
                    missing = "open" if dim == "geometry" else "unbound"
                    wanted = (
                        "BLOCKED"
                        if case == missing
                        else "CHANGED"
                        if case in changes
                        else "SAME"
                    )
                    label = (
                        {"BLOCKED": "withheld", "CHANGED": "TP", "SAME": "TN"}[wanted]
                        if outcome == wanted
                        else "error"
                    )
                    totals[dim][label] += 1
            rows.append(
                dict(
                    method=method,
                    design=spec,
                    source=digest(source),
                    converted=digest(shadow),
                    vs_division=diagnose(expected(source, "divide"), shadow),
                    observations=observations,
                )
            )
    source = fixture("source")
    fbx = fixture("fbx")
    child = fbx["observed"]
    raw = diagnose(
        snapshot(source["objects"], source["active"], fbx["source_views"]),
        snapshot(child["objects"], child["active"], fbx["observed_views"]),
    )
    return dict(
        runs=rows,
        scores=totals,
        raw_R4=raw,
        fixture=PINS,
        producer=hashlib.sha256(SCRIPT.read_bytes()).hexdigest(),
        delivery="BLOCKED",
        scope="local post-conversion diagnostic only",
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
