"""Join immutable Stage 0 rows without inventing missing pairs or attestations."""

import csv
import hashlib
from pathlib import Path
import sys

DOCS = Path("docs")
R5 = Path("harness/r5")
CONTEXT = {
    "E01": ("BIM / Licensing", "harness/r4/routes.csv"),
    "E02": ("Security", "harness/r5/vm/evidence.json"),
    "E03": ("Import Engineering", "harness/r4/fixtures.csv"),
    "E04": ("Scene Engineering", "docs/stage-0/scene/README.md"),
    "E05": ("Scene Engineering", "docs/stage-0/geometry/evidence/lineage.json"),
    "E06": ("Geometry", "harness/r5/geometry/evidence.json"),
    "E07": ("Rendering", "harness/r5/appearance/evidence.json"),
    "E08": ("SRE / Finance", "harness/r5/external/schedule.csv"),
    "E09": ("QA / Product", "harness/r5/custody/evidence.json"),
}
# Limited observations. Other rows have context only and require individual mapping.
SUBSET = {
    ("E01", "REG-FR-008"): ("harness/r4/routes.csv", "18 cells including 16 NOT_RUN"),
    ("E02", "SEC-FR-010"): (
        "harness/r5/vm/evidence.json",
        "runs[*].checks on two benign controls",
    ),
    ("E06", "GEO-FR-004"): (
        "harness/r5/geometry/evidence.json",
        "raw_R4.geometry and delivery",
    ),
    ("E06", "RND-FR-008"): (
        "harness/r5/publication/evidence.json",
        "cases.inconclusive",
    ),
    ("E07", "MAT-FR-003"): (
        "harness/r5/appearance/evidence.json",
        "engines.*.authoredCoat.capture on partial FX02",
    ),
    ("E07", "RND-FR-008"): (
        "harness/r5/custody/evidence.json",
        "cases.delayed-after-revoke and external_delivery",
    ),
    ("E09", "VER-FR-009"): (
        "harness/r5/custody/evidence.json",
        "digests of rehearsal chain only",
    ),
}


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def generate():
    req = DOCS / "requirements"

    def index(name, key):
        return {(r["PRD"], r[key]): r for r in rows(req / name)}

    requirements = index("requirements-traceability.csv", "Requirement ID")
    tests = index("test-inventory.csv", "Test ID")
    links = {
        (r["PRD"], r["Requirement ID"], r["Test ID"])
        for r in rows(req / "requirement-test-links.csv")
    }
    coverage = rows(DOCS / "stage-0/coverage.csv")
    seen = set()
    yield [
        "source_line",
        "experiment",
        "prd",
        "version",
        "basis",
        "requirement",
        "requirement_locator",
        "test",
        "test_locator",
        "owner_role",
        "scope",
        "reference",
        "sha256",
        "limited_observation",
        "independent_review",
    ]
    for n, row in enumerate(coverage, 2):
        exp, prd, r, t = (row[k] for k in ("experiment", "prd", "requirement", "test"))
        if r and t and (prd, r, t) not in links:
            raise ValueError(row)
        records = [d[prd, k] for d, k in ((requirements, r), (tests, t)) if k]
        versions = {s["Version"] for s in records}
        if len(versions) != 1 or any(not s["Locator"] for s in records):
            raise ValueError(row)
        owner, path = CONTEXT[exp]
        observation = ""
        if (exp, r) in SUBSET:
            path, observation = SUBSET[exp, r]
            seen.add((exp, r))
        yield [
            n,
            exp,
            prd,
            versions.pop(),
            row["basis"],
            r,
            requirements[prd, r]["Locator"] if r else "",
            t,
            tests[prd, t]["Locator"] if t else "",
            owner,
            "PARTIAL" if observation else "CONTEXT_ONLY",
            path,
            hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            observation,
            "PENDING",
        ]
    if seen != SUBSET.keys() or len(coverage) != 171:
        raise ValueError("inventory drift")


def decisions():
    yield [
        "id",
        "status",
        "owner",
        "approvers",
        "requested_evidence",
        "decision_ref",
        "signature_ref",
        "expiry",
        "review",
    ]
    for r in rows(DOCS / "governance/blocker-register.csv"):
        if r["Status"] != "RESOLVED WITH EVIDENCE":
            yield [
                r[k]
                for k in (
                    "Blocker ID",
                    "Status",
                    "Owner",
                    "Approver",
                    "Required evidence",
                )
            ] + ["", "", "", "PENDING"]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerows({"trace": generate, "decisions": decisions}[sys.argv[1]]())
