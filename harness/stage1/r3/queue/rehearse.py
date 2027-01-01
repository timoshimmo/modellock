"""Crash two real worker processes in a disposable SQLite queue."""

from contextlib import ExitStack
import json
import multiprocessing
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from prototype import pipeline
from prototype.jobs import Denied, need
from .lease import Queue, marker


def worker(path, name, pipe):
    queue = Queue(path)
    pipe.send("READY")
    pipe.recv()
    try:
        lease = queue.claim(name)
    except Denied as exc:
        need(str(exc) == "UNAVAILABLE")
        pipe.send("BUSY")
        pipe.recv()
        lease = queue.claim(name)
    queue.signal(lease, "RENDERING")
    queue.signal(lease, "VERIFYING")
    pipe.send(lease)
    pipe.recv()
    need(queue.signal(lease, "COMPLETE", marker(queue.inspect()[0])) == "COMMITTED")
    os._exit(42)  # After durable commit, before returning an acknowledgement.


def receive(pipe):
    need(pipe.poll(8), "WORKER_TIMEOUT")
    return pipe.recv()


def stop(process):
    if process.is_alive():
        process.kill()
    process.join(5)
    need(not process.is_alive(), "WORKER_STUCK")
    process.close()


def denied(code, action, *args, **kwargs):
    try:
        action(*args, **kwargs)
    except Denied as exc:
        need(str(exc) == code, "WRONG_DENIAL")
        return 1
    raise AssertionError("expected " + code)


def rehearse():
    with TemporaryDirectory() as tmp, ExitStack() as cleanup:
        path = Path(tmp) / "leases.db"
        queue = Queue(path)
        request = {k: queue.original[k] for k in pipeline.Request.__annotations__}
        identity = queue.submit(request)
        capacity = denied("CAPACITY_UNAVAILABLE", queue.claim, "a", capacity=False)
        need(queue.inspect() == (queue.original, []))
        ctx = multiprocessing.get_context("spawn")
        peers = []
        for name in ("a", "b"):
            pipe, child = ctx.Pipe()
            cleanup.callback(pipe.close)
            process = ctx.Process(target=worker, args=(path, name, child))
            process.start()
            child.close()
            cleanup.callback(stop, process)
            peers.append((process, pipe))
        for _, pipe in peers:
            need(receive(pipe) == "READY")
        for _, pipe in peers:
            pipe.send("race")
        claims = [receive(pipe) for _, pipe in peers]
        need(claims.count("BUSY") == 1)
        loser = claims.index("BUSY")
        old = claims[1 - loser]
        first, _ = peers[1 - loser]
        late = marker(queue.inspect()[0])
        first.kill()
        first.join(5)
        need(first.exitcode == -9)
        denied("NOT_EXPIRED", queue.expire)
        queue.elapse(pipeline.CLAIM_SECONDS)
        queue.expire()
        need(queue.inspect()[1] == [])
        queue.control(identity, 1, "QUEUED")
        second, pipe = peers[loser]
        pipe.send("takeover")
        new = receive(pipe)
        before = queue.inspect()
        need(before[0]["attempt"] == 2 and before[0]["status"] == "VERIFYING")
        stale = sum(
            denied("STALE_ATTEMPT", queue.signal, old, status, payload)
            for status, payload in (
                ("COMPLETE", late),
                ("FAILED", "WORKER_CRASH"),
                ("HEARTBEAT", ""),
            )
        )
        need(queue.inspect() == before)
        message = marker(before[0])
        pipe.send("commit")
        second.join(8)
        need(second.exitcode == 42)
        restarted = Queue(path)
        need(restarted.submit(request) == identity)
        replay = restarted.signal(new, "COMPLETE", message)
        job, ledger = restarted.inspect()
        need(replay == "DUPLICATE" and job["status"] == "COMPLETE" and len(ledger) == 1)
        need(
            ledger[0][:3] == (identity, 2, message)
            and json.loads(ledger[0][3]) == job["usage"]
        )
        return dict(
            schema="queue-rehearsal/1",
            job=identity,
            binding=job["binding"],
            workers=len(peers),
            initialClaims=len(claims) - claims.count("BUSY"),
            queuedCapacityDenials=capacity,
            killExit=first.exitcode,
            staleDenials=stale,
            lostAckExit=second.exitcode,
            replay=replay,
            ledgerRows=len(ledger),
            usage=job["usage"],
            events=[(e["attempt"], e["status"], e["reason"]) for e in job["events"]],
        )


if __name__ == "__main__":
    print(json.dumps(rehearse(), indent=2, sort_keys=True))
