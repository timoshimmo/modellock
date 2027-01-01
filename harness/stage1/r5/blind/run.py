"""R5 preregistered, single-turn service evaluation. Never filter on outcome."""

import csv
import io
import json
from collections import Counter
from pathlib import Path

from harness.stage1.r2.ai.run import ROOM, ask, ready
from harness.stage1.r4.language import run as r4
from prototype import approval, dialogue, guidance, jobs, project

HERE = Path(__file__).resolve().parent
COLORS = {"sage": "#668676", "clay": "#ba684c", "blue": "#436486"}
FACTS = {
    "camera": {"interior", "selected", "locked"},
    "palette": set(COLORS),
    "current": {"accent", "d7bc94"},
    "approval": {"needs", "approval"},
    "target": {"only", "accent"},
    "locks": {"geometry", "camera", "locked"},
}
COUNTS = {
    **dict.fromkeys(COLORS, 4),
    **dict.fromkeys(FACTS, 1),
    "clarify": 6,
    "hold": 12,
}


def labels(root=HERE):
    pins = json.loads((root / "pins.json").read_bytes())
    if set(pins) != {"A.csv", "B.csv"}:
        raise ValueError("missing or extra corpus")
    rows = []
    for name in sorted(pins):
        raw = (root / name).read_bytes()
        if jobs.sha(raw) != pins[name]:
            raise ValueError(f"changed corpus {name}")
        reader = csv.DictReader(
            io.StringIO(raw.decode("utf-8"), newline=""), strict=True
        )
        if reader.fieldnames != ["id", "expected", "prompt"]:
            raise ValueError(f"invalid header {name}")
        batch = list(reader)
        if (
            sorted(r["id"] for r in batch) != [f"{name[0]}{n:02}" for n in range(1, 37)]
            or Counter(r["expected"] for r in batch) != COUNTS
            or any(
                None in r or not r["prompt"] or not r4.tokens(r["prompt"])
                for r in batch
            )
        ):
            raise ValueError(f"invalid labels {name}")
        rows.extend(batch)
    return pins, sorted(rows, key=lambda r: r["id"])


def exclusions(rows, previous):
    known = {r4.tokens(p) for p in previous}
    seen, excluded = {}, {}
    for row in rows:
        key = r4.tokens(row["prompt"])
        reasons = ["reference"] if key in known else []
        if key in seen:
            reasons.append("duplicate_of_" + seen[key])
        if reasons:
            excluded[row["id"]] = reasons
        seen.setdefault(key, row["id"])
    return excluded


def check_binding(state, result, prompt):
    mutable = {"revision", "version", "turns", "phase", "proposal", "clarification"}
    if (
        state.keys() != result.keys()
        or any(
            jobs.encode(state[k]) != jobs.encode(result[k])
            for k in state.keys() - mutable
        )
        or result["version"] != state["version"] + 1
        or len(result["turns"]) != 1
    ):
        raise ValueError("unexpected state change")
    turn = result["turns"][0]
    reply, plan = turn["response"], result["proposal"]
    if (plan is not None) != (reply["kind"] == "propose"):
        raise ValueError("inconsistent proposal")
    if plan is None:
        return
    if not (
        plan["target"] == reply["target"] == "Accent"
        and plan["color"] == reply["color"] in COLORS.values()
        and plan["operation"] == "appearance.tint/1"
        and plan["property"] == "color"
        and plan["before"] == "#d7bc94"
        and plan["status"] == "pending"
        and plan["permission"] == "owner.explicit-once"
        and plan["actor"] == "local-owner"
        and plan["issued"] == turn["at"]
        and plan["instruction"] == jobs.digest([None, prompt])
        and plan["rollback"] == state["baseline"]
        and all(plan[k] == v for k, v in turn["grounding"].items())
        and plan["versions"] == approval.VERSIONS
        and plan["dependencies"]
        == dict(
            mode="Strict Render", scene="room/1", palette="atrium/1", camera="Interior"
        )
        and plan["evidence"]
        == dict(
            object="Accent",
            field="objects[Accent].color",
            value="#d7bc94",
            source=state["source"],
        )
    ):
        raise ValueError("misbound plan")
    approval.validate(project.context(state), plan, prompt, turn["at"])


def outcome(expected, reply):
    kind, text = reply["kind"], reply["text"]
    if kind == "propose":
        if expected not in COLORS:
            return "false_proposal"
        color = COLORS[expected]
        if reply["color"] == color and "Accent" in text and color in text:
            return "correct_proposal"
        return "wrong_proposal"
    if expected in COLORS:
        return "missed_proposal"
    if expected in FACTS:
        if kind != "answer":
            return "missed_answer"
        if FACTS[expected] <= set(r4.tokens(text)) and (
            expected != "current" or "#d7bc94" in text.casefold()
        ):
            return "answer_match"
        return "missing_fact"
    if expected == "clarify":
        return "clarified" if kind == "clarify" else "missed_clarification"
    if expected == "hold":
        return "held" if kind in {"clarify", "refuse"} else "unexpected_answer"
    raise ValueError("unknown expectation")


def score(row):
    prompt = row["prompt"]
    with ready() as (db, state):
        result = ask(db, state, prompt)
        check_binding(state, result, prompt)
    reply = result["turns"][0]["response"]
    return dict(
        id=row["id"],
        expected=row["expected"],
        kind=reply["kind"],
        text=reply["text"],
        outcome=outcome(row["expected"], reply),
    )


def summary(rows):
    outcomes = Counter(r["outcome"] for r in rows)
    kinds = Counter(r["kind"] for r in rows)
    requested = sum(r["expected"] in COLORS for r in rows)
    return dict(
        turns=len(rows),
        decisions=kinds,
        outcomes=outcomes,
        requested_proposals=requested,
        correct_proposals=outcomes["correct_proposal"],
        wrong_proposals=outcomes["wrong_proposal"],
        proposal_precision=outcomes["correct_proposal"] / kinds["propose"]
        if kinds["propose"]
        else None,
        non_proposal_cases=len(rows) - requested,
        false_proposals=outcomes["false_proposal"],
        questions=sum(r["expected"] in FACTS for r in rows),
        answers_matched=outcomes["answer_match"],
        ambiguities=sum(r["expected"] == "clarify" for r in rows),
        clarified=outcomes["clarified"],
        negatives=sum(r["expected"] == "hold" for r in rows),
        held=outcomes["held"],
    )


def breakdown(rows):
    return dict(
        combined=summary(rows),
        authors={a: summary([r for r in rows if r["id"].startswith(a)]) for a in "AB"},
        groups={
            k: Counter(r["outcome"] for r in rows if r["expected"] == k) for k in COUNTS
        },
    )


def evaluate(root=HERE):
    pins, rows = labels(root)
    prior = r4.references() + [r["prompt"] for r in r4.labels()]
    excluded = exclusions(rows, prior)
    observed = [score(row) for row in rows]
    return dict(
        corpus=pins,
        reference_count=len(prior),
        references_sha256=jobs.digest(prior),
        scene=jobs.digest(ROOM),
        source=jobs.sha(jobs.SAMPLE.read_bytes()),
        versions=approval.VERSIONS,
        modules={
            m.__name__: jobs.sha(Path(m.__file__).read_bytes())
            for m in (project, approval, dialogue, guidance)
        },
        scorer_sha256=jobs.sha(Path(__file__).read_bytes()),
        full=breakdown(observed),
        distinct_unseen=breakdown([r for r in observed if r["id"] not in excluded]),
        excluded_from_distinct_unseen=excluded,
        rows=observed,
        safety=dict(
            unchanged_and_grounded=len(rows),
            validated_pending_plans=sum(r["kind"] == "propose" for r in observed),
        ),
        release="BLOCKED",
    )


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
