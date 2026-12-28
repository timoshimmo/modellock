"""Produce redacted preflight evidence for one private synthetic capture."""

from copy import deepcopy
from pathlib import Path
import json
import sys
import math
from hashlib import sha256
import platform
from time import perf_counter_ns

from assurance import (
    DIMS,
    PROFILES,
    Manifest,
    Report,
    verify,
    signature,
    manifest,
    digest,
    binding,
    profile_for,
)
from adapters import build
from model import encode
from corpus import cases
from versions import demo

ROOT = Path(__file__).resolve().parent


def write(path, data):
    with path.open("x") as out:
        json.dump(data, out, indent=2, allow_nan=False)
        out.write("\n")


def ifc_cases(base):
    for name, field, expected in [
        ("unchanged", None, ("SAME", "BLOCKED", "SAME")),
        ("vertex", "position", ("CHANGED", "BLOCKED", "SAME")),
        ("identity", "sourceId", ("CHANGED", "BLOCKED", "SAME")),
        ("material", "rgb", ("SAME", "BLOCKED", "CHANGED")),
        ("missing", "fault", ("BLOCKED", "BLOCKED", "BLOCKED")),
    ]:
        x = deepcopy(base)
        sc = x["scene"]
        if field == "position":
            sc["meshes"][0]["vertices"][0][2] += 0.01
        if field == "sourceId":
            sc["objects"][-1]["sourceId"] = "replacement"
        if field == "rgb":
            sc["materials"][0]["rgb"][0] = 0.1
        if field == "fault":
            x["fault"] = "UNAVAILABLE"
        yield "IFC-" + name, name, x, dict(zip(DIMS, expected))


def measure(rows, dimension):
    m = dict(TP=0, FP=0, FN=0, TN=0, blocked=0, unknownDecided=0)
    for row in rows:
        actual = row["report"]["comparison"][dimension]
        wanted = row["expected"][dimension]
        if actual == "BLOCKED":
            m["blocked"] += 1
        elif wanted == "BLOCKED":
            m["unknownDecided"] += 1
        else:
            # The authorized tint changes appearance but is not a violation.
            positive = row["id"] != "M02" and wanted == "CHANGED"
            alarm = actual == "CHANGED" and row["id"] != "M02"
            m[("T" if positive == alarm else "F") + ("P" if alarm else "N")] += 1
    for kind in ["P", "N"]:
        denominator = m["F" + kind] + m["T" + ("N" if kind == "P" else "P")]
        m["F" + kind + "R"] = m["F" + kind] / denominator if denominator else None
    return m


def sweep(base):
    """Linear coefficient starts at exact zero. Perturb both representations."""
    limit = profile_for(base)["linear"]
    out = []
    for delta in [0, math.nextafter(limit, 0), limit, math.nextafter(limit, math.inf)]:
        x = deepcopy(base)
        obj = next(o for o in x["scene"]["objects"] if o["name"] in ("Lamp", "Bench A"))
        if any(obj[k][1] != 0 for k in ["local", "world"]):
            raise ValueError("requires zero reference")
        for k in ["local", "world"]:
            obj[k][1] = delta
        r = verify(base, x)
        out.append(
            dict(
                delta=delta,
                objectId=obj["id"],
                intentionalChange=delta != 0,
                actual=r["comparison"]["geometry"],
                candidate=r["candidate"],
            )
        )
    return out


def translation_sweep(base):
    limit = profile_for(base)["positionM"]
    out = []
    for factor in (0, 0.5, 1, 1.1):
        x = deepcopy(base)
        node = next(
            o for o in x["scene"]["objects"] if o["name"] in ("UnitB", "Bench A")
        )
        for field in ("local", "world"):
            node[field][3] += factor * limit
        r = verify(base, x)
        out.append(
            dict(
                requestedM=factor * limit,
                measuredM=r["maxima"][node["id"] + ".world.translation"],
                actual=r["comparison"]["geometry"],
                objectId=node["id"],
                candidate=r["candidate"],
            )
        )
    return out


def campaign(folder, out):
    out.mkdir(mode=0o700)
    write(out / "manifest.schema.json", Manifest.model_json_schema())
    write(out / "report.schema.json", Report.model_json_schema())
    write(out / "profiles.json", PROFILES)
    summary = dict(
        python=platform.python_version(),
        scripts={p.name: signature(p) for p in sorted(ROOT.glob("*.py"))},
        routes={},
    )
    for tool in ["ifc", "fbx"]:
        raw = json.loads((folder / (tool + ".json")).read_bytes())
        files = {
            name: (folder / name).read_bytes()
            for name in (
                ["model.ifc"] if tool == "ifc" else ["model.fbx", "texture.png"]
            )
        }
        for name in files:
            if raw["inputs"][name]["sha256"] != signature(folder / name):
                raise ValueError("source changed")
        if (
            not raw["identical_reports"]
            or raw["attempts"] != 2
            or sha256(json.dumps(raw["import"], sort_keys=True).encode()).hexdigest()
            != raw["repeat_sha256"]
        ):
            raise ValueError("repeat mismatch")
        checks = raw["import"]["checks"]
        failures = [c["name"] for c in checks if not c.get("pass", c.get("match"))]
        if tool == "ifc" and failures:
            raise ValueError("IFC control changed")
        if tool == "fbx" and set(failures) != {
            "world_rgb",
            "view_layers",
            "active_camera",
            "View.camera",
        }:
            raise ValueError("new importer behavior requires review")
        sourceAudit = dict(
            assertions=len(checks),
            differences=failures,
            losses=raw["import"]["losses"],
            workers=raw["attempts"],
            repeat=raw["repeat_sha256"],
            status="BLOCKED",
        )
        base = json.loads(build(raw, tool))
        ref = manifest(base)
        # Retain source and canonical bytes together in a private create-only copy.
        vault = folder / ("archive-" + tool + "-" + out.name)
        vault.mkdir(mode=0o700)
        for name, blob in {
            **files,
            "baseline.json": encode(base),
            "manifest.json": encode(ref),
        }.items():
            with (vault / name).open("xb") as stream:
                stream.write(blob)
            (vault / name).chmod(0o400)
        write(out / (tool + ".manifest.json"), ref)
        overlays = []
        if tool == "fbx":
            audit, overlays = demo(folder / ("ledger-" + out.name), base, ref, files)
            restored = verify(base, base, revision=2, pinned=audit["manifest"])
            if restored["comparison"] != dict.fromkeys(DIMS, "SAME"):
                raise ValueError("restore drift")
            write(out / "lineage.json", dict(audit=audit, restored=restored))
        rows = []
        labelled = list(cases(base) if tool == "fbx" else ifc_cases(base))
        for key, description, child, labels in labelled:
            approved = overlays if key == "M02" else []
            args = dict(
                approved=approved, pinned=digest(ref), revision=1 if approved else 0
            )
            if key == "M24":
                child.pop("fault")
                args["observed"] = binding(base, [], attempt="different-attempt")
            if key == "M20":
                # Assess membership independently of the supplied loss warning.
                missing = {o["sourceId"] for o in base["scene"]["objects"]} - {
                    o["sourceId"] for o in child["scene"]["objects"]
                }
                if missing != {"R07-Lintel"}:
                    raise ValueError("missing loss control")
                sourceAudit["lossChallenge"] = sorted(missing)
            started = perf_counter_ns()
            report = verify(base, child, **args)
            elapsed = perf_counter_ns() - started
            if verify(base, child, **args) != report:
                raise ValueError("non-determinism")
            if report["comparison"] != labels:
                raise ValueError((key, labels, report["comparison"], report["details"]))
            rows.append(
                dict(
                    id=key,
                    description=description,
                    expected=labels,
                    elapsedNs=elapsed,
                    report=report,
                )
            )
        if (
            signature(vault / "baseline.json") != digest(base)
            or signature(vault / "manifest.json") != digest(ref)
            or any(
                signature(vault / name) != raw["inputs"][name]["sha256"]
                for name in files
            )
        ):
            raise ValueError("archive drift")
        write(out / (tool + ".runs.json"), rows)
        summary["routes"][tool] = dict(
            baseline=ref["baseline"],
            sourceAudit=sourceAudit,
            inputs=raw["inputs"],
            planned=len(labelled),
            executed=len(rows),
            dimensions={d: measure(rows, d) for d in DIMS},
            linearSweep=sweep(base),
            translationSweep=translation_sweep(base),
        )
    summary["evidence"] = {p.name: signature(p) for p in sorted(out.glob("*.json"))}
    write(out / "summary.json", summary)


if __name__ == "__main__":
    campaign(*map(Path, sys.argv[1:]))
