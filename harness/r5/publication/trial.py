"""Local trusted bootstrap, then adversarial message scheduling."""

from contextlib import ExitStack
from copy import deepcopy
import json
from pathlib import Path
import select
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
FIXTURE = HERE.parents[1] / "r4/FX01"
SOURCE = (FIXTURE / "source.json").read_text()
REPORT = (FIXTURE / "native.json").read_text()


class Actor:
    def __init__(self, role, directory):
        self.proc = subprocess.Popen(
            [sys.executable, "-IB", str(HERE / "service.py"), role],
            cwd=directory,
            text=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            env={"LANG": "C.UTF-8"},
        )
        try:
            self.pin = self.receive()
        except BaseException:
            self.close()
            raise

    def send(self, message):
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()

    def receive(self):
        if not select.select([self.proc.stdout], [], [], 15)[0]:
            raise TimeoutError("service did not respond")
        return json.loads(self.proc.stdout.readline())

    def __call__(self, action, **data):
        self.send(dict(action=action, **data))
        return self.receive()

    def close(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc.stdout.close()


def campaign():
    cases = {}

    def observe(name, actual, expected="BLOCKED"):
        if actual != expected:
            raise ValueError(name)
        cases[name] = actual

    with ExitStack() as cleanup:

        def start(role, directory):
            worker = Actor(role, directory)
            cleanup.callback(worker.close)
            return worker

        dirs = {
            r: cleanup.enter_context(TemporaryDirectory())
            for r in ("issuer", "verifier", "store")
        }
        workers = {r: start(r, d) for r, d in dirs.items()}
        pins = {r: w.pin for r, w in workers.items()}
        if (
            len(set(pins.values())) != 3
            or len({w.proc.pid for w in workers.values()}) != 3
        ):
            raise RuntimeError("distinct actors required")
        for w in workers.values():
            w.send(pins)
        issuer, verifier, store = workers.values()
        proof = verifier("verify", source=SOURCE, report=REPORT)
        observe("missing-report", verifier("verify", source=SOURCE))
        observe("wrong-source", verifier("verify", source=SOURCE + " "))
        observe(
            "inconclusive",
            verifier("verify", source=SOURCE, report=REPORT.replace("true", "null")),
        )

        def ticket(method="put", evidence=proof):
            return issuer(
                "approve", proof=evidence, challenge=store("challenge", method=method)
            )

        def finish(permission, report=REPORT, evidence=proof):
            return store(
                "complete", permission=permission, proof=evidence, report=report
            )

        observe("unsigned", ticket(evidence={}))
        forged = deepcopy(proof)
        forged["body"]["scope"]["project"] = "different"
        observe("substituted-project", ticket(evidence=forged))
        substitute = ticket()
        observe("role-substitution", finish(substitute, evidence=substitute))
        observe("verifier-missing", finish(ticket(), evidence=None))
        observe("artifact-drift", finish(ticket(), report=REPORT + " "))
        delayed = ticket()
        observe("issuer-partition", finish(None))
        observe("late-after-timeout", finish(delayed))
        observe("empty-store", store("count"), 0)
        permission = ticket()
        observe("private-control", finish(permission), "STORED_PRIVATE")
        observe("replay", finish(permission))
        observe("duplicate", finish(ticket()))
        observe("inspect", finish(ticket("inspect")), "INSPECTED_PRIVATE")
        store_challenge = store("challenge", method="inspect")
        held = issuer("approve", proof=proof, challenge=store_challenge)
        fence = issuer("revoke")
        observe(
            "issuer-denies", issuer("approve", proof=proof, challenge=store_challenge)
        )
        ack = store("fence", message=fence)
        observe("fence-ack", issuer("confirm", ack=ack), "FENCED")
        observe("delayed-after-revoke", finish(held))
        observe("inspect-denied", store("challenge", method="inspect"))
        observe("history", store("count"), 1)
        store.proc.kill()
        store.proc.wait()
        store = start("store", dirs["store"])
        store.send(dict(pins, store=store.pin))
        observe("restart-history", store("count"), 1)
        store("challenge", method="inspect")
        observe("restart-replay", finish(held))
        observe("stale-fence", store("fence", message=fence))
        # Rotate every identity. The new store boot must not read the prior epoch.
        store.proc.kill()
        store.proc.wait()
        issuer, verifier, store = [start(r, d) for r, d in dirs.items()]
        for w in (issuer, verifier, store):
            w.send(dict(issuer=issuer.pin, verifier=verifier.pin, store=store.pin))
        observe("prior-proof", ticket())
        fresh = verifier("verify", source=SOURCE, report=REPORT)
        observe("prior-epoch-read", finish(ticket("inspect", fresh), evidence=fresh))
        pending = ticket(evidence=fresh)
        observe(
            "issuer-fence-confirmed",
            issuer("confirm", ack=store("fence", message=issuer("revoke"))),
            "FENCED",
        )
        observe("late-write-after-fence", finish(pending, evidence=fresh))
        observe("no-new-object", store("count"), 1)
    return dict(
        scope="R07-IFC/FX01/B", identities=3, external_delivery="BLOCKED", cases=cases
    )


if __name__ == "__main__":
    print(json.dumps(campaign(), sort_keys=True, indent=2))
