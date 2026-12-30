import unittest
from gpu import headroom, reconcile, tail, schedule


def event(n, status):
    return dict(
        job="sample",
        attempt=n,
        start=n,
        finish=n + 1,
        status=status,
        reviewed=status == "accepted",
        verified=status == "accepted",
    )


def trial(**kwargs):
    params = dict(
        window=61,
        attempts=[event(1, "failed"), event(2, "accepted")],
        invoice=132,
        cap=142,
        gpu_seconds=120,
        minimum=60,
        increment=60,
        rate=3600,
        extras=dict(storage=6, transfer=5, other=1),
        reserve=10,
    )
    return reconcile(**(params | kwargs))


class Economics(unittest.TestCase):
    def test_cap(self):
        args = dict(incurred=10, committed=10, worst=50, reserve=10)
        self.assertEqual(headroom(**args, cap=81), 1)
        for cap in (79, 80):
            with self.assertRaises(ValueError):
                headroom(**args, cap=cap)

    def test_schedule(self):
        rows = list(schedule())
        self.assertEqual(len(set(rows)), 176)
        self.assertEqual(sum(r[-1] == 1 for r in rows), 128)
        self.assertEqual(sum(r[5] == "cold" for r in rows), 32)

    def test_retry_and_idle(self):
        self.assertEqual(trial()["per_accepted"], "132")
        self.assertIsNone(trial(attempts=[event(1, "cancelled")])["per_accepted"])

    def test_denials(self):
        for kwargs in [
            dict(invoice=131),
            dict(cap=141),
            dict(gpu_seconds=119),
            dict(rate=True),
            dict(extras={}),
            dict(attempts=[event(1, "accepted") | {"verified": False}]),
            dict(attempts=[event(1, "accepted"), event(2, "accepted")]),
            dict(attempts=[event(1, "failed")] * 2),
        ]:
            with self.assertRaises(ValueError):
                trial(**kwargs)

    def test_retry_order(self):
        for attempts in (
            [event(1, "accepted"), event(2, "failed")],
            [event(2, "failed")],
            [event(1, "failed") | {"finish": 3}, event(2, "accepted")],
        ):
            with self.assertRaises(ValueError):
                trial(attempts=attempts)
        self.assertEqual(
            trial(attempts=[event(2, "accepted"), event(1, "failed")]), trial()
        )

    def test_tail(self):
        self.assertEqual(tail(iter(range(1, 102))), tail(range(1, 102)))
        self.assertIsNone(tail([12] * 29)["p50"])
        self.assertIsNone(tail([12] * 99)["exploratory_p95"])
        self.assertEqual(tail(range(1, 102)), dict(n=101, p50=51, exploratory_p95=96))
