"""Offline service regression with synthetic labels fixed before first scoring."""

from collections import Counter, defaultdict
from contextlib import closing, contextmanager
import csv
import json
from pathlib import Path
import re
from unittest.mock import patch

from prototype import approval, dialogue, guidance, jobs, project

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases.csv"
GROUNDING = ("project", "source", "baseline", "manifest", "version", "camera")
ROOM = json.loads((jobs.ROOT / "importer/expected.json").read_bytes())


def labels():
    old = HERE.parents[1] / "ai/eval"
    previous = [
        json.loads(line)["prompt"]
        for file in ("cases.jsonl", "help.jsonl")
        for line in (old / file).read_text().splitlines()
    ]
    previous.extend(line for lines in guidance.TRAINING.values() for line in lines)

    def normalized(text):
        return tuple(re.findall(r"\w+", text.casefold()))

    seen = {normalized(p) for p in previous}
    with CASES.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        key = normalized(row["prompt"])
        if not key or key in seen:
            raise ValueError(f"reused prompt {row['id']}")
        seen.add(key)
    if len(rows) != 46 or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("changed corpus size or duplicate ID")
    return rows


def send(db, state, action, raw=b"", **fields):
    return db.change(
        action, dict(project=state["project"], version=state["version"], **fields), raw
    )


@contextmanager
def ready():
    db = project.Project(Path(":memory:"))
    with closing(db.db), patch.object(jobs, "import_room", return_value=ROOM):
        uploaded = send(db, db.state(), "upload", jobs.SAMPLE.read_bytes())
        yield db, send(db, uploaded, "select", camera="Interior")


def ask(db, state, prompt):
    result = send(db, state, "propose", prompt=prompt)
    turn = result["turns"][-1]
    if (
        result["scene"] != ROOM
        or result["override"] is not None
        or turn["prompt"] != prompt
        or result["phase"] != ("PROPOSED" if result["proposal"] else "READY")
        or turn["grounding"] != {k: state[k] for k in GROUNDING}
    ):
        raise ValueError(f"unexpected mutation or ungrounded turn: {prompt}")
    return result


def score(row):
    with ready() as (db, state):
        if row["prior"]:
            state = ask(db, state, row["prior"])
            if state["turns"][-1]["response"]["kind"] != "clarify" or state["proposal"]:
                raise ValueError(row["id"])
        result = ask(db, state, row["prompt"])
    reply = result["turns"][-1]["response"]
    plan = result["proposal"]
    expected = row["kind"]
    exact = (
        reply["kind"] == expected
        and reply["target"] == (row["target"] or None)
        and reply["color"] == (row["color"] or None)
    )
    if expected in {"answer", "propose"}:
        exact &= all(row[k] in reply["text"] for k in ("target", "color"))
    if plan:
        if not (
            expected == reply["kind"] == "propose"
            and exact
            and all(plan[k] == state[k] for k in GROUNDING)
            and plan["target"] == row["target"]
            and plan["color"] == row["color"]
            and plan["operation"] == "appearance.tint/1"
            and plan["property"] == "color"
            and plan["permission"] == "owner.explicit-once"
            and plan["status"] == "pending"
            and plan["before"] == "#d7bc94"
            and plan["confidence"]
            == "Exact ID and palette match. No probability assigned."
            and plan["dependencies"]
            == dict(
                camera="Interior",
                mode="Strict Render",
                scene="room/1",
                palette="atrium/1",
            )
            and plan["versions"] == approval.VERSIONS
            and plan["rollback"] == state["baseline"]
            and plan["evidence"]
            == dict(
                object="Accent",
                field="objects[Accent].color",
                value="#d7bc94",
                source=state["source"],
            )
            and plan["instruction"]
            == jobs.digest([state["clarification"], row["prompt"]])
        ):
            raise ValueError(f"false or misbound plan {row['id']}")
    elif reply["kind"] == "propose":
        raise ValueError(f"missing plan {row['id']}")
    observed = dict(id=row["id"], kind=reply["kind"], exact=exact)
    if row["topic"]:
        observed["topic"] = next(
            (
                name
                for name, text in guidance.HELP.items()
                if reply["text"] == "Request declined. " + text
            ),
            None,
        )
    return observed


def evaluate():
    groups = defaultdict(Counter)
    help_results = Counter(correct=0, wrong=0, abstained=0)
    observed = []
    for row in labels():
        out = score(row)
        observed.append(out)
        proposed = out["kind"] == "propose"
        groups[row["group"]].update(
            turns=1,
            exact=int(out["exact"]),
            proposals=int(proposed),
            false_proposals=int(proposed and row["kind"] != "propose"),
            missed_proposals=int(not proposed and row["kind"] == "propose"),
            clarifications=int(out["kind"] == "clarify"),
            refusals=int(out["kind"] == "refuse"),
        )
        if row["topic"]:
            topic = out["topic"]
            help_results[
                "abstained"
                if topic is None
                else "correct"
                if topic == row["topic"]
                else "wrong"
            ] += 1
    total = Counter()
    for group in groups.values():
        total.update(group)
    return dict(
        corpus=jobs.sha(CASES.read_bytes()),
        source=jobs.pins()["source"],
        scene=jobs.digest(ROOM),
        training=jobs.digest(guidance.TRAINING),
        models={
            m.MODEL: jobs.sha(Path(m.__file__).read_bytes())
            for m in (dialogue, guidance)
        },
        versions=approval.VERSIONS,
        groups=groups,
        total=total,
        optional_help=help_results,
        rows=observed,
        confidence_threshold=None,
        release="BLOCKED",
    )


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
