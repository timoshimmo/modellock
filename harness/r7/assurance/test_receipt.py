from pathlib import Path
import tempfile
import time
from unittest import TestCase
from receipt import Attempt


class Receipt(TestCase):
    def test_stalled(self):
        with tempfile.TemporaryDirectory() as d:
            attempt = Attempt(Path(d), {})
            try:
                attempt.line()
                # The worker waits for a nonce while we exercise supervisor timeout.
                attempt.deadline = time.monotonic() + 0.02
                with self.assertRaises(TimeoutError):
                    attempt.line()
            finally:
                attempt.close()
            self.assertEqual(attempt.consume(None), "BLOCKED")
