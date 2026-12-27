"""Validate the Prompt 05 planning snapshot from the repository root."""
import csv
import hashlib
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

plan = Path("docs/stage-0")
requirements = Path("docs/requirements")


def rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


sources = rows(Path("docs/governance/source-document-register.csv"))
assert len(sources) == 19
for source in sources:
    content = (Path("docs/product-source") / source["filename"]).read_bytes()
    assert hashlib.sha256(content).hexdigest() == source["sha256"]

routes = rows(plan / "route-access.csv")
fixtures = rows(plan / "fixture-catalogue.csv")
ids = {r["Fixture ID"] for r in fixtures}
assert len(routes) == 18 and len({r["application"] for r in routes}) == 9
assert len(fixtures) == len(ids) == 41
for route in routes:
    assert route["test_status"] == "NOT_RUN"
    assert route["route_status"] == "Not Yet Tested"
    for family in ("FX01", "FX02"):
        assert family + "-" + route["route_id"] in ids
for app in {r["application"] for r in routes}:
    assert {r["format"] for r in routes if r["application"] == app} == {"IFC", "FBX"}
for fixture in fixtures:
    assert fixture["Request status"] == "PLANNED" and not fixture["File SHA-256"]

schema = json.loads((plan / "fixture.schema.json").read_text())
Draft202012Validator.check_schema(schema)
validate = Draft202012Validator(schema).is_valid
assert set(schema["properties"]["request"]["enum"]) == ids
# Ephemeral shape checks only. No sample is written to the catalogue.
def sample(spec):
    if "enum" in spec:
        return spec["enum"][0]
    if spec["type"] == "object":
        return {key: sample(value) for key, value in spec["properties"].items()}
    if spec["type"] == "array":
        return [sample(spec["items"])]
    if spec["type"] == "integer":
        return 1
    return "a" * 64 if "maxLength" in spec else "test"


record = sample(schema)
assert validate(record)
assert not validate(dict(record, request="UNKNOWN"))
assert not validate(dict(record, primary=dict(record["primary"], sha256="bad")))
del record["companions"][0]["permissionRef"]
assert not validate(record)

req = {r["Requirement ID"]: r["PRD"] for r in rows(requirements / "requirements-traceability.csv")}
tests = {r["Test ID"]: r["PRD"] for r in rows(requirements / "test-inventory.csv")}
pairs = {(r["Requirement ID"], r["Test ID"]) for r in rows(requirements / "requirement-test-links.csv")}
coverage = rows(plan / "coverage.csv")
experiments = {r["experiment"] for r in coverage}
assert experiments == {f"E{i:02}" for i in range(1, 10)}
assert all(set(f["Intended tests"].split()) <= experiments for f in fixtures)
assert len(coverage) == len({tuple(r.values()) for r in coverage}) == 171
for row in coverage:
    rid, tid = row["requirement"], row["test"]
    assert row["status"] == "NOT_RUN" and (rid or tid)
    if rid:
        assert req[rid] == row["prd"]
    if tid:
        assert tests[tid] == row["prd"]
    if rid and tid:
        assert (rid, tid) in pairs and row["basis"] == "source pair"
    else:
        assert row["basis"] == ("requirement only" if rid else "scenario only")

blockers = Path("docs/governance/blocker-register.csv").read_text()
for path in plan.glob("*.md"):
    body = path.read_text()
    for link in re.findall(r"\]\(([^)]+)\)", body):
        name, _, anchor = link.partition("#")
        target = path.parent / name
        assert target.is_file(), (path, link)
        if anchor:
            headings = re.findall(r"^#+ (.+)$", target.read_text(), re.M)
            assert anchor in {h.lower().replace(" ", "-") for h in headings}, link
    for key in re.findall(r"\b(?:AUD-[CH]-\d+|ML-(?:\d+-)?[AD]\d+-\d+)\b", body):
        assert key in blockers, key
for name, prefix, count in (("scene-and-verification", "M", 24), ("exit-review", "", 14)):
    body = (plan / (name + ".md")).read_text()
    assert re.findall(r"^\| " + prefix + r"(\d\d) \|", body, re.M) == [
        f"{i:02}" for i in range(1, count + 1)
    ]
print("Prompt 05 planning checks passed")
