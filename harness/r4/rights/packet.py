"""Local metadata reconciliation only. No model I/O or authority to process files."""

import csv
import hashlib
import json
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator

INDEX = Path(__file__).resolve().parents[3] / "docs/stage-0"
FIXTURE = Draft202012Validator(json.loads((INDEX / "fixture.schema.json").read_text()))
with (INDEX / "route-access.csv").open(newline="") as stream:
    ROUTES = {
        row["route_id"]: (row["application"], row["format"])
        for row in csv.DictReader(stream)
    }

SCOPE = "synthetic-local-replay"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def day(value):
    parsed = date.fromisoformat(value)
    require(parsed.isoformat() == value, "DATE")
    return parsed


def field(value):
    return (
        type(value) is str
        and value.isprintable()
        and value.strip() == value
        and value.casefold() not in {"", "unknown", "pending", "latest", "tbd", "n/a"}
    )


def binding(packet):
    return hashlib.sha256(
        json.dumps(packet, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def reconcile(packet, *, expected, grants, observed, today):
    """Return a review queue label or raise ValueError. All keyword inputs are independent."""
    try:
        require(type(today) is date, "CLOCK")
        require(
            type(packet) is dict and set(packet) == {"fixture", "environment"}, "PACKET"
        )
        fixture = packet["fixture"]
        require(FIXTURE.is_valid(fixture), "SCHEMA")
        env = packet["environment"]
        require(
            type(env) is dict
            and set(env)
            == {
                "os",
                "station",
                "importer",
                "importerBuild",
                "profile",
                "appLicence",
                "importLicence",
                "sourceId",
            }
            and all(map(field, env.values())),
            "ENVIRONMENT",
        )
        require(packet == expected, "STALE_INVENTORY")
        route = fixture["request"][5:]
        require(
            ROUTES.get(route) == (fixture["application"], fixture["format"]), "ROUTE"
        )
        require(
            fixture["pathway"] in {"Native", "Plugin/Extension", "Bridge/Conversion"},
            "PATH",
        )
        require(
            all(field(value) for value in fixture.values() if isinstance(value, str)),
            "IDENTITY",
        )
        require(
            fixture["operator"].casefold() != fixture["reviewer"].casefold(),
            "SELF_REVIEW",
        )

        # Grants are independently indexed by reviewed packet and purpose, not by
        # a reference asserted to be trustworthy by the operator.
        required = {"author": env["appLicence"], "import": env["importLicence"]}
        for i, step in enumerate(fixture["steps"]):
            require(all(map(field, step.values())), "STEP")
            required[f"step:{i}"] = step["licenceRef"]
        files = {}
        for item in [fixture["primary"], *fixture["companions"]]:
            key = item["id"]
            require(field(key) and key not in files, "FILE_ID")
            require(field(item["origin"]), "ORIGIN")
            require(
                item["permittedUses"] == SCOPE and day(item["expiryOrReview"]) > today,
                "FILE_SCOPE",
            )
            require(type(item["bytes"]) is int and item["bytes"] > 0, "SIZE")
            files[key] = (item["bytes"], item["sha256"])
            required[f"file:{key}"] = item["permissionRef"]
        require(
            env["sourceId"] in files and env["sourceId"] != fixture["primary"]["id"],
            "SOURCE",
        )
        require(
            type(observed) is dict
            and observed == files
            and all(type(v[0]) is int for v in observed.values()),
            "BYTE_INVENTORY",
        )

        require(type(grants) is dict and set(grants) == set(required), "GRANT_SET")
        for key, ref in required.items():
            grant = grants[key]
            require(
                type(grant) is dict
                and set(grant)
                == {"ref", "scope", "from", "until", "current", "packet"},
                "GRANT",
            )
            require(
                field(ref)
                and grant["ref"] == ref
                and grant["scope"] == SCOPE
                and grant["packet"] == binding(expected)
                and grant["current"] is True,
                "GRANT_SCOPE",
            )
            require(day(grant["from"]) <= today < day(grant["until"]), "GRANT_TIME")
    except (TypeError, KeyError, IndexError, RecursionError) as error:
        raise ValueError("MALFORMED") from error
    return "REVIEW_ONLY"
