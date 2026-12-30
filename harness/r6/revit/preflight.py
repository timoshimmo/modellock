"""Programme A pre-export metadata only. No model, entitlement or launch interface."""

import argparse
import csv
from datetime import date, datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROUTES = ("R01-IFC", "R01-FBX")
SCOPE = "R6-A-original-controls-metadata-v1"
FIELDS = {
    "R01-IFC": (
        "schema",
        "view_id",
        "phase",
        "quantity_policy",
        "mapping_ref",
        "exclusions",
        "packaging",
        "exchange_requirement",
        "active_view_geometry",
        "model_view",
        "property_sets",
        "coordinate_base",
        "site",
        "space_boundaries",
        "geometry_detail",
        "links",
        "visible_elements",
        "guid_policy",
    ),
    "R01-FBX": (
        "variant_policy",
        "view_id",
        "projection",
        "clipping",
        "module_evidence_ref",
        "visibility",
        "detail",
        "linked_models",
        "material_paths",
        "edge_policy",
        "level_of_detail",
    ),
}
WORKSTATION = (
    "operator",
    "sponsor",
    "reviewer",
    "station_ref",
    "edition",
    "release",
    "build",
    "os_build",
    "about_evidence_ref",
    "seat_ref",
    "seat_scope_ref",
    "region",
    "retention_until",
    "valid_from",
    "expires",
)
ROUTE_FIELDS = (
    "exporter",
    "exporter_build",
    "exporter_rights_ref",
    "adapter_build",
    "import_rights_ref",
    "profile",
    "configuration_ref",
    "vendor_ref",
)
CONTROL_FIELDS = (
    "design_ref",
    "rights_holder_ref",
    "source_rights_ref",
    "derivative_rights_ref",
    "companion_inventory_ref",
    "companion_rights_ref",
    "oracle_ref",
    "storage_ref",
    "deletion_ref",
    "disclosure_ref",
)
LIMIT = 65536


def blank(route):
    if route not in ROUTES:
        raise ValueError("route")
    return dict(
        scope=SCOPE,
        application="Autodesk Revit",
        route=route,
        workstation=dict.fromkeys(WORKSTATION, ""),
        path=dict.fromkeys(ROUTE_FIELDS, ""),
        controls={
            f"{family}-{route}": dict(
                source=dict.fromkeys(CONTROL_FIELDS, ""),
                settings=dict.fromkeys(FIELDS[route], ""),
            )
            for family in ("FX01", "FX02")
        },
    )


def pairs(entries):
    row = dict(entries)
    if len(row) != len(entries):
        raise ValueError("duplicate key")
    return row


def load(path):
    with os.fdopen(
        os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb"
    ) as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= LIMIT:
            raise ValueError("size/type")
        data = f.read(LIMIT + 1)
    if len(data) != info.st_size:
        raise ValueError("size changed")
    return json.loads(data.decode("utf-8"), object_pairs_hook=pairs)


def digest(record):
    return sha256(
        json.dumps(
            record, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def field(s):
    return (
        type(s) is str
        and 0 < len(s) <= 160
        and s == s.strip()
        and s.isprintable()
        and s[0] not in "=+-@"
        and not re.search(
            r"(?:^|[^a-z])(?:pending|unconfirmed|unknown|unverified|unassigned|placeholder|tbd|todo|not supplied|not provided|latest)(?:$|[^a-z])",
            s.casefold().replace("_", " "),
        )
        and s.casefold()
        not in {
            "pending",
            "none",
            "null",
            "unknown",
            "tbd",
            "n/a",
            "latest",
            "placeholder",
            "test",
            "-",
            "undecided",
        }
        and any(c.isalnum() for c in s)
    )


def issues(record, route, today):
    errors = []

    def walk(data, spec, name):
        if isinstance(spec, dict):
            if type(data) is not dict or data.keys() != spec.keys():
                errors.append(name + ".schema")
                return
            for k, v in spec.items():
                walk(data[k], v, name + "." + k)
        elif (spec and data != spec) or not field(data):
            errors.append(name)

    walk(record, blank(route), "record")
    if errors:
        return errors
    w = record["workstation"]
    if w["operator"].casefold() == w["reviewer"].casefold():
        errors.append("self_review")
    if not re.fullmatch(r"20[0-9]{2}", w["release"]):
        errors.append("release")
    if not re.search(
        r"(?<![0-9])(?:[0-9]{8}_[0-9]{4}|[0-9]{2}(?:[.][0-9]+){3})(?![0-9])", w["build"]
    ):
        errors.append("build")
    for k, value in (
        ("exporter_build", record["path"]["exporter_build"]),
        ("adapter_build", record["path"]["adapter_build"]),
    ):
        if (
            not re.search(r"[0-9]+[.][0-9]+|[0-9]{6,}", value)
            or value == w["release"]
            or re.fullmatch(r"20[0-9]{2}", value)
        ):
            errors.append(k)
    try:
        start, expiry, retain = [
            date.fromisoformat(w[k])
            for k in ("valid_from", "expires", "retention_until")
        ]
        if not start <= today < retain <= expiry:
            errors.append("window")
    except ValueError:
        errors.append("date")
    a, b = record["controls"].values()
    for k in ("design_ref", "oracle_ref"):
        if a["source"][k] == b["source"][k]:
            errors.append("duplicate_" + k)
    return errors


def rights(route):
    grants = ["seat_ref", "exporter_rights_ref", "import_rights_ref"]
    for request in blank(route)["controls"]:
        grants.extend(
            request + "/" + k
            for k in (
                "source_rights_ref",
                "derivative_rights_ref",
                "companion_rights_ref",
            )
        )
    return dict(
        digest="",
        reviewer="",
        receipt_ref="",
        grants={
            k: dict(ref="", valid_from="", expires="", current=False) for k in grants
        },
    )


def check_rights(record, receipt, today):
    route = record["route"]
    w = record["workstation"]
    shape = rights(route)
    if (
        type(receipt) is not dict
        or receipt.keys() != shape.keys()
        or receipt["digest"] != digest(record)
        or receipt["reviewer"] != w["reviewer"]
        or not field(receipt["receipt_ref"])
        or type(receipt["grants"]) is not dict
        or receipt["grants"].keys() != shape["grants"].keys()
    ):
        return ["independent_review"]
    errors = []
    for key, g in receipt["grants"].items():
        if "/" in key:
            fixture, role = key.split("/")
            ref = record["controls"][fixture]["source"][role]
        else:
            ref = w[key] if key in w else record["path"][key]
        if (
            type(g) is not dict
            or g.keys() != shape["grants"][key].keys()
            or g["ref"] != ref
            or g["current"] is not True
        ):
            errors.append(key)
            continue
        try:
            if not (
                date.fromisoformat(g["valid_from"])
                <= today
                < date.fromisoformat(w["expires"])
                <= date.fromisoformat(g["expires"])
            ):
                errors.append(key)
        except (ValueError, TypeError):
            errors.append(key)
    return errors


def assess(record, route, today, *, receipt=None):
    errors = issues(record, route, today)
    if not errors:
        errors = check_rights(record, receipt, today)
    return dict(
        route=route,
        metadata="BLOCKED" if errors else "REVIEW_ONLY",
        issues=errors,
        review_digest=digest(record)
        if not errors or errors == ["independent_review"]
        else None,
        execution="NOT_RUN",
        intake="BLOCKED",
        registry="Not Validated",
    )


def pairing(left, right, today, ifc_review=None, fbx_review=None):
    """A shared source proposal requires two reviewed records."""
    for route, record, receipt in zip(
        ROUTES, (left, right), (ifc_review, fbx_review), strict=True
    ):
        if assess(record, route, today, receipt=receipt)["issues"]:
            return False
    for key in ("release", "edition", "station_ref", "build", "os_build", "operator"):
        if left["workstation"][key] != right["workstation"][key]:
            return False
    return all(
        left["controls"][f + "-R01-IFC"]["source"]
        == right["controls"][f + "-R01-FBX"]["source"]
        for f in ("FX01", "FX02")
    )


def census():
    with (HERE.parents[2] / "docs/stage-0/fixture-catalogue.csv").open(newline="") as f:
        requested = {
            r["Fixture ID"]
            for r in csv.DictReader(f)
            if r["Source application"] == "Autodesk Revit"
        }
    records = [load(HERE / (route + ".json")) for route in ROUTES]
    if requested != {k for r in records for k in r["controls"]} or records != list(
        map(blank, ROUTES)
    ):
        raise ValueError("template or inventory drift")
    return dict(
        as_of="2026-12-30",
        scope=SCOPE,
        operator_record="NOT_SUPPLIED",
        requests=sorted(requested),
        external_dispatch=False,
        routes=[assess(r, r["route"], date(2026, 12, 30)) for r in records],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--route", choices=ROUTES)
    parser.add_argument("--metadata", type=Path)
    parser.add_argument("--review", type=Path)
    parser.add_argument(
        "--pair", nargs=4, type=Path, metavar=("IFC", "FBX", "IFC_REVIEW", "FBX_REVIEW")
    )
    args = parser.parse_args()
    if args.pair:
        if any((args.route, args.metadata, args.review)):
            parser.error("choose one mode")
        try:
            a, b, c, d = map(load, args.pair)
            matched = pairing(a, b, datetime.now(timezone.utc).date(), c, d)
        except (OSError, ValueError, RecursionError):
            matched = False
        print(
            json.dumps(
                dict(
                    pair="REVIEW_ONLY" if matched else "BLOCKED",
                    execution="NOT_RUN",
                    intake="BLOCKED",
                )
            )
        )
        return 0 if matched else 2
    if not any((args.route, args.metadata, args.review)):
        print(json.dumps(census(), indent=2))
        return 0
    if not args.metadata or not args.route:
        parser.error("route and metadata required")
    try:
        result = assess(
            load(args.metadata),
            args.route,
            datetime.now(timezone.utc).date(),
            receipt=load(args.review) if args.review else None,
        )
    except (OSError, ValueError, RecursionError):
        print("BLOCKED: malformed or inaccessible metadata", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 2 if result["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
