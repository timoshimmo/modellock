import json
from pathlib import Path
import unittest

if __package__:
    from .probe import campaign
else:
    from probe import campaign


class IsolationDiagnostics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.actual = campaign()

    def test_marker_and_freshness(self):
        scan = self.actual["scanner"]
        self.assertEqual(scan["staged"], ["fresh.admitted"])
        self.assertEqual(scan["decisions"]["marker"], "HOLD_MARKER")
        for key in ("expired", "future", "unknown", "boundary"):
            self.assertEqual(scan["decisions"][key], "HOLD_FRESHNESS")

    def test_process_limits_and_cleanup(self):
        self.assertEqual(self.actual["file_cap"]["retained_bytes"], 1024)
        self.assertEqual(self.actual["group"]["exit_codes"], [-9, -9])
        self.assertTrue(self.actual["scratch_removed"])

    def test_no_promotion(self):
        self.assertEqual(self.actual["disposition"], "BLOCKED")
        observed = self.actual["filesystem"]
        if observed["read"] or observed["write"] or observed["sentinel_changed"]:
            self.assertEqual(observed["status"], "FAIL")

    def test_replay(self):
        self.assertEqual(
            self.actual,
            json.loads(Path(__file__).with_name("evidence.json").read_bytes()),
        )
