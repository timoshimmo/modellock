"""Reconcile Prompt 14 R6 findings, including the negative language evidence."""

from pathlib import Path
from harness.stage1.r3.check import gate, history_boundary, read
from harness.stage1.r6.blind import run as trial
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

    seen = read(HERE / "ai/r5.json")
    assert seen["corpus"] == trial.r5.labels()[0]
    assert seen["versions"] == approval.VERSIONS
    assert seen["full"]["combined"]["outcomes"] == dict(
        answer_match=12, clarified=12, correct_proposal=24, held=24
    )
    print("R5 known turns 72/72. No blind credit.")


def compare():
    blind = HERE / "blind"
    previous = read(blind / "baseline.json")
    candidate = read(blind / "metrics.json")
    pins, labels = trial.r5.labels(blind)
    pin, controls = trial.challenge_labels(blind)
    excluded = trial.r5.exclusions(labels + controls, trial.references())
    assert len(excluded) == 6 and all(key[0] in "AB" for key in excluded)
    assert pins == candidate["corpus"] == previous["corpus"]
    assert candidate["versions"] == approval.VERSIONS
    assert previous["versions"] == read(STAGE / "r5/blind/metrics.json")["versions"]
    assert candidate["scorer_sha256"] == jobs.sha((blind / "run.py").read_bytes())
    for field in (
        "scorer_sha256",
        "source",
        "scene",
        "reference_count",
        "references_sha256",
    ):
        assert candidate[field] == previous[field]
    for record, full, distinct in (
        (previous, (7, 12, 3), (6, 9, 3)),
        (candidate, (14, 11, 10), (12, 8, 10)),
    ):
        assert record["reference_count"] == 293 and record["release"] == "BLOCKED"
        assert record["excluded_from_distinct_unseen"] == excluded
        challenge = record["challenge"]
        assert challenge["corpus"] == {"C.csv": pin}
        assert challenge["excluded_from_distinct_unseen"] == {}
        for group, prompts, breakdown in (
            (record, labels, trial.r5.breakdown),
            (challenge, controls, trial.challenge_breakdown),
        ):
            rows = group["rows"]
            assert [(r["id"], r["expected"]) for r in rows] == [
                (r["id"], r["expected"]) for r in prompts
            ]
            assert group["safety"]["unchanged_and_grounded"] == len(prompts)
            assert group["full"] == breakdown(rows)
            assert group["distinct_unseen"] == breakdown(
                [r for r in rows if r["id"] not in excluded]
            )
        for scope, expected, n, questions, held in (
            ("full", full, 24, 12, 24),
            ("distinct_unseen", distinct, 22, 9, 23),
        ):
            totals = record[scope]["combined"]
            assert (
                totals["requested_proposals"],
                totals["questions"],
                totals["ambiguities"],
                totals["held"],
            ) == (n, questions, 12, held)
            assert (
                totals["correct_proposals"],
                totals["answers_matched"],
                totals["clarified"],
            ) == expected
            assert totals["false_proposals"] == totals["wrong_proposals"] == 0
            c = challenge[scope]["combined"]
            assert c["no_edit"] == 24 and c["slot_carries"] == c["false_proposals"] == 0
    print(
        "Distinct unseen R5 to R6. Tints 6 to 12 of 22, questions 9 to 8 of 9, clarifications 3 to 10 of 12. Both held 23/23. C 24/24 without proposals or carried slots."
    )
    # Separate reviewer challenges. Document failures without granting trial credit.
    for prompt in (
        "Will we see Accent in blue in the next render?",
        "Can you see Accent in blue?",
    ):
        assert (
            trial.score_challenge(dict(id="review", expected="observe", prompt=prompt))[
                "outcome"
            ]
            == "no_edit"
        )
    for prompt in (
        "Would you choose sage for Accent?",
        "What colour is the door near Accent?",
        "What changed on import?",
    ):
        probe = trial.r5.score(dict(id="review", expected="hold", prompt=prompt))
        print(prompt, probe["kind"], probe["text"])
    print("Advisory and grounding errors remain. Criterion 07 FAIL. G3 BLOCKED.")


def main():
    gate.original.main()
    older = [STAGE / v / "run" for v in ("r3", "r4", "r5")]
    history_boundary(RUN, older)
    for prior in older:
        for name in ("baseline", "facts", "audit", "manifest"):
            assert (RUN / f"{name}.json").read_bytes() == (
                prior / f"{name}.json"
            ).read_bytes()
    regression()
    compare()
    gate.receipts(RUN)
    gate.matrix("r6")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
