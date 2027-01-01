"""Offline metadata rehearsal. No file intake, remote calls or approval path."""

import argparse
from datetime import date, datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfile

from prototype import jobs
from harness.r5.external.gpu import headroom, positive
from harness.r6.revit import preflight as rev

ROOT = Path(__file__).resolve().parents[4]
REVIT = ("R01-IFC.json", "R01-FBX.json", "R01-IFC-review.json", "R01-FBX-review.json")
FORMS = ("operator", "host", "budget", "attempt", "decisions")
PRE = {"B": "", "C": "AB", "D": "C", "E": "CD", "F": "ABCDE"}
EVIDENCE = {
    "B": "host policy scanner two_guests aggregate_peaks interruption cleanup",
    "C": "route_rights sealed_oracle author_inventory mappings cameras assets repeat_import loss_review",
    "D": "tolerances blind_labels error_rates authority_split revocation lease_fencing negative_controls lineage",
    "E": "reference_views cpu_pair blind_pair finance budget shutdown cancellation invoice teardown",
    "F": "success_replay denied_replay decisions independent_review",
}
DENIALS = "sibling network oversized malformed input_write".split()
LIMITS = "cpu memory_bytes storage_bytes wall_seconds".split()
COST = "incurred committed worst reserve cap".split()
ERRORS = (
    jobs.Denied,
    ValueError,
    TypeError,
    KeyError,
    AttributeError,
    OverflowError,
    RecursionError,
    OSError,
    IndexError,
)


def manifest():
    paths = [
        p
        for p in (ROOT / "prototype").rglob("*")
        if p.suffix in (".py", ".json", ".fbx", ".html")
        and not p.name.startswith("test_")
    ]
    paths.extend([ROOT / f"harness/r5/external/{name}.csv" for name in FORMS])
    paths.extend([rev.HERE / name for name in REVIT])
    paths.extend(
        [
            Path(__file__).resolve(),
            rev.HERE / "preflight.py",
            ROOT / "harness/r5/external/gpu.py",
            ROOT / "harness/lab06/worker.py",
            ROOT / "harness/lab09/limit.py",
        ]
    )
    return {
        str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
        for p in sorted(paths)
    }


def blank(stage, build):
    form = dict(
        schema="stage1-review/1",
        stage=stage,
        build=build,
        owner="",
        witness="",
        signed_record="",
        issued="",
        expires="",
        parents=dict.fromkeys(PRE[stage], ""),
        evidence=dict.fromkeys(EVIDENCE[stage].split(), ""),
    )
    if stage == "B":
        form.update(
            scanner_valid_until="",
            denied=dict.fromkeys(DENIALS, False),
            limits=dict.fromkeys(LIMITS, 0),
            independent=False,
            cleanup_confirmed=False,
        )
    if stage == "E":
        form.update(micro_units=dict.fromkeys(COST, 0), currency="", reviewers=["", ""])
    return form


def private_directory(folder):
    if (
        folder.is_symlink()
        or folder.resolve().is_relative_to(ROOT)
        or (folder.exists() and folder.stat().st_mode & 0o077)
    ):
        raise ValueError("private directory required")


def prepare(folder):
    private_directory(folder)
    folder.mkdir(mode=0o700, exist_ok=False)
    files = manifest()
    build = rev.digest(files)
    for name in REVIT:
        copyfile(rev.HERE / name, folder / name)
    for name in FORMS:
        copyfile(ROOT / f"harness/r5/external/{name}.csv", folder / f"{name}.csv")
    for key, value in [("manifest", files)] + [(s, blank(s, build)) for s in PRE]:
        (folder / f"{key}.json").write_text(json.dumps(value, indent=2) + "\n")


def check(ok):
    if not ok:
        raise ValueError("invalid receipt")


def reference(x):
    return rev.field(x) and re.fullmatch("[a-z0-9][a-z0-9_-]{2,79}", x)


def day(value):
    parsed = date.fromisoformat(value)
    check(parsed.isoformat() == value)
    return parsed


def load(path):
    result = json.loads(
        jobs.output(path, rev.LIMIT).decode("utf-8"), object_pairs_hook=rev.pairs
    )
    check(type(result) is dict)
    return result


def validate(form, stage, build, parents, today):
    template = blank(stage, build)
    check(type(form) is dict and form.keys() == template.keys())
    for key in ("stage", "build", "schema"):
        check(form[key] == template[key])
    check(form["parents"] == parents)
    check(day(form["issued"]) <= today < day(form["expires"]))
    check(all(reference(form[k]) for k in ("owner", "witness", "signed_record")))
    check(form["owner"] != form["witness"])
    evidence = form["evidence"]
    check(
        type(evidence) is dict
        and evidence.keys() == template["evidence"].keys()
        and all(map(reference, evidence.values()))
    )
    if stage == "B":
        check(form["independent"] is True and form["cleanup_confirmed"] is True)
        check(today < day(form["scanner_valid_until"]))
        for field, valid in (("limits", positive), ("denied", lambda v: v is True)):
            group = form[field]
            check(
                type(group) is dict
                and group.keys() == template[field].keys()
                and all(map(valid, group.values()))
            )
    if stage == "E":
        reviewers = form["reviewers"]
        check(
            type(reviewers) is list
            and len(reviewers) == 2
            and all(map(reference, reviewers))
            and len({form["owner"], form["witness"], *reviewers}) == 4
        )
        check(re.fullmatch("[A-Z]{3}", form["currency"]))
        budget = form["micro_units"]
        check(type(budget) is dict and budget.keys() == template["micro_units"].keys())
        headroom(**budget)


def assess(folder, today):
    private_directory(folder)
    files = manifest()
    build = rev.digest(files)
    summary = dict(
        build=build,
        metadata={},
        digests={},
        execution="NOT_RUN",
        intake="BLOCKED",
        delivery="BLOCKED",
    )
    results = summary["metadata"]
    digests = summary["digests"]
    try:
        check(load(folder / "manifest.json") == files)
    except ERRORS:
        results.update(dict.fromkeys("ABCDEF", "BUILD_MISMATCH"))
        return summary
    try:
        forms = [load(folder / name) for name in REVIT]
        check(rev.pairing(*forms[:2], today, *forms[2:]))
        for proposal, review in zip(forms[:2], forms[2:], strict=True):
            for key in ("valid_from", "expires", "retention_until"):
                day(proposal["workstation"][key])
            for grant in review["grants"].values():
                day(grant["valid_from"])
                day(grant["expires"])
        digests["A"] = rev.digest([build, *forms])
        results["A"] = "REVIEW_ONLY"
    except ERRORS:
        results["A"] = "BLOCKED"
    for stage, deps in PRE.items():
        if not all(d in digests for d in deps):
            results[stage] = "WAITING"
            continue
        try:
            form = load(folder / f"{stage}.json")
            validate(form, stage, build, {d: digests[d] for d in deps}, today)
            digests[stage] = rev.digest(form)
            results[stage] = "REVIEW_ONLY"
        except ERRORS:
            results[stage] = "BLOCKED"
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "check"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare(args.directory)
        result = assess(args.directory, datetime.now(timezone.utc).date())
    except ERRORS:
        raise SystemExit("BLOCKED — use a separate private directory, new for prepare")
    print(json.dumps(result, indent=2))
    if args.action == "check" and "F" not in result["digests"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
