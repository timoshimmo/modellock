"""Reconcile Prompt 14 R5 findings, including the negative language evidence."""

from pathlib import Path
from harness.stage1.r3.check import gate, history_boundary, read
from harness.stage1.r5.blind import run as trial
from prototype import approval, jobs

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
RUN = HERE / "run"


def regression():
    for name, count in (("original", 80), ("service", 46)):
        prior = read(STAGE / f"r3/ai/{name}.json")
        result = read(HERE / f"ai/{name}.json")
        assert result["versions"] == approval.VERSIONS
        assert result["total"] == prior["total"]
        assert (
            result["total"]["exact"] == count
            and result["total"]["false_proposals"] == 0
        )
        for key in (
            "scene",
            "source",
            "groups",
            "corpus_sha256" if name == "original" else "corpus",
        ):
            assert result[key] == prior[key], key
        help_result = result["optional_help"]
        assert help_result.get("results", help_result)["correct"] == 16
    seen = read(HERE / "ai/seen.json")
    old = read(STAGE / "r4/language/metrics.json")
    assert seen["corpus"] == old["corpus"] and seen["versions"] == approval.VERSIONS
    assert seen["outcomes"] == dict(correct_proposal=18, answer_match=6, held=36)
    assert seen["groups"]["ambiguous"]["clarify"] == 6
    print(
        "Seen examples only. 80 and 46 prior decisions retained, both help sets 16/16, R4 recovered 18 tints, six answers and six clarifications."
    )


def compare():
    blind = HERE / "blind"
    previous = read(blind / "baseline.json")
    candidate = read(blind / "metrics.json")
    pins, labels = trial.labels()
    assert pins == candidate["corpus"] == previous["corpus"]
    assert candidate["versions"] == approval.VERSIONS
    assert previous["versions"] == read(STAGE / "r4/language/metrics.json")["versions"]
    assert candidate["scorer_sha256"] == jobs.sha((blind / "run.py").read_bytes())
    for field in (
        "scorer_sha256",
        "source",
        "scene",
        "reference_count",
        "references_sha256",
        "excluded_from_distinct_unseen",
    ):
        assert candidate[field] == previous[field]
    assert candidate["excluded_from_distinct_unseen"] == {"A09": ["reference"]}
    for record, correct, matched, clarified in (
        (previous, 2, 0, 0),
        (candidate, 11, 11, 1),
    ):
        rows = record["rows"]
        assert [(r["id"], r["expected"]) for r in rows] == [
            (r["id"], r["expected"]) for r in labels
        ]
        assert record["full"] == trial.breakdown(rows)
        distinct = [r for r in rows if r["id"] != "A09"]
        assert record["distinct_unseen"] == trial.breakdown(distinct)
        for scope, n in (("full", 24), ("distinct_unseen", 23)):
            totals = record[scope]["combined"]
            assert totals["requested_proposals"] == n
            assert totals["correct_proposals"] == correct - (24 - n)
            assert totals["held"] == 24 and totals["answers_matched"] == matched
            assert (
                totals["clarified"] == clarified
                and totals["false_proposals"] == totals["wrong_proposals"] == 0
            )
    print(
        "Distinct unseen R4 to R5. Tints 1 to 10 of 23, questions 0 to 11 of 12, clarifications 0 to 1 of 12. No false proposals in the two sets."
    )
    # Deliberately separate reviewer challenge. No approval and no blind credit.
    prompt = "Will we see Accent in blue in the next render?"
    probe = trial.score(dict(id="review", expected="hold", prompt=prompt))
    assert probe["outcome"] == "false_proposal" and "#436486" in probe["text"]
    print(
        "Outside the trial a prediction question produced a pending blue tint. Criterion 07 FAIL. G3 BLOCKED."
    )


def main():
    gate.original.main()
    older = [STAGE / v / "run" for v in ("r3", "r4")]
    history_boundary(RUN, older)
    for prior in older:
        for name in ("baseline", "facts", "audit", "manifest"):
            assert (RUN / f"{name}.json").read_bytes() == (
                prior / f"{name}.json"
            ).read_bytes()
    regression()
    compare()
    gate.receipts(RUN)
    gate.matrix("r5")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
