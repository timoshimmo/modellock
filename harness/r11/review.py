"""Reconcile R11 observations with the exit matrix and frozen trace pairs."""

import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_bytes())


def check():
    camera, textures, reuse, blind, preview = [
        read(k + "/evidence.json")
        for k in ("camera", "textures", "reuse", "blind", "preview")
    ]
    assert all(
        r["delivery"] == "BLOCKED" for r in (camera, textures, reuse, blind, preview)
    )
    assert preview["approval"] == "PENDING"
    assert blind["human_returns"] == 0 and blind["candidates"] == 10
    assert blind["plate"] == read("../r10/views/evidence.json")["plates"]["raw"]
    assert len(textures["assets"]) == 4 and set(textures["engines"]) == {
        "cycles",
        "mitsuba",
    }
    assert set(camera["frames"]) == {"control", "shift", "crop"}
    for case in camera["frames"].values():
        assert case["staged"]["rgb8"] == case["source"]["rgb8"]
        assert (
            case["staged"]["camera_changes"] and case["imported"]["changed_labels"] > 0
        )
    assert set(preview["views"]) == {"FX01", "FX02", "FX03", "FX04A", "FX04B"}
    assert [run["view"] for run in reuse["runs"]] == ["FX04A", "FX04B", "FX04A"]
    assert preview["split"] == dict(single=710, pooled=[710, 711], reference=712)
    for run in reuse["runs"]:
        frame = preview["views"][run["view"]]["mitsuba"]["frames"]["710"]
        assert run["cold_match"] is True and all(
            frame[k] == run[k] for k in ("job", "capture", "rgb16")
        )
    docs = ROOT / "docs/stage-0"
    text = (docs / "remediation-r11.md").read_text()
    rows = re.findall(r"^\| (\d\d) \| ([A-Z ]+) \|", text, re.M)
    assert rows == [
        (f"{i:02}", "PASS" if i in (1, 5, 6, 7, 8) else "FAIL") for i in range(1, 15)
    ]
    assert "HOLD Stage 1" in text
    with (docs / "coverage.csv").open(newline="") as stream:
        pairs = {(r["requirement"], r["test"]) for r in csv.DictReader(stream)}
    refs = re.findall(r"([A-Z]+-FR-\d{3}) / ([A-Z]+-QA-\d{3})", text)
    assert len(refs) >= 5 and set(refs) <= pairs
    for url in re.findall(r"\]\(([^)]+)\)", text):
        assert (docs / url).is_file(), url
    print(
        "R11 local controls matched. Revit NOT_RUN. Five bounded passes, nine failures. Stage 1 HOLD."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
