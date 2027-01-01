"""R4 release gate. A reproduced language failure is a release blocker."""

from pathlib import Path

from harness.stage1.r3.check import gate, history_boundary, read, regression

HERE = Path(__file__).resolve().parent
RUN = HERE / "run"


def main():
    gate.original.main()
    history_boundary(RUN)
    for name in ("baseline", "facts", "audit", "manifest"):
        assert (RUN / (name + ".json")).read_bytes() == (
            HERE.parent / "r3/run" / (name + ".json")
        ).read_bytes()
    regression()
    blind = read(HERE / "language/metrics.json")
    assert blind["decisions"] == {"refuse": 60}
    assert blind["requested_proposals"] == 18 and blind["correct_proposals"] == 0
    assert blind["false_proposals"] == 0 and blind["proposal_precision"] is None
    print("Blind requests refused 60/60. No proposal precision estimate. G3 BLOCKED.")
    gate.receipts(RUN)
    gate.matrix("r4")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
