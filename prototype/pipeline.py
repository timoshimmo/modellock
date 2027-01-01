"""Pure render job transitions. No scene writes, clocks or worker dispatch."""

from __future__ import annotations
import math
import re
from typing import TypedDict
from .jobs import digest, need, encode
from .render.verify import PROFILES

ACTIVE = ("QUEUED", "PREPARING", "RENDERING", "VERIFYING")
NEXT = dict(zip(ACTIVE, (*ACTIVE[1:], "COMPLETE"), strict=True))
TRANSIENT = (
    "CAPACITY_UNAVAILABLE",
    "WORKER_CRASH",
    "WORKER_TIMEOUT",
    "INTERRUPTED",
    "VERIFIER_UNAVAILABLE",
)
ATTEMPTS = 2
CLAIM_SECONDS = 360 + 45 + 30  # render, verification, local scheduling allowance
CAPACITY = 1280 * 720 * 32


class Request(TypedDict):
    project: str
    version: int
    key: str
    profile: str
    view: str


def active(job: dict | None) -> bool:
    return bool(job and job["status"] in ACTIVE)


def admit(request: Request):
    name = request["profile"]
    need(type(name) is str and name in PROFILES, "UNSUPPORTED_PROFILE")
    spec = PROFILES[name]
    w, h, _ = spec["resolution"]
    need(
        spec["device"] == "CPU" and w * h * spec["samples"] <= CAPACITY,
        "CAPACITY_UNAVAILABLE",
    )
    for value, pattern in (
        (request["key"], r"[a-zA-Z0-9_-]{8,80}"),
        (request["view"], r"[a-zA-Z0-9][a-zA-Z0-9 _-]{0,39}"),
    ):
        need(
            type(value) is str
            and value.strip() == value
            and re.fullmatch(pattern, value),
            "INVALID_REQUEST",
        )


def create(request: Request, lineage: dict, at: float) -> dict:
    need(type(at) in (int, float) and math.isfinite(at) and at >= 0, "INVALID_TIME")
    profile = request["profile"]
    need(type(profile) is str and profile in PROFILES, "UNSUPPORTED_PROFILE")
    spec = lineage["settings"] if lineage else PROFILES[profile]
    w, h, _ = spec["resolution"]
    binding = digest(lineage)
    return dict(
        schema="render-job/2",
        id=digest([request, binding]),
        binding=binding,
        **request,
        status="QUEUED",
        attempt=1,
        error=None,
        retryable=False,
        events=[dict(seq=1, status="QUEUED", attempt=1, at=at, reason="ACCEPTED")],
        diagnostics=None,
        usage=dict(
            pixelSamples=w * h * spec["samples"], gpuSeconds=0, charges=0, completed=0
        ),
    )


def advance(
    job: dict, status: str, at: float, reason: str = "", diagnostics=None
) -> dict:
    prev = job["status"]
    attempt = job["attempt"]
    # Order comes from the committed sequence. Wall time can step backwards.
    need(type(at) in (int, float) and math.isfinite(at) and at >= 0, "INVALID_TIME")
    if status == "QUEUED":
        need(
            prev == "FAILED" and job["retryable"] and attempt < ATTEMPTS, "RETRY_DENIED"
        )
        reason = "RETRY"
        attempt += 1
    else:
        need(
            active(job) and status in (NEXT[prev], "FAILED", "CANCELLED"),
            "INVALID_TRANSITION",
        )
        if status == "CANCELLED":
            reason = "REMOVED_FROM_QUEUE" if prev == "QUEUED" else "STOP_DURING_" + prev
        elif status == "FAILED":
            need(bool(reason), "MISSING_FAILURE")
        else:
            reason = ""
    event = dict(
        seq=len(job["events"]) + 1, status=status, attempt=attempt, at=at, reason=reason
    )
    if diagnostics is not None:
        need(status in ("FAILED", "COMPLETE", "CANCELLED"), "INVALID_DIAGNOSTICS")
        event["diagnostics"] = diagnostics
    return dict(
        job,
        status=status,
        attempt=attempt,
        error=reason if status == "FAILED" else None,
        events=[*job["events"], event],
        diagnostics=diagnostics,
        retryable=status == "FAILED" and reason in TRANSIENT and attempt < ATTEMPTS,
        usage=dict(job["usage"], completed=int(status == "COMPLETE")),
    )


def token(job: dict) -> str:
    return digest([job["id"], job["attempt"]])


def same_attempt(job: dict | None, identity: str, attempt: int):
    need(
        job
        and job["id"] == identity
        and type(attempt) is int
        and job["attempt"] == attempt,
        "STALE_ATTEMPT",
    )


def match(a: dict, b: dict):
    need(encode(a) == encode(b), "JOB_MISMATCH")
