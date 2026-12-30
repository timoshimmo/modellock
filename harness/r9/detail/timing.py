"""Single local wall-clock observations, including OIDN setup per invocation."""

import json
import time
import numpy as np
from harness.r9.detail import report as r


def measure():
    start = time.monotonic()
    a, n, _ = r.guides()
    result = dict(guide_seconds=time.monotonic() - start)
    for engine in r.base.ENGINES:
        tag = engine + "-192"
        mean = np.mean([r.load(r.base.HERE, tag, s)[0] for s in (101, 202)], axis=0)
        result[engine] = {}
        for name, fn in [
            ("colour", r.base.denoise),
            ("guided", lambda x: r.guided(x, a, n)),
            ("ensemble", r.ensemble),
        ]:
            start = time.monotonic()
            output = fn(mean)
            result[engine][name] = time.monotonic() - start
            path = (
                r.base.HERE / (tag + ".png")
                if name == "colour"
                else r.HERE
                / (engine + ("-ensemble" if name == "ensemble" else "") + ".png")
            )
            r.require(
                np.array_equal(r.base.display(output), np.array(r.Image.open(path)))
            )
    return result


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2, allow_nan=False))
