"""Observe the pinned coordinator under clock regression and lost capacity."""

from unittest.mock import patch
from prototype import jobs, pipeline
from prototype.tests.test_pipeline import Pipeline


def exercise():
    fixture = Pipeline()
    try:
        fixture.setUp()
        token = fixture.queue()
        owner = fixture.owner
        queued = owner.state()["job"]
        earlier = queued["events"][0]["at"] - 30
        with (
            patch("prototype.project.time.time", return_value=earlier),
            patch.object(jobs, "still") as worker,
        ):
            for name, action in (
                ("claim", lambda: owner.run(token["id"], 1)),
                ("cancel", lambda: owner.change("cancel", token)),
                ("recover", fixture.connect().recover),
            ):
                with fixture.assertRaisesRegex(jobs.Denied, "CLOCK_DRIFT"):
                    action()
                fixture.assertEqual(fixture.assert_withheld("QUEUED"), queued)
                print(name, "rejected CLOCK_DRIFT, still queued with no output")
            worker.assert_not_called()
        with (
            patch.object(pipeline, "CAPACITY", 0),
            patch.object(jobs, "still") as worker,
        ):
            owner.run(token["id"], 1)
            failed = fixture.assert_withheld("FAILED")
            fixture.assertEqual(failed["error"], "CAPACITY_UNAVAILABLE")
            fixture.assertFalse(failed["retryable"])
            worker.assert_not_called()
            print(
                "After clock recovery and capacity loss",
                failed["error"],
                "no retry on same job",
            )
    finally:
        fixture.doCleanups()


if __name__ == "__main__":
    exercise()
