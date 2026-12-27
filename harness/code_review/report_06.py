"""Summarize a private synthetic campaign into a NEW internal index directory."""
import csv
import hashlib
import json
from pathlib import Path
import sys


def sha(data):
    return hashlib.sha256(data).hexdigest()


def reduced(value):
    encoded = json.dumps(value, sort_keys=True).encode()
    return {"value_hash": sha(encoded)} if len(encoded) > 130 else value


def summarize(raw):
    # Keep comparisons and measurements. Omit full scene inventories.
    result = {k: raw[k] for k in ("inputs", "marker_checks", "attempts",
                                  "identical_reports", "repeat_sha256")}
    result["export_settings"] = raw["source"]["settings"]
    for mode in ("import", "missing"):
        if mode not in raw:
            continue
        obs = raw[mode]
        if mode == "import" and sha(json.dumps(obs, sort_keys=True).encode()) != raw["repeat_sha256"]:
            raise ValueError("repeat mismatch")
        summary = result[mode] = {k: v for k, v in obs.items() if k not in ("inventory", "checks")}
        summary["comparisons"] = [
            [c["name"], reduced(c["expected"]), reduced(c["actual"]),
             "PASS" if c.get("pass", c.get("match")) else "FAIL"]
            for c in obs["checks"]
        ]
    return result


def matrix(out, cases, date, packages):
    with open("docs/stage-0/route-access.csv") as f:
        routes = list(csv.DictReader(f))
    with open("templates/compatibility-fixture-template.csv") as f:
        fields = next(csv.reader(f))
    extra = ["route_id", "test_status", "path_to_check", "retest", "publication"]
    with (out / "matrix.csv").open("x", newline="") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(fields + extra)
        for route in routes:
            rid = route["route_id"]
            if rid == "R07-FBX":
                continue
            writer.writerow(["", route["application"], "", "", "Not Yet Tested", route["format"],
                             *[""] * 9, "Pending", "Not Validated", "../../route-access.csv",
                             rid, "NOT_RUN", route["source_pathway_to_investigate"],
                             "Obtain version-specific operator evidence", "BLOCKED"])
        for key, case in cases.items():
            fmt, family = key.split("-")
            fbx = fmt == "fbx"
            rich = family == "FX02"
            meta = case["import"]["metadata"]
            engine = ("io_scene_fbx " + ".".join(map(str, meta["io_scene_fbx"])) if fbx
                      else "IfcOpenShell " + meta["ifcopenshell"])
            for mode in ("import", "missing"):
                if mode not in case:
                    continue
                run = case[mode]
                status = "FAIL" if any(c[-1] == "FAIL" for c in run["comparisons"]) else "PASS"
                def dimension(terms):
                    group = [c for c in run["comparisons"] if any(t in c[0] for t in terms)]
                    if not group:
                        return "No control"
                    return f"{sum(c[-1] == 'PASS' for c in group)}/{len(group)} exact checks matched"
                writer.writerow([
                    key + "-" + mode, "Blender" if fbx else "Synthetic LAB",
                    packages["blender"] if fbx else "ifc.py @ index.json", engine,
                    "Plugin/Extension" if fbx else "Synthetic only", fmt.upper(),
                    "Binary " + str(meta["binary_version"]) if fbx else run["schema"], json.dumps(case["export_settings"], sort_keys=True),
                    case["inputs"]["model." + fmt]["sha256"], engine + " / " + fmt + ".py @ index.json",
                    dimension([".faces", "metres_per_unit", "linked_pair"]) + ", see residuals"
                    if fbx else dimension(["bounds_m", "signed_volume", "triangles", "handedness"]),
                    dimension(["materials", " rgb", ".uv", "decoded_texture"]) if rich else "No material control",
                    dimension(["View.camera", "active_camera"]) if rich else "No camera control",
                    " | ".join(run["losses"]), date, "Pending", "Not Validated", key + ".json",
                    "R07-FBX" if fbx else "LAB-IFC", status, "Synthetic local",
                    "Recheck every change of bytes, chain, policy or profile", "BLOCKED"])


def main(src, out):
    index = json.loads((src / "index.json").read_bytes())
    out.mkdir(exist_ok=False)
    cases = {}
    for name, checksum in index["observations"].items():
        data = (src / name).read_bytes()
        if sha(data) != checksum:
            raise ValueError(name)
        if "-FX" in name:
            case = cases[name[:-5]] = summarize(json.loads(data))
            data = (json.dumps(case, sort_keys=True, indent=2) + "\n").encode()
        (out / name).write_bytes(data)
    matrix(out, cases, index["utc"][:10], index["packages"])
    index["summaries"] = {p.name: sha(p.read_bytes()) for p in sorted(out.iterdir())}
    (out / "index.json").write_text(json.dumps(index, indent=2) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
