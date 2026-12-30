"""Local pipes only. Each run has one policy and one immutable R4 report."""

from contextlib import ExitStack
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from harness.r5.publication.trial import Actor, SOURCE, REPORT  # noqa: E402
from harness.r6.fence.gate import bootstrap  # noqa: E402


class Worker(Actor):
    def __init__(self, role, directory):
        self.proc = subprocess.Popen(
            [sys.executable, "-IB", str(HERE / "gate.py"), role],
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


def campaign():
    cases = {}

    def observe(label, value, expected="BLOCKED"):
        if value != expected:
            raise ValueError(label)
        cases[label] = value

    for method in ("record", "inspect"):
        with ExitStack() as clean:
            folders = {
                r: Path(clean.enter_context(TemporaryDirectory()))
                for r in ("issuer", "store", "verifier")
            }
            bootstrap(folders["issuer"] / "policy.db")

            def start():
                actors = {}
                for role, d in folders.items():
                    actors[role] = Worker(role, d)
                    clean.callback(actors[role].close)
                for actor in actors.values():
                    actor.send({r: w.pin for r, w in actors.items()})
                return tuple(actors.values())

            issuer, store, verifier = start()
            proof = verifier("verify", source=SOURCE, report=REPORT)

            def prepare(op):
                req = issuer("open", method=op, proof=proof)
                if not isinstance(req, dict):
                    raise RuntimeError("no challenge")
                return req

            def attest(req):
                receipt = store("attest", request=req, report=REPORT)
                if not isinstance(receipt, dict):
                    raise RuntimeError("no receipt")
                return receipt

            def finish(receipt):
                return issuer("finish", receipt=receipt, proof=proof)

            if method == "inspect":
                observe("incomplete", issuer("open", method="record", proof=None))
                observe(
                    "altered",
                    store("attest", request=prepare("record"), report=REPORT + " "),
                )
                receipt = attest(prepare("record"))
                observe("lost-proof", issuer("finish", receipt=receipt, proof=None))
                observe("retry-stale", finish(receipt))
                receipt = attest(prepare("record"))
                observe("record", finish(receipt), "INDEXED_PRIVATE")
                observe("duplicate", finish(receipt))
                observe(
                    "inspect", finish(attest(prepare("inspect"))), "INSPECTED_PRIVATE"
                )
                observe("direct-read", store("inspect"))
            # An unreachable issuer has no fallback. The caller abandons the request.
            held = attest(prepare(method))
            observe(method + "-timeout", finish(None))
            observe(method + "-late", finish(held))
            request = prepare(method)
            before = attest(request)
            stop = issuer("revoke")
            # Store is partitioned from revocation and still able to stage private data.
            after = attest(request)
            observe(method + "-pre-ack", finish(before))
            observe(method + "-partition", finish(after))
            observe(
                method + "-status",
                issuer("state"),
                dict(revoked=1, indexed=int(method == "inspect"), current=True),
            )
            observe(method + "-stop", store("stop", message=stop), "STOPPED")
            observe(
                method + "-post-ack", store("attest", request=request, report=REPORT)
            )
            issuer.proc.kill()
            issuer.proc.wait()
            observe(method + "-offline", store("complete", receipt=after))
            for worker in (store, verifier):
                worker.proc.kill()
                worker.proc.wait()
            issuer, store, verifier = start()
            proof = verifier("verify", source=SOURCE, report=REPORT)
            observe(
                method + "-restart",
                issuer("state"),
                dict(revoked=1, indexed=int(method == "inspect"), current=False),
            )
            observe(method + "-new", issuer("open", method=method, proof=proof))
            observe(method + "-old", finish(before))
    return dict(
        cases=cases, delivery="BLOCKED", scope="R07-IFC/FX01/B private diagnostic"
    )


if __name__ == "__main__":
    print(json.dumps(campaign(), sort_keys=True, indent=2))
