"""E08 deterministic control replay and hypothetical USD worksheet. No network or GPU."""
from dataclasses import dataclass, field, asdict
from decimal import Decimal as D
import json


@dataclass
class Attempt:
    fence: int
    previous: int | None
    states: list = field(default_factory=lambda: ["QUEUED"])
    gpu_seconds: int = 0
    reason: str = ""

    @property
    def state(self):
        return self.states[-1]


class Pool:
    """One simulated pool, logical clock and in-memory records. No concurrent I/O."""

    def __init__(self, capacity=8):
        self.capacity = capacity
        self.jobs = {}
        self.published = {}
        self.ledger = []
        self.alert = None
        self.events = []

    def submit(self, key, profile="preview-v1", memory=5):
        if key in self.jobs:
            info = self.jobs[key]
            if (info["profile"], info["memory"]) != (profile, memory):
                raise ValueError("idempotency conflict")
            return
        if self.alert:
            raise ValueError("admission stopped")
        if not 0 < memory <= self.capacity:
            raise ValueError("outside envelope")
        self.jobs[key] = dict(profile=profile, memory=memory, attempts=[Attempt(1, None)])
        self.ledger.append([key, "reserve"])

    def guard(self, incurred, committed, batch, cleanup, cap, telemetry=True):
        if not telemetry or incurred + committed + batch + cleanup >= cap:
            self.alert = "budget" if telemetry else "telemetry"
            self.events.append(["alert", self.alert, "simulated operator"])

    def step(self, key, fence, event, *, seconds=0, proof=False, profile=None):
        job = self.jobs[key]
        a = job["attempts"][-1]
        state = a.state
        if a.fence != fence or state in ("COMPLETE", "FAILED", "CANCELLED"):
            self.events.append([key, fence, event, "ignored"])
            return False
        if seconds < 0 or (seconds and state != "RENDERING"):
            raise ValueError("invalid consumption")
        if self.alert:
            event = self.alert
        if event == "start" and state == "QUEUED":
            busy = sum(j["memory"] for j in self.jobs.values()
                       if j["attempts"][-1].state in ("PREPARING", "RENDERING", "VERIFYING"))
            if busy + job["memory"] > self.capacity:
                self.events.append([key, fence, "capacity wait"])
                return False
            target = "PREPARING"
        elif event == "ready" and state == "PREPARING":
            target = "RENDERING"
        elif event == "finish" and state == "RENDERING":
            target = "VERIFYING"
        elif event == "commit" and state == "VERIFYING":
            if profile != job["profile"] or proof is not True:
                a.reason = "profile mismatch" if profile != job["profile"] else "missing proof"
                target = "FAILED"
            else:
                target = "COMPLETE"
                self.published[key] = fence
        elif event == "cancel":
            target = "CANCELLED"
        elif event in ("lost", "scene failure", "budget", "telemetry"):
            target = "FAILED"
            a.reason = event
        else:
            raise ValueError("invalid transition")
        a.gpu_seconds += seconds
        a.states.append(target)
        if event == "lost" and fence == 1:
            job["attempts"].append(Attempt(2, fence))
        elif target in ("COMPLETE", "CANCELLED", "FAILED"):
            self.ledger.append([key, "settle" if target == "COMPLETE" else "release"])
        return True

    def record(self):
        return dict(jobs={k: dict(v, attempts=[asdict(a) for a in v["attempts"]])
                          for k, v in self.jobs.items()},
                    synthetic_outputs=self.published, mock_ledger=self.ledger, events=self.events)


def simulate():
    records = {}
    for state in ("QUEUED", "PREPARING", "RENDERING", "VERIFYING"):
        p = Pool()
        p.submit("a")
        for event in ("start", "ready", "finish"):
            if p.jobs["a"]["attempts"][0].state == state:
                break
            p.step("a", 1, event, seconds=8 if event == "finish" else 0)
        p.step("a", 1, "cancel", seconds=3 if state == "RENDERING" else 0)
        p.step("a", 1, "commit", proof=True, profile="preview-v1")
        records["cancel_" + state] = p.record()

    p = Pool()
    for key in ("a", "b"):
        p.submit(key)
        p.step(key, 1, "start")
    p.step("a", 1, "cancel")
    p.step("b", 1, "start")
    p.step("b", 1, "cancel")
    records["back_pressure"] = p.record()

    for case in ("retry", "retry_exhausted", "scene failure", "missing proof",
                 "profile mismatch", "budget", "telemetry"):
        p = Pool()
        p.submit("a")
        p.submit("a")
        p.step("a", 1, "start")
        p.step("a", 1, "ready")
        fence = 1
        if case.startswith("retry"):
            p.step("a", 1, "lost", seconds=3)
            fence = 2
            p.step("a", fence, "start")
            p.step("a", fence, "ready")
        if case in ("budget", "telemetry"):
            p.guard(4, 3, 2, 1, 10, telemetry=case == "budget")
        event = {"retry_exhausted": "lost", "scene failure": case}.get(case, "finish")
        p.step("a", fence, event, seconds=8)
        if case.startswith("retry"):
            p.step("a", 1, "commit", proof=True, profile="preview-v1")
        for _ in range(2):
            p.step("a", fence, "commit", proof=case != "missing proof",
                   profile="final-v1" if case == "profile mismatch" else "preview-v1")
        records[case] = p.record()
    return records


# All numbers are illustrative, including speeds and licence allowances.
RATES = dict(host_hour="2.00", cpu_hour="0.12", gb_month="0.025", transfer_gb="0.09",
             request="0.000005", orchestration_attempt="0.0002", logs_gb="0.50",
             licence_hour="0.10")
PROFILES = {
    "preview": dict(host_seconds=12, prep_seconds=2, verify_seconds=1,
                    storage_gb="0.01", transfer_gb="0.005"),
    "final": dict(host_seconds=180, prep_seconds=5, verify_seconds=4,
                  storage_gb="0.10", transfer_gb="0.05"),
}


def estimate(profile, utilization_pct, retries, jobs=100, rejected=0):
    if not (0 < utilization_pct <= 100 and 0 <= retries <= jobs and 0 <= rejected <= jobs):
        raise ValueError("invalid scenario")
    r = {k: D(v) for k, v in RATES.items()}
    p = PROFILES[profile]
    accepted = jobs - rejected
    attempts = jobs + retries
    active = D(p["host_seconds"]) * attempts
    host = max(D(60), (active * 100 / utilization_pct).to_integral_value(rounding="ROUND_CEILING"))
    idle = host - active
    costs = {
        "host_first": (active - retries*p["host_seconds"]) * r["host_hour"] / 3600,
        "host_retries": D(retries*p["host_seconds"]) * r["host_hour"] / 3600,
        "host_idle": idle * r["host_hour"] / 3600,
        "preparation": D(attempts*p["prep_seconds"]) * r["cpu_hour"] / 3600,
        "verification": D(attempts*p["verify_seconds"]) * r["cpu_hour"] / 3600,
        "storage": D(p["storage_gb"]) * accepted * r["gb_month"],
        "transfer": D(p["transfer_gb"]) * accepted * r["transfer_gb"],
        "requests": attempts * 12 * r["request"],
        "orchestration": attempts * r["orchestration_attempt"],
        "logs": attempts * D("0.0001") * r["logs_gb"],
        "licensing": host * r["licence_hour"] / 3600,
    }
    total = sum(costs.values())
    return dict(profile=profile, utilization_pct=utilization_pct, attempts=attempts,
                retries=retries, jobs=jobs, accepted=accepted, billed_seconds=host,
                idle_fraction=idle/host, components_usd=costs, total_usd=total,
                unallocated_usd=0, unit_usd=total/accepted if accepted else None,
                accepted_per_billed_hour=accepted*3600/host)


def report():
    return dict(scope="Local state simulation and hypothetical USD only",
                gpu_measurement="NOT_RUN", metered_cost=None, invoice=None,
                traces=simulate(), illustrative_rates=RATES, illustrative_profiles=PROFILES,
                scenarios=[estimate(p, u, r) for p in PROFILES for u in (40, 80, 100)
                           for r in (0, 10, 30)] +
                          [estimate(p, 80, 10, rejected=n) for p in PROFILES for n in (10, 100)])


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2, default=str))
