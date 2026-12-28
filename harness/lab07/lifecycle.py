"""Offline lineage controls. No automatic cross-baseline targeting."""

from collections import defaultdict
import json

from model import Snapshot, seal, encode, digest


def sidecar(blob):
    x = Snapshot.model_validate_json(blob)
    return {
        o.id: dict(
            baseline=x.baseline.id,
            project=x.project.id,
            source=x.source.sha256,
            reference=o.sourceId,
            kind=o.kind,
        )
        for o in x.scene.objects
    }


def correspondence(before, after, links):
    """Classify explicit candidate edges. Accept no automatic transfer."""
    old, new = sidecar(before), sidecar(after)
    if (
        Snapshot.model_validate_json(before).project.id
        != Snapshot.model_validate_json(after).project.id
    ):
        raise ValueError("different projects")
    outgoing, incoming = defaultdict(set), defaultdict(set)
    for a, b in links:
        if a not in old or b not in new:
            raise ValueError("unbound reference")
        outgoing[a].add(b)
        incoming[b].add(a)
    result = []
    for a in sorted(old):
        targets = sorted(outgoing[a])
        many = any(len(incoming[b]) > 1 for b in targets)
        if not targets:
            status = "MISSING"
        elif len(targets) > 1:
            status = "AMBIGUOUS" if many else "SPLIT_CANDIDATE"
        elif many:
            status = "MERGE_CANDIDATE"
        elif old[a]["kind"] != new[targets[0]]["kind"]:
            status = "AMBIGUOUS"
        else:
            status = "REVIEW"
        result.append((a, targets, status))
    return result + [(None, [b], "ADDED") for b in sorted(new) if b not in incoming]


def migrate_legacy(blob):
    """Read the controlled 0.6.0 lab shape, moving nodes to objects."""
    old = json.loads(blob)
    previous = old.pop("baseline")
    if old["schemaVersion"] != "0.6.0" or "objects" in old["scene"]:
        raise ValueError("unsupported version or ambiguous keys")
    if previous["id"] != digest([old, previous["previous"]]):
        raise ValueError("legacy digest")
    old["scene"]["objects"] = old["scene"].pop("nodes")
    old["schemaVersion"] = "0.7.0"
    return seal(old, previous["id"])


def archive(blob, directory):
    snap = Snapshot.model_validate_json(blob)
    if encode(snap.model_dump(mode="json")) != blob.strip():
        raise ValueError("noncanonical input")
    with (directory / snap.baseline.id).open("xb") as out:
        out.write(blob)
    return snap.baseline.id
