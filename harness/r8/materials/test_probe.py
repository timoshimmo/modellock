import json
import unittest
from harness.r8.materials import probe as p


class Materials(unittest.TestCase):
    def test_runtime(self):
        record = json.loads((p.HERE / "evidence.json").read_bytes())
        self.assertEqual(record["delivery"], "BLOCKED")
        self.assertEqual(record["job"], p.trial.digest(p.bind(*p.inputs())))
        self.assertEqual(set(record["engines"]), set(p.PINS))
        for engine, row in record["engines"].items():
            self.assertEqual(p.verify(engine, row["runtime"]), row["state"])

    def test_drift(self):
        for engine in p.PINS:
            for path, value in [
                (("lights", 0, "position", 0), 0),
                (("materials", "chart", "slot"), "oak"),
                (("materials", "chart", "Base Color", "space"), "raw"),
                (("materials", "chart", "Base Color", "decoded8"), ""),
                (("materials", "chart", "Base Color", "buffer"), ""),
                (("materials", "chart", "Base Color", "sampling"), []),
                (("materials",), {}),
            ]:
                data = p.expected(engine)
                target = data
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    p.verify(engine, data)
