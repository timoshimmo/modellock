"""Fixed, disjoint reference seeds for the R8 paired room."""

import json
from pathlib import Path
import resource
import sys
import time
from harness.r8.quality.run import with_timeout, bind, inputs, trial


def reference(repeat=False):
    job = bind(*inputs())
    job.update(samples=64, seeds=[303, 404])
    if repeat:
        job.update(samples=32, seeds=[505, 606])
    return job


def run(folder, engine, repeat=False):
    if engine not in ("cycles", "mitsuba"):
        raise ValueError("engine")
    job = reference(repeat)
    start = time.monotonic()
    with_timeout(engine, job, folder)
    usage = dict(
        seconds=time.monotonic() - start,
        peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        job=trial.digest(job),
        engine=engine,
        spp=job["samples"],
    )
    (folder / "usage.json").write_text(json.dumps(usage))


if __name__ == "__main__":
    run(
        Path(sys.argv[1]).resolve() / sys.argv[2],
        sys.argv[2],
        sys.argv[3:] == ["repeat"],
    )
