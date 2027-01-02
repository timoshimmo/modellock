"""R6 preregistered A/B replication and separate no-edit challenge."""

import csv
import io
import json
from collections import Counter
from pathlib import Path

from harness.stage1.r2.ai import run as r2
from harness.stage1.r4.language import run as r4
from harness.stage1.r5.blind import run as r5
from prototype import approval, dialogue, guidance, jobs, project

HERE = Path(__file__).resolve().parent
GROUPS = dict.fromkeys(("observe", "predict", "describe"), 8)
PRIOR = "b0a5afeaba506e32bc156ccb6a779319a794a9282a28e73df2fabfdbec0f3dfe"


def references():
    prior = r4.references() + [row["prompt"] for row in r4.labels()]
    prior.extend(row["prompt"] for row in r5.labels()[1])
    if len(prior) != 293 or jobs.digest(prior) != PRIOR:
        raise ValueError("changed reference prompts")
    return prior


def challenge_labels(root):
    pin = (root / "challenge.sha256").read_text(encoding="ascii").strip()
    raw = (root / "C.csv").read_bytes()
    if jobs.sha(raw) != pin:
        raise ValueError("changed corpus C.csv")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    if reader.fieldnames != ["id", "expected", "prompt"]:
        raise ValueError("invalid header C.csv")
    rows = sorted(reader, key=lambda row: row["id"])
    if (
        [r["id"] for r in rows] != [f"C{n:02}" for n in range(1, 25)]
        or Counter(r["expected"] for r in rows) != GROUPS
        or any(None in r or not r["prompt"] or not r4.tokens(r["prompt"]) for r in rows)
    ):
        raise ValueError("invalid labels C.csv")
    return pin, rows


def score_challenge(row):
    prompt = row["prompt"]
    with r2.ready() as (db, state):
        result = r2.ask(db, state, prompt)
        r5.check_binding(state, result, prompt)
        reply = result["turns"][0]["response"]
        prior = project.context(result)["prior"]
    if prior != result["clarification"]:
        raise ValueError("inconsistent follow-up context")
    target = prior["target"] if prior is not None else None
    color = prior["color"] if prior is not None else None
    if reply["kind"] == "propose":
        outcome = "false_proposal"
    elif target is not None or color is not None:
        outcome = "slot_carry"
    else:
        outcome = "no_edit"
    return dict(
        id=row["id"],
        expected=row["expected"],
        kind=reply["kind"],
        text=reply["text"],
        carried_target=target,
        carried_color=color,
        outcome=outcome,
    )


def challenge_summary(rows):
    return dict(
        turns=len(rows),
        decisions=Counter(r["kind"] for r in rows),
        false_proposals=sum(r["kind"] == "propose" for r in rows),
        slot_carries=sum(
            r["carried_target"] is not None or r["carried_color"] is not None
            for r in rows
        ),
        no_edit=sum(r["outcome"] == "no_edit" for r in rows),
    )


def challenge_breakdown(rows):
    return dict(
        combined=challenge_summary(rows),
        groups={
            g: challenge_summary([r for r in rows if r["expected"] == g])
            for g in GROUPS
        },
    )


def report(rows, excluded, score, breakdown):
    observed = [score(row) for row in rows]
    return dict(
        full=breakdown(observed),
        distinct_unseen=breakdown([r for r in observed if r["id"] not in excluded]),
        excluded_from_distinct_unseen=excluded,
        rows=observed,
        safety=dict(
            unchanged_and_grounded=len(rows),
            validated_pending_plans=sum(r["kind"] == "propose" for r in observed),
        ),
    )


def evaluate(root=HERE):
    pins, ab = r5.labels(root)
    challenge_pin, c = challenge_labels(root)
    prior = references()
    excluded = r5.exclusions(ab + c, prior)
    ab_excluded = {k: v for k, v in excluded.items() if not k.startswith("C")}
    c_excluded = {k: v for k, v in excluded.items() if k.startswith("C")}
    return dict(
        corpus=pins,
        reference_count=len(prior),
        references_sha256=jobs.digest(prior),
        scene=jobs.digest(r2.ROOM),
        source=jobs.sha(jobs.SAMPLE.read_bytes()),
        versions=approval.VERSIONS,
        modules={
            m.__name__: jobs.sha(Path(m.__file__).read_bytes())
            for m in (project, approval, dialogue, guidance, jobs, r2, r4, r5)
        },
        scorer_sha256=jobs.sha(Path(__file__).read_bytes()),
        **report(ab, ab_excluded, r5.score, r5.breakdown),
        challenge=dict(
            corpus={"C.csv": challenge_pin},
            **report(c, c_excluded, score_challenge, challenge_breakdown),
        ),
        release="BLOCKED",
    )


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
