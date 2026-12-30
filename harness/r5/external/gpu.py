"""Offline E08 screening schedule and single-host invoice reconciliation. No provider API."""

from itertools import product
from fractions import Fraction
from math import ceil
import csv
import sys


def schedule():
    for site, engine, profile in product(
        ("A", "B"), ("Cycles", "Mitsuba"), ("preview", "final")
    ):
        for scene in ("FX01", "FX02", "FX03", "FX04"):
            for n in range(4):
                yield (
                    site,
                    engine,
                    profile,
                    scene,
                    "primary",
                    "cold" if n == 0 else "warm",
                    n,
                    1,
                )
        for n in range(1, 4):
            for view in ("primary", "alternate"):
                yield (site, engine, profile, "FX04", view, "warm", n, 2)


def check(condition):
    if not condition:
        raise ValueError("incomplete, inconsistent or outside budget")


def positive(x):
    return type(x) is int and x > 0


def headroom(*, incurred, committed, worst, reserve, cap):
    """Budget arithmetic only. A result never grants dispatch permission."""
    check(all(positive(n) for n in (worst, reserve, cap)))
    check(all(type(n) is int and n >= 0 for n in (incurred, committed)))
    remaining = cap - incurred - committed - worst - reserve
    check(remaining > 0)
    return remaining


def reconcile(
    *,
    window,
    attempts,
    invoice,
    cap,
    gpu_seconds,
    minimum,
    increment,
    rate,
    extras,
    reserve,
):
    """One host, one GPU, one cohort. Integer seconds and currency micro-units."""
    check(
        all(
            map(
                positive,
                (window, invoice, cap, gpu_seconds, minimum, increment, rate, reserve),
            )
        )
    )
    check(
        type(extras) is dict
        and set(extras) == {"storage", "transfer", "other"}
        and all(type(n) is int and n >= 0 for n in extras.values())
    )
    billed = ((max(window, minimum) + increment - 1) // increment) * increment
    total = ceil(Fraction(rate * billed, 3600)) + sum(extras.values())
    check(total == invoice and total + reserve <= cap and billed <= gpu_seconds)
    check(type(attempts) is list and attempts)
    seen = set()
    accepted = set()
    for event in attempts:
        check(
            type(event) is dict
            and set(event)
            == {"job", "attempt", "start", "finish", "status", "verified", "reviewed"}
        )
        j = event["job"]
        n = event["attempt"]
        check(type(j) is str and j.strip() and positive(n) and (j, n) not in seen)
        seen.add((j, n))
        check(
            type(event["start"]) is int
            and positive(event["finish"])
            and 0 <= event["start"] < event["finish"] <= window
        )
        check(
            event["status"]
            in ("accepted", "rejected", "failed", "timeout", "cancelled")
        )
        check(type(event["verified"]) is bool and type(event["reviewed"]) is bool)
        if event["status"] == "accepted":
            check(event["verified"] and event["reviewed"] and j not in accepted)
            accepted.add(j)
    for job in {j for j, _ in seen}:
        events = sorted(
            (e for e in attempts if e["job"] == job), key=lambda e: e["attempt"]
        )
        for i, event in enumerate(events):
            check(event["attempt"] == i + 1)
            if i:
                check(
                    events[i - 1]["finish"] <= event["start"]
                    and events[i - 1]["status"] not in {"accepted", "cancelled"}
                )
    return dict(
        billed_seconds=billed,
        attempts=len(seen),
        unique_accepted=len(accepted),
        total=total,
        per_accepted=str(Fraction(total, len(accepted))) if accepted else None,
        decision="REVIEW_ONLY",
    )


def tail(completed):
    """Caller must independently establish one homogeneous cohort."""
    completed = list(completed)
    check(all(map(positive, completed)))
    s = sorted(completed)
    n = len(s)
    return dict(
        n=n,
        p50=s[(n - 1) // 2] if n >= 30 else None,
        exploratory_p95=s[(95 * n - 1) // 100] if n >= 100 else None,
    )


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "site_slot",
            "engine",
            "profile",
            "scene",
            "view",
            "cache",
            "repeat",
            "concurrency",
            "state",
        ]
    )
    w.writerows([*r, "NOT_RUN"] for r in schedule())
