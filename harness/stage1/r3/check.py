"""Cross-revision guards for the local Prompt 14 trial."""

from contextlib import closing
import json
from pathlib import Path

from harness.stage1.r2 import check as gate
from prototype import approval, jobs, project

HERE = Path(__file__).resolve().parent
RUN = HERE / "run"


def read(path):
    return json.loads(path.read_bytes())


def history_boundary(run=RUN, prior_turns=()):
    # R1 and R2 never become current simply because they use the same room.
    r1, r2 = (HERE.parent / v / "run" for v in ("r1", "r2"))
    versions = []
    for folder in (r1, r2, run):
        baseline = read(folder / "baseline.json")
        assert baseline["source"] == jobs.pins()["source"]
        assert baseline["scene"] == jobs.pins()["scene"]
        assert baseline["schema"] == "room/1"
        for field in ("manifest", "facts", "audit"):
            assert baseline[field] == jobs.sha(
                (folder / (field + ".json")).read_bytes()
            )
        versions.append(
            tuple(
                read(folder / (name + ".json"))["schema"]
                for name in ("manifest", "facts", "audit")
            )
        )
    assert versions == [
        ("protected/2", "fbx-facts/1", "import-audit/1"),
        *[("protected/2", "fbx-facts/2", "import-audit/2")] * 2,
    ]
    for name in ("baseline", "facts", "manifest", "audit"):
        assert (r2 / (name + ".json")).read_bytes() == (
            run / (name + ".json")
        ).read_bytes()
    # Restore the exact archived prefix into an isolated, disposable database.
    # It must stop at the first incompatible import or historical turn.
    for folder, stop in (
        (r1, "upload"),
        (r2, "propose"),
        *((p, "propose") for p in prior_turns),
    ):
        store = project.Project(Path(":memory:"))
        with closing(store.db):
            for path in (
                jobs.LAB / "stage1/blocked.fbx",
                jobs.SAMPLE,
                jobs.ROOT / "importer/expected.json",
                *(
                    folder / f"{k}.json"
                    for k in ("facts", "audit", "manifest", "baseline")
                ),
            ):
                store.store(path.read_bytes())
            for event in read(folder / "history.json"):
                state = store.state()
                store.append(state["revision"], event)
                if event["action"] == stop and (
                    stop != "upload" or "baseline" in event
                ):
                    try:
                        store.state()
                    except jobs.Denied:
                        break
                    raise AssertionError("old history admitted")
            else:
                raise AssertionError("missing historical control")
    print(
        "Imported room stable. Rejected R1 import and old turns from",
        "R2",
        *[p.parent.name.upper() for p in prior_turns],
    )


def regression():
    old = read(HERE.parent / "ai/eval/metrics.json")
    new = read(HERE / "ai/original.json")
    assert new["versions"] == approval.VERSIONS
    assert new == dict(old, versions=approval.VERSIONS)
    old = read(HERE.parent / "r2/ai/metrics.json")
    new = read(HERE / "ai/service.json")
    assert all(
        old[k] == new[k]
        for k in ("corpus", "training", "scene", "source", "optional_help")
    )
    assert new["versions"] == approval.VERSIONS and new["total"]["false_proposals"] == 0
    recovered = set()
    for before, after in zip(old["rows"], new["rows"], strict=True):
        assert after["id"] == before["id"] and after["exact"]
        if before["exact"]:
            assert before == after
        else:
            recovered.add(after["id"])
    assert recovered == {"G4", "P5", "P6", "F3", "A6", "A7"}
    print("Original 80 decisions retained. Six previously seen misses corrected.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    gate.original.main()
    history_boundary()
    regression()
    gate.receipts(RUN)
    gate.matrix("r3")
