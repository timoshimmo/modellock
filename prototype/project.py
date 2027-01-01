"""One local owner. Append-only events and content-addressed bytes."""

from __future__ import annotations
import json
from copy import deepcopy
import secrets
import sqlite3
from pathlib import Path
import time
from . import approval, dialogue, guidance
from .approval import Proposal, OWNER

from . import jobs, pipeline, inventory, provenance
from .inventory import protected
from .render import verify
from .jobs import need, Denied, encode, sha, digest

ROUTE = "Blender 4.3.2 · io_scene_fbx 5.12.5 · Binary FBX 7400"
WARNINGS = [
    "Synthetic preview only. No compatibility or delivery approval.",
    "FBX lost active camera selection. Choose Interior explicitly. Vertex, pose and clip drift occurred. Checks use the imported baseline.",
]


def context(state: dict) -> dict:
    """Minimal read-only planner projection. No files, mesh or executable access."""
    need(
        state["phase"] in ("READY", "PROPOSED") and state["camera"] == "Interior",
        "CAMERA_REQUIRED",
    )
    surfaces = {o["id"]: o["color"] for o in state["scene"]["objects"]}
    need(
        len(surfaces) == len(state["scene"]["objects"]) and "Accent" in surfaces,
        "INVALID_CONTEXT",
    )
    return dict(
        project=state["project"],
        source=state["source"],
        manifest=state["manifest"],
        baseline=state["baseline"],
        version=state["version"],
        camera=state["camera"],
        surfaces=surfaces,
        prior=state["clarification"],
    )


def require_current_models():
    need(
        dialogue.MODEL == approval.VERSIONS["model"]
        and guidance.MODEL == approval.VERSIONS["guidance"],
        "MODEL_DRIFT",
    )


def check_message(view, prompt, reply, *, replay):
    # Recompute the allowed answer and slots from trusted context, never the
    # planner's mutable copy. Historical refusals may include registered help.
    expected = dialogue.interpret(view, prompt, view["prior"])
    if replay and expected["kind"] == "refuse":
        help_text = guidance.HELP.get(guidance.route(prompt))
        if help_text and reply == dict(expected, text="Request declined. " + help_text):
            return
    need(encode(expected) == encode(reply), "INVALID_REPLY")


def turn(state: dict, prompt: str, at: int, *, recorded: dict | None = None) -> dict:
    need(
        type(prompt) is str
        and 0 < len(prompt) <= 256
        and prompt.strip()
        and prompt.isprintable(),
        "INVALID_REQUEST",
    )
    view = context(state)
    need(type(at) is int and at >= 0, "INVALID_TIME")
    if recorded is None:
        require_current_models()
        isolated = deepcopy(view)
        try:
            reply = dialogue.respond(isolated, prompt, isolated["prior"])
        except (TimeoutError, ConnectionError) as exc:
            raise Denied("PLANNER_UNAVAILABLE") from exc
    else:
        # History is data. Never contact a provider to open, reject or revert.
        reply = recorded
    need(
        type(reply) is dict
        and set(reply) == {"kind", "text", "target", "color"}
        and reply["kind"] in ("answer", "clarify", "refuse", "propose")
        and type(reply["text"]) is str,
        "INVALID_REPLY",
    )
    approval.validate_slots(prompt, reply)
    if reply["kind"] != "propose":
        check_message(view, prompt, reply, replay=recorded is not None)
    if recorded is None and reply["kind"] == "refuse":
        try:
            category = guidance.classify(prompt)
        except (ConnectionError, TimeoutError):
            category = None
        if (
            type(category) is str
            and category in guidance.HELP
            and category == guidance.route(prompt)
        ):
            reply = dict(reply, text="Request declined. " + guidance.HELP[category])
    proposal = None
    if reply["kind"] == "propose":
        proposal = approval.build(view, reply, prompt, at)
        approval.validate(context(state), proposal, prompt, at)
        need(proposal["color"] == reply["color"], "INVALID_PLAN")
        check_message(view, prompt, reply, replay=recorded is not None)
    return dict(
        action="propose",
        at=at,
        actor=OWNER,
        prompt=prompt,
        response=reply,
        versions=approval.VERSIONS,
        proposal=proposal,
        replaces=state["proposal"]["id"] if state["proposal"] else None,
        grounding={
            k: view[k]
            for k in ("project", "source", "baseline", "manifest", "version", "camera")
        },
    )


def verify_result(
    base: dict, result: dict, manifest: str, override: Proposal | None
) -> dict:
    expected = {o["id"]: o["color"] for o in base["objects"]}
    if override:
        expected["Accent"] = override["color"]
    canonical = deepcopy(base)
    for item in canonical["objects"]:
        item["color"] = expected[item["id"]]
    need(encode(result) == encode(canonical), "VERIFICATION_BLOCKED")
    checks = dict(
        geometry=protected(result)["objects"] == protected(base)["objects"]
        and len(result["objects"]) == len(base["objects"]),
        camera=encode(result["cameras"]) == encode(base["cameras"]),
        appearance={o["id"]: o["color"] for o in result["objects"]} == expected,
    )
    need(
        all(checks.values()) and digest(protected(result)) == manifest,
        "VERIFICATION_BLOCKED",
    )
    return checks


def decision(state: dict, action: str, at: int, base: dict) -> tuple[dict, dict]:
    proposal = state["proposal"] if action != "rollback" else state["override"]
    need(proposal is not None, "WRONG_PHASE")
    event = dict(
        action=action,
        id=proposal["id"],
        at=at,
        actor=OWNER,
        project=state["project"],
        version=state["version"],
        baseline=state["baseline"],
        scope=proposal["permission"],
    )
    if action == "reject":
        return event, base
    if action == "approve":
        last = state["turns"][-1]
        view = context(state)
        view.update(version=state["version"] - 1, prior=last["prior"])
        approval.validate(view, proposal, last["prompt"], at)
        need(
            proposal["issued"] == last["at"]
            and proposal["color"] == last["response"]["color"],
            "STALE_PLAN",
        )
    active = proposal if action == "approve" else None
    result = effective(deepcopy(base), deepcopy(active))
    return dict(
        event,
        verification=verify_result(base, result, state["manifest"], active),
        result=digest(result),
        resultVersion=state["version"] + 1,
    ), result


def effective(base: dict, override: Proposal | None) -> dict:
    if override is None:
        return base
    objects = [
        dict(o, color=override["color"]) if o["id"] == "Accent" else o
        for o in base["objects"]
    ]
    result = dict(base, objects=objects)
    need(protected(result) == protected(base))
    return result


def version_info():
    return {
        name: sha(path.read_bytes())
        for name, path in [
            ("importer", jobs.IMPORT),
            ("inventory", Path(inventory.__file__)),
            ("provenance", Path(provenance.__file__)),
            ("renderer", jobs.RENDER),
            ("launcher", Path(jobs.__file__)),
            ("pipeline", Path(pipeline.__file__)),
            ("verifier", jobs.VERIFY),
            ("executor", Path(__file__)),
            ("policy", Path(approval.__file__)),
            ("planner", Path(dialogue.__file__)),
            ("guidance", Path(guidance.__file__)),
        ]
    }


class Project:
    def __init__(self, path: Path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA recursive_triggers=ON;
        CREATE TABLE IF NOT EXISTS expired(id TEXT PRIMARY KEY,observed INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS blobs(id TEXT PRIMARY KEY,data BLOB NOT NULL);
        CREATE TABLE IF NOT EXISTS history(seq INTEGER PRIMARY KEY,prev TEXT NOT NULL,event BLOB NOT NULL,id TEXT UNIQUE);
        """)
        for table in ("blobs", "history", "expired"):
            for action in ("UPDATE", "DELETE"):
                self.db.execute(f"""CREATE TRIGGER IF NOT EXISTS freeze_{table}_{action}
                BEFORE {action} ON {table} BEGIN SELECT RAISE(ABORT,'immutable'); END""")
        if not self.db.execute("select 1 from history limit 1").fetchone():
            with self.db:
                self.append("", dict(action="create", project=secrets.token_hex(16)))

    def append(self, previous: str, event: dict):
        self.db.execute(
            "insert into history(prev,event,id) values(?,?,?)",
            (previous, encode(event), digest([previous, event])),
        )

    def store(self, raw: bytes) -> str:
        key = sha(raw)
        self.db.execute("insert or ignore into blobs values(?,?)", (key, raw))
        need(self.read(key) == raw)
        return key

    def read(self, key: str) -> bytes:
        row = self.db.execute("select data from blobs where id=?", (key,)).fetchone()
        need(row is not None and sha(row[0]) == key)
        return row[0]

    def reference(self, record, key):
        identity = record.get(key)
        message = "INCOMPLETE_LINEAGE:" + key
        need(type(identity) is str, message)
        try:
            data = self.read(identity)
        except Denied as exc:
            raise Denied(message) from exc
        need(sha(data) == identity, message)
        return data

    def document(self, record, key):
        data = self.reference(record, key)
        try:
            value = json.loads(data, object_pairs_hook=verify.unique)
            need(type(value) is dict and encode(value) == data, "INVALID_HISTORY")
        except (ValueError, TypeError, RecursionError) as exc:
            raise Denied("INVALID_HISTORY") from exc
        return value

    def state(self) -> dict:
        prev = ""
        events = []
        for parent, data, h in self.db.execute(
            "select prev,event,id from history order by seq"
        ):
            try:
                event = json.loads(data, object_pairs_hook=verify.unique)
                need(type(event) is dict and encode(event) == data, "INVALID_HISTORY")
            except (ValueError, TypeError, RecursionError) as exc:
                raise Denied("INVALID_HISTORY") from exc
            need(prev == parent and h == digest([prev, event]))
            prev = h
            if event["action"] == "create":
                events = []
            events.append(event)
        need(events and events[0]["action"] == "create")
        state = dict(
            project=events[0]["project"],
            phase="EMPTY",
            job=None,
            outputs=[],
            protected=None,
            audit=None,
            importRun=None,
            records={},
            references={},
            requests={},
            turns=[],
            clarification=None,
            verification=None,
            receipt=None,
            source=None,
            baseline=None,
            scene=None,
            manifest=None,
            route=ROUTE,
            warnings=WARNINGS,
            camera=None,
            proposal=None,
            report=None,
            version=0,
            revision=prev,
            override=None,
        )
        base = None
        admitted = None
        for event in events[1:]:
            i = state["version"] + 1
            action = event["action"]
            if action == "job":
                self.fold_job(state, event)
                if "request" in event:
                    admitted = event["lineage"]
                continue
            need(action == "render" or not pipeline.active(state["job"]), "JOB_ACTIVE")
            if action == "upload":
                need(state["phase"] == "EMPTY")
                self.reference(event, "source")
                source = event["source"]
                state["source"] = source
                if source == jobs.BLOCKED:
                    state.update(
                        phase="BLOCKED",
                        warnings=[
                            "R7-FX02-relative-1 · Camera selection lost. Coordinate drift. No fallback or rendering."
                        ],
                    )
                else:
                    baseline = self.document(event, "baseline")
                    need(
                        set(baseline)
                        == {
                            "source",
                            "schema",
                            "scene",
                            "audit",
                            "manifest",
                            "facts",
                            "importer",
                        },
                        "INVALID_HISTORY",
                    )
                    base = self.document(baseline, "scene")
                    need(
                        source == jobs.pins()["source"] == baseline["source"]
                        and baseline["scene"] == jobs.pins()["scene"]
                    )
                    need(
                        baseline["importer"] == sha(jobs.IMPORT.read_bytes())
                        and baseline["schema"] == "room/1"
                    )
                    manifest = protected(base)
                    need(self.reference(baseline, "manifest") == encode(manifest))
                    audit = inventory.audit(base)
                    need(
                        self.reference(baseline, "audit") == encode(audit),
                        "AUDIT_MISMATCH",
                    )
                    need(
                        self.reference(baseline, "facts") == inventory.fact_bytes(),
                        "IMPORT_FACTS_INVALID",
                    )
                    need(
                        event.get("importRun")
                        == provenance.import_id(state["project"], event["baseline"]),
                        "INCOMPLETE_LINEAGE",
                    )
                    state.update(
                        phase="READY",
                        scene=base,
                        baseline=event["baseline"],
                        manifest=baseline["manifest"],
                        protected=manifest,
                        audit=audit,
                        importRun=event["importRun"],
                    )
            elif action == "select":
                need(
                    state["phase"] == "READY"
                    and [c["id"] for c in base["cameras"]] == [event["camera"]]
                )
                state["camera"] = event["camera"]
                state["clarification"] = None
            elif action == "propose":
                need(
                    encode(event)
                    == encode(
                        turn(
                            state,
                            event["prompt"],
                            event["at"],
                            recorded=event["response"],
                        )
                    )
                )
                reply = event["response"]
                state["turns"].append(
                    dict(
                        id=digest(event),
                        prompt=event["prompt"],
                        response=reply,
                        at=event["at"],
                        prior=state["clarification"],
                        grounding=event["grounding"],
                    )
                )
                state.update(
                    proposal=event["proposal"],
                    phase="PROPOSED" if event["proposal"] else "READY",
                    clarification=reply if reply["kind"] == "clarify" else None,
                    verification=None,
                )
            elif action in ("approve", "reject", "rollback"):
                need(
                    state["phase"]
                    in (
                        ("APPLIED", "RENDERED")
                        if action == "rollback"
                        else ("PROPOSED",)
                    )
                )
                expected, verified = decision(state, action, event["at"], base)
                need(encode(expected) == encode(event))
                active = state["proposal"] if action == "approve" else None
                state.update(
                    phase="APPLIED" if active else "READY",
                    override=active,
                    proposal=None,
                    scene=verified,
                    job=None,
                    approval=i if active else None,
                    report=None,
                    verification=event.get("verification"),
                    receipt=event,
                    clarification=None,
                )
            elif action == "render":
                report = event.get("report")
                job = state["job"]
                need(
                    state["phase"] == "APPLIED" and job and job["status"] == "VERIFYING"
                )
                provenance.require_links(report)
                lineage = self.lineage(state, job["profile"], job["view"], admitted)
                provenance.match_links(report["lineage"], lineage)
                need(digest(lineage) == job["binding"])
                png = self.reference(report, "png")
                capture = json.loads(
                    self.reference(report, "capture"), object_pairs_hook=verify.unique
                )
                checks = verify.check(
                    encode(state["scene"]),
                    capture,
                    png,
                    job["profile"],
                    pipeline.token(job),
                )
                diagnostics = jobs.validate_checks(
                    png, checks, job["profile"], lineage["expectedRGB"]
                )
                finished = pipeline.advance(
                    job,
                    "COMPLETE",
                    report["job"]["events"][-1]["at"],
                    diagnostics=diagnostics,
                )
                provenance.match_links(
                    report,
                    provenance.seal(checks, finished, lineage, report["capture"]),
                )
                provenance.index(state, report)
                state["outputs"].append(
                    dict(
                        id=job["id"],
                        profile=job["profile"],
                        view=job["view"],
                        version=i,
                        png=report["png"],
                        reportDigest=digest(report),
                        report=report,
                    )
                )
                state.update(phase="RENDERED", report=report, job=finished)
            else:
                raise Denied("INVALID_HISTORY")
            state["version"] = i
        # A read can be the only observation of expiry (the UI disables approve).
        # Remember it without changing the scene or committing a caller's transaction.
        if state["phase"] == "PROPOSED" and not self.db.in_transaction:
            plan = state["proposal"]
            now = int(time.time())
            if now >= plan["expires"]:
                with self.db:
                    self.db.execute(
                        "insert or ignore into expired values(?,?)", (plan["id"], now)
                    )
        return state

    @staticmethod
    def lineage(
        state: dict, profile: str, view: str, frozen: dict | None = None
    ) -> dict:
        return dict(
            schema="local-report/4",
            expectedRGB=verify.reference(state["scene"], profile),
            importRun=state["importRun"],
            audit=digest(state["audit"]),
            facts=sha(inventory.fact_bytes()),
            turn=state["turns"][-1]["id"],
            conversation=[turn["id"] for turn in state["turns"]],
            approvalId=digest(state["receipt"]),
            missing=[],
            project=state["project"],
            source=state["source"],
            baseline=state["baseline"],
            manifest=state["manifest"],
            scene=digest(state["scene"]),
            operation=state["override"],
            approval=state["receipt"],
            version=state["version"],
            camera=state["camera"],
            route=ROUTE,
            profile=profile,
            settings=verify.PROFILES[profile] if frozen is None else frozen["settings"],
            view=dict(
                name=view,
                camera=state["scene"]["cameras"][0],
                revision=state["version"],
                parent=state["outputs"][-1]["id"] if state["outputs"] else None,
            ),
            materials=digest(
                [(o["id"], o["color"]) for o in state["scene"]["objects"]]
            ),
            validation="exact-import/1",
            workers=version_info() if frozen is None else frozen["workers"],
            delivery="BLOCKED",
        )

    def change(self, action: str, request: dict, raw: bytes = b"") -> dict:
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            state = self.state()
            fields = {
                "upload": set(),
                "reset": set(),
                "select": {"camera"},
                "propose": {"prompt"},
                "approve": {"id"},
                "reject": {"id"},
                "render": {"profile", "view", "key"},
                "cancel": {"id", "attempt"},
                "retry": {"id", "attempt"},
                "rollback": set(),
            }
            need(
                action in fields
                and set(request) == fields[action] | {"project", "version"},
                "INVALID_REQUEST",
            )
            if action == "render":
                need(type(request["key"]) is str, "INVALID_REQUEST")
                previous = state["requests"].get(request["key"])
                if previous:
                    pipeline.match(previous, request)
                    need(
                        state["job"] and state["job"]["key"] == request["key"],
                        "STALE_JOB",
                    )
                    return state
                pipeline.admit(request)
            # A lost response may be retried with the same one-use plan key.
            if (
                action == "approve"
                and state["phase"] == "APPLIED"
                and request["project"] == state["project"]
                and type(request["version"]) is int
                and request["version"] == state["receipt"]["version"]
                and request["id"] == state["receipt"]["id"]
            ):
                return state
            need(
                type(request["version"]) is int
                and request["version"] == state["version"]
                and request["project"] == state["project"],
                "STALE_PROJECT",
            )
            if action in ("retry", "cancel"):
                job = state["job"]
                pipeline.same_attempt(job, request["id"], request["attempt"])
                if action == "retry":
                    pipeline.admit(job)
                return self.transition(
                    state, "QUEUED" if action == "retry" else "CANCELLED"
                )
            need(not pipeline.active(state["job"]), "JOB_ACTIVE")
            allowed = {
                "upload": ["EMPTY"],
                "select": ["READY"],
                "propose": ["READY", "PROPOSED"],
                "approve": ["PROPOSED"],
                "reject": ["PROPOSED"],
                "render": ["APPLIED"],
                "rollback": ["APPLIED", "RENDERED"],
            }
            need(action == "reset" or state["phase"] in allowed[action], "WRONG_PHASE")
            event = dict(action=action)
            if action == "reset":
                event = dict(action="create", project=secrets.token_hex(16))
            elif action == "upload":
                source = sha(raw)
                if source != jobs.BLOCKED:
                    scene = jobs.import_room(raw)
                    need(digest(scene) == jobs.pins()["scene"], "SCENE_DRIFT")
                    audit = inventory.audit(scene)
                    need(audit["eligibility"]["preview"] is True, "IMPORT_INELIGIBLE")
                    snapshot = dict(
                        audit=self.store(encode(audit)),
                        facts=self.store(inventory.fact_bytes()),
                        schema="room/1",
                        source=source,
                        scene=self.store(encode(scene)),
                        manifest=self.store(encode(protected(scene))),
                        importer=sha(jobs.IMPORT.read_bytes()),
                    )
                    event["baseline"] = self.store(encode(snapshot))
                    event["importRun"] = provenance.import_id(
                        state["project"], event["baseline"]
                    )
                event["source"] = self.store(raw)
            elif action == "select":
                need(request["camera"] == "Interior", "UNKNOWN_CAMERA")
                event["camera"] = request["camera"]
            elif action == "propose":
                event = turn(state, request["prompt"], int(time.time()))
            elif action in ("approve", "reject", "rollback"):
                if action != "rollback":
                    need(request["id"] == state["proposal"]["id"], "STALE_PLAN")
                base = self.document(self.document(state, "baseline"), "scene")
                now = int(time.time())
                if action == "approve":
                    require_current_models()
                    plan = state["proposal"]
                    need(
                        not self.db.execute(
                            "select 1 from expired where id=?", (plan["id"],)
                        ).fetchone(),
                        "PLAN_EXPIRED",
                    )
                    if now >= plan["expires"]:
                        # No project edits precede this guard. Persist the denial
                        # across restarts even if the host clock later regresses.
                        self.db.execute(
                            "insert into expired values(?,?)", (plan["id"], now)
                        )
                        self.db.commit()
                        raise Denied("PLAN_EXPIRED")
                event, _ = decision(state, action, now, base)
            elif action == "render":
                need(jobs.VERIFY.is_file(), "VERIFIER_UNAVAILABLE")
                accepted = self.lineage(state, request["profile"], request["view"])
                event = dict(
                    action="job", request=request, lineage=accepted, at=time.time()
                )
            self.append(state["revision"], event)
            return self.state()

    def fold_job(self, state: dict, event: dict):
        need(state["phase"] == "APPLIED", "STALE_SCENE")
        if "request" in event:
            req = event["request"]
            need(
                not pipeline.active(state["job"])
                and req["version"] == state["version"]
                and req["project"] == state["project"]
                and req["key"] not in state["requests"],
                "STALE_SCENE",
            )
            state["requests"][req["key"]] = req
            lineage = self.lineage(state, req["profile"], req["view"], event["lineage"])
            pipeline.match(lineage, event["lineage"])
            state["job"] = pipeline.create(req, lineage, event["at"])
        else:
            job = state["job"]
            pipeline.same_attempt(job, event["id"], event["attempt"])
            need(event["status"] != "COMPLETE")
            state["job"] = pipeline.advance(
                job,
                event["status"],
                event["at"],
                event["reason"],
                event.get("diagnostics"),
            )

    def transition(self, state: dict, status: str, reason: str = "", diagnostics=None):
        job = state["job"]
        event = dict(
            action="job",
            id=job["id"],
            attempt=job["attempt"],
            status=status,
            reason=reason,
            at=time.time(),
        )
        if status in ("FAILED", "CANCELLED"):
            event["diagnostics"] = diagnostics or jobs.unavailable(reason or status)
        self.append(state["revision"], event)
        return self.state()

    def worker_lost(self, identity, attempt, *, before_claim=False):
        """Only the exact live attempt can be failed by the local dispatcher."""
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            state = self.state()
            job = state["job"]
            if (
                not pipeline.active(job)
                or type(attempt) is not int
                or (job["id"], job["attempt"]) != (identity, attempt)
            ):
                return state
            if before_claim and job["status"] != "QUEUED":
                return state
            return self.transition(
                state,
                "FAILED",
                "CAPACITY_UNAVAILABLE" if before_claim else "WORKER_CRASH",
            )

    def recover(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            state = self.state()
            if pipeline.active(state["job"]):
                self.transition(state, "FAILED", "INTERRUPTED")

    def run(self, identity: str, attempt: int):
        """One worker per claim. Never hold the write lock during a subprocess."""

        # Local claim lifetime covers both children and handoffs. Attempt
        # numbers fence old workers after another connection recovers a job.
        def live():
            need(time.monotonic() < expires, "WORKER_TIMEOUT")

        def current(*, claiming=False):
            self.db.execute("BEGIN IMMEDIATE")
            state = self.state()
            job = state["job"]
            pipeline.same_attempt(job, identity, attempt)
            need(pipeline.active(job), "STALE_ATTEMPT")
            if not claiming:
                live()
            return state

        with self.db:
            state = current(claiming=True)
            need(state["job"]["status"] == "QUEUED", "ALREADY_CLAIMED")
            first = self.transition(state, "PREPARING")
        expires = time.monotonic() + pipeline.CLAIM_SECONDS
        job = first["job"]
        revision = first["revision"]

        def stage(status):
            nonlocal revision
            with self.db:
                revision = self.transition(current(), status)["revision"]
            return pipeline.token(job)

        def cancelled():
            live()
            return (
                self.db.execute(
                    "SELECT id FROM history ORDER BY seq DESC LIMIT 1"
                ).fetchone()[0]
                != revision
            )

        try:
            pipeline.admit(job)
            need(jobs.VERIFY.is_file(), "VERIFIER_UNAVAILABLE")
            lineage = self.lineage(first, job["profile"], job["view"])
            need(digest(lineage) == job["binding"], "STALE_SCENE")
            derived = json.loads(encode(first["scene"]))
            need(
                [c["id"] for c in derived["cameras"]] == [first["camera"]],
                "UNSUPPORTED_CAMERA",
            )
            png, capture, checks = jobs.still(derived, job["profile"], stage, cancelled)
            with self.db:
                state = current()
                need(jobs.VERIFY.is_file(), "VERIFIER_UNAVAILABLE")
                need(
                    digest(self.lineage(state, job["profile"], job["view"]))
                    == job["binding"],
                    "STALE_SCENE",
                )
                diagnostics = jobs.validate_checks(
                    png, checks, job["profile"], lineage["expectedRGB"]
                )
                finished = pipeline.advance(
                    state["job"], "COMPLETE", time.time(), diagnostics=diagnostics
                )
                need(self.store(png) == checks["png"])
                report = provenance.seal(checks, finished, lineage, self.store(capture))
                live()
                self.append(state["revision"], dict(action="render", report=report))
                self.state()  # full readback inside the same transaction
                live()
        except Exception as exc:
            reason = str(exc) if isinstance(exc, Denied) else "INVALID_OUTPUT"
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                state = self.state()
                latest = state["job"]
                if pipeline.active(latest) and (latest["id"], latest["attempt"]) == (
                    identity,
                    attempt,
                ):
                    self.transition(
                        state, "FAILED", reason, getattr(exc, "diagnostics", None)
                    )
