"""Reproduce a worker fault in memory. Never publish or edit a stored artefact."""

from io import BytesIO
import json
from PIL import Image
from prototype import jobs
from prototype.render.verify import check
from .lineage import APP, ARCHIVE, digest


def inspect(prefix):
    report = json.loads((ARCHIVE / (prefix + "report.json")).read_bytes())
    capture = json.loads((ARCHIVE / (prefix + "capture.json")).read_bytes())
    scene = json.loads((APP / "importer/expected.json").read_bytes())
    (accent,) = [obj for obj in scene["objects"] if obj["id"] == "Accent"]
    accent["color"] = report["lineage"]["operation"]["color"]
    job = report["job"]
    token = digest([job["id"], job["attempt"]])

    def evaluate(png):
        outcome = check(jobs.encode(scene), capture, png, job["profile"], token)
        jobs.validate_checks(png, outcome)
        return outcome

    original = (ARCHIVE / (prefix + "still.png")).read_bytes()
    evaluate(original)
    with Image.open(BytesIO(original)) as im:
        assert im.mode == "RGB" and all(lo < hi for lo, hi in im.getextrema())
        blank = BytesIO()
        Image.new("RGB", im.size).save(blank, "PNG")
    empty = blank.getvalue()
    try:
        evaluate(empty)
    except ValueError:
        pass
    else:
        raise AssertionError("a mismatched PNG digest was accepted")
    # A renderer can fail before it measures its own output.
    capture["png"] = jobs.sha(empty)
    outcome = evaluate(empty)
    axes = ["geometry", "camera", "appearance"]
    assert all(outcome[key] is True for key in axes)
    print(
        job["profile"],
        "original varies, wrong digest rejected, blank with worker digest accepted by input checks. Appearance QA gap reproduced.",
    )
    for key in axes:
        try:
            jobs.validate_checks(empty, dict(outcome, **{key: False}))
        except jobs.Denied as exc:
            assert str(exc) == "VERIFICATION_BLOCKED"
        else:
            raise AssertionError("failed dimension allowed")
    print(
        job["profile"],
        "all three isolated failures withheld with the same VERIFICATION_BLOCKED code",
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    for name in ("", "detail-"):
        inspect(name)
