"""Content identities for the one-import, single-owner prototype."""

from .jobs import digest, need, encode


def import_id(project, baseline):
    # A project has exactly one successful upload. Reset creates a new project.
    return digest(["import/1", project, baseline])


def seal(checks, job, lineage, capture):
    report = dict(checks, job=job, lineage=lineage, capture=capture)
    return dict(report, id=digest(report))


def index(state, report):
    """Only index receipts after reconstruction from the actual project records."""
    path = report["lineage"]
    refs = dict(
        project=path["project"],
        source=path["source"],
        importRun=path["importRun"],
        baseline=path["baseline"],
        manifest=path["manifest"],
        audit=path["audit"],
        facts=path["facts"],
        turn=path["turn"],
        plan=path["operation"]["id"],
        approval=path["approvalId"],
        scene=path["scene"],
        job=report["job"]["id"],
        capture=report["capture"],
        artifact=report["png"],
        report=report["id"],
    )
    missing = [key for key, value in refs.items() if not value]
    need(not missing, "INCOMPLETE_LINEAGE")
    state["records"][report["id"]] = dict(
        links=refs, turns=path["conversation"], missing=missing
    )
    for identity in set(refs.values()).union(path["conversation"]):
        state["references"].setdefault(identity, []).append(report["id"])


def lookup(state, identity):
    need(identity in state["references"], "UNKNOWN_RESOURCE")
    return {key: state["records"][key] for key in state["references"][identity]}


def require_links(report):
    """Report which references are absent before attempting graph reconstruction."""
    need(type(report) is dict, "INCOMPLETE_LINEAGE:report")
    path = report.get("lineage")
    need(type(path) is dict, "INCOMPLETE_LINEAGE:lineage")
    required = (
        "expectedRGB",
        "project",
        "source",
        "importRun",
        "baseline",
        "manifest",
        "audit",
        "facts",
        "turn",
        "conversation",
        "operation",
        "approvalId",
        "approval",
        "scene",
        "settings",
        "workers",
        "view",
    )
    missing = [k for k in required if not path.get(k)]
    missing.extend(k for k in ("job", "capture", "png", "id") if not report.get(k))
    for parent, keys in {
        "operation": ("id", "baseline", "source", "manifest", "target", "versions"),
        "approval": ("id", "project", "baseline", "result", "verification"),
        "view": ("name", "camera", "revision"),
        "settings": ("id", "resolution", "engine", "device"),
        "workers": (
            "executor",
            "guidance",
            "importer",
            "inventory",
            "launcher",
            "pipeline",
            "planner",
            "policy",
            "provenance",
            "renderer",
            "verifier",
        ),
    }.items():
        for key in keys:
            if type(path.get(parent)) is not dict or not path[parent].get(key):
                missing.append(parent + "." + key)
    job = report.get("job")
    for key in ("id", "binding", "events"):
        if type(job) is not dict or not job.get(key):
            missing.append("job." + key)
    if type(job) is dict:
        events = job.get("events")
        if (
            not isinstance(events, list)
            or not events
            or not isinstance(events[-1], dict)
            or "at" not in events[-1]
        ):
            missing.append("job.events[-1].at")
    if path.get("missing") != []:
        missing.append("missing")
    need(not missing, "INCOMPLETE_LINEAGE:" + ",".join(missing))


def match_links(actual, expected, field=""):
    """Find the first divergent path without copying untrusted values into errors."""
    if type(actual) is type(expected) is dict:
        for name, item in expected.items():
            child = f"{field}.{name}" if field else name
            need(name in actual, "INCOMPLETE_LINEAGE:" + child)
            match_links(actual[name], item, child)
        need(len(actual) == len(expected), "INVALID_LINEAGE:" + (field or "lineage"))
    elif type(actual) is type(expected) is list and len(actual) == len(expected):
        for i, item in enumerate(expected):
            match_links(actual[i], item, f"{field}[{i}]")
    else:
        need(encode(actual) == encode(expected), "INVALID_LINEAGE:" + field)
