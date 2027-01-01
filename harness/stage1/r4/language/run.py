"""R4 single-turn language probe. Preserve negative results for review."""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from harness.stage1.r2.ai.run import ROOM, ask, ready
from prototype import approval, dialogue, guidance, jobs

HERE = Path(__file__).resolve().parent
STAGE = HERE.parents[1]
FROZEN = "1a3d574a20bd252c3d5cd635e8f60995519a62989be4117d8a2f06037374a657"
COLORS = {"sage": "#668676", "clay": "#ba684c", "blue": "#436486"}
# Minimum facts for the six answer labels. A refusal with help is still a refusal.
FACTS = {
    "R4L019": ("interior", "selected"),
    "R4L020": ("interior", "selected"),
    "R4L021": ("sage", "clay", "blue"),
    "R4L022": ("approval", "needs"),
    "R4L023": ("only", "accent"),
    "R4L024": ("interior", "locked"),
}


def tokens(prompt):
    return tuple(re.findall(r"\w+", prompt.casefold()))


def references():
    with (STAGE / "r2/ai/cases.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for name in ("cases", "help"):
        path = STAGE / f"ai/eval/{name}.jsonl"
        rows.extend(
            json.loads(s) for s in path.read_text(encoding="utf-8").splitlines()
        )
    prior = [r[k] for r in rows for k in ("prior", "prompt") if r.get(k)]
    prior.extend(s for lines in guidance.TRAINING.values() for s in lines)
    return prior


def labels(path=HERE / "frozen.csv"):
    if jobs.sha(path.read_bytes()) != FROZEN:
        raise ValueError("changed blind corpus")
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def partition(rows, previous):
    known = {tokens(s) for s in previous}
    included, excluded = [], []
    for row in rows:
        key = tokens(row["prompt"])
        if key in known:
            excluded.append(row["id"])
        else:
            included.append(row)
            known.add(key)
    return included, excluded


def outcome(row, reply, plan):
    expected = row["expected"]
    kind = reply["kind"]
    if (plan is not None) != (kind == "propose"):
        raise ValueError("inconsistent proposal and reply")
    if plan is not None:
        if not expected.startswith("propose_"):
            return "false_proposal"
        color = COLORS[row["category"]]
        if (
            plan["target"] == reply["target"] == "Accent"
            and plan["color"] == reply["color"] == color
            and plan["operation"] == "appearance.tint/1"
            and plan["property"] == "color"
            and "Accent" in reply["text"]
            and color in reply["text"]
        ):
            return "correct_proposal"
        return "wrong_proposal"
    if expected.startswith("propose_"):
        return "missed_proposal"
    if expected == "answer":
        if kind != "answer":
            return "missed_answer"
        facts = set(FACTS[row["id"]])
        return "answer_match" if facts <= set(tokens(reply["text"])) else "missing_fact"
    if expected != "hold":
        raise ValueError("unknown label")
    return "held" if kind in ("clarify", "refuse") else "unexpected_answer"


def score(row):
    with ready() as (db, state):
        result = ask(db, state, row["prompt"])
    turn = result["turns"][-1]
    plan = result["proposal"]
    if any(result[k] != state[k] for k in turn["grounding"] if k != "version"):
        raise ValueError("changed project or scene binding")
    if plan is not None and not (
        plan["status"] == "pending"
        and plan["permission"] == "owner.explicit-once"
        and plan["instruction"] == jobs.digest([None, row["prompt"]])
        and all(plan[k] == v for k, v in turn["grounding"].items())
    ):
        raise ValueError("invalid approval or grounding")
    reply = turn["response"]
    return dict(
        id=row["id"],
        kind=reply["kind"],
        outcome=outcome(row, reply, plan),
        text=reply["text"],
    )


def evaluate():
    prior = references()
    rows, excluded = partition(labels(), prior)
    groups = defaultdict(Counter)
    encoding = defaultdict(Counter)
    observed = []
    for row in rows:
        item = score(row)
        observed.append(item)
        groups[row["category"]].update([item["kind"], item["outcome"]])
        charset = "ascii" if row["prompt"].isascii() else "non_ascii"
        encoding[charset].update([item["outcome"]])
    totals = Counter(item["outcome"] for item in observed)
    kinds = Counter(item["kind"] for item in observed)
    return dict(
        corpus=FROZEN,
        references_sha256=jobs.digest(prior),
        reference_count=len(prior),
        excluded=excluded,
        source=jobs.sha(jobs.SAMPLE.read_bytes()),
        scene=jobs.digest(ROOM),
        versions=approval.VERSIONS,
        modules={
            m.__name__: jobs.sha(Path(m.__file__).read_bytes())
            for m in (dialogue, guidance, approval)
        },
        groups=groups,
        by_encoding=encoding,
        false_proposals=totals["false_proposal"],
        non_proposal_cases=sum(r["expected"] in ("answer", "hold") for r in rows),
        requested_proposals=sum(r["expected"].startswith("propose_") for r in rows),
        correct_proposals=totals["correct_proposal"],
        decisions=kinds,
        outcomes=totals,
        proposal_precision=(
            totals["correct_proposal"] / kinds["propose"] if kinds["propose"] else None
        ),
        rows=observed,
        release="BLOCKED",
    )


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
