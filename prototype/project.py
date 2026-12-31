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

from . import jobs
from .jobs import need, Denied, encode, sha, digest

ROUTE = "Blender 4.3.2 · io_scene_fbx 5.12.5 · Binary FBX 7400"
WARNINGS = [
    "Synthetic preview only. No compatibility or delivery approval.",
    "FBX lost active camera selection. Choose Interior explicitly. Vertex, pose and clip drift occurred. Checks use the imported baseline.",
]


def protected(scene: dict) -> dict:
    return dict(
        schema="protected/1",
        space="world metres Z-up",
        cameras=scene["cameras"],
        objects={
            obj["id"]: digest({k: v for k, v in obj.items() if k != "color"})
            for obj in scene["objects"]
        },
    )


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
    need(
        dialogue.MODEL == approval.VERSIONS["model"]
        and guidance.MODEL == approval.VERSIONS["guidance"],
        "MODEL_DRIFT",
    )
    approval.validate_slots(prompt, reply)
    if recorded is None and reply["kind"] == "refuse":
        category = guidance.classify(prompt)
        if category:
            reply = dict(reply, text="Request declined. " + guidance.HELP[category])
    proposal = None
    if reply["kind"] == "propose":
        proposal = approval.build(view, reply, prompt, at)
        approval.validate(context(state), proposal, prompt, at)
        need(proposal["color"] == reply["color"], "INVALID_PLAN")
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
            ("renderer", jobs.RENDER),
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
        CREATE TABLE IF NOT EXISTS blobs(id TEXT PRIMARY KEY,data BLOB NOT NULL);
        CREATE TABLE IF NOT EXISTS history(seq INTEGER PRIMARY KEY,prev TEXT NOT NULL,event BLOB NOT NULL,id TEXT UNIQUE);
        """)
        for table in ("blobs", "history"):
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

    def state(self) -> dict:
        prev = ""
        events = []
        for parent, data, h in self.db.execute(
            "select prev,event,id from history order by seq"
        ):
            event = json.loads(data)
            need(prev == parent and h == digest([prev, event]))
            prev = h
            if event["action"] == "create":
                events = []
            events.append(event)
        need(events and events[0]["action"] == "create")
        state = dict(
            project=events[0]["project"],
            phase="EMPTY",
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
        for i, event in enumerate(events[1:], 1):
            action = event["action"]
            if action == "upload":
                need(state["phase"] == "EMPTY")
                source = event["source"]
                self.read(source)
                state["source"] = source
                if source == jobs.BLOCKED:
                    state.update(
                        phase="BLOCKED",
                        warnings=[
                            "R7-FX02-relative-1 · Camera selection lost. Coordinate drift. No fallback or rendering."
                        ],
                    )
                else:
                    baseline = json.loads(self.read(event["baseline"]))
                    base = json.loads(self.read(baseline["scene"]))
                    need(
                        source == jobs.pins()["source"] == baseline["source"]
                        and digest(base) == jobs.pins()["scene"]
                    )
                    need(
                        baseline["importer"] == sha(jobs.IMPORT.read_bytes())
                        and baseline["schema"] == "room/1"
                    )
                    need(self.read(baseline["manifest"]) == encode(protected(base)))
                    state.update(
                        phase="READY",
                        scene=base,
                        baseline=event["baseline"],
                        manifest=baseline["manifest"],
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
                    approval=i if active else None,
                    report=None,
                    verification=event.get("verification"),
                    receipt=event,
                    clarification=None,
                )
            elif action == "render":
                report = event["report"]
                need(
                    state["phase"] == "APPLIED"
                    and encode(report["lineage"]) == encode(self.lineage(state))
                )
                capture = json.loads(self.read(report["capture"]))
                need(
                    capture["scene"] == report["lineage"]["scene"]
                    and capture["png"] == report["png"]
                )
                jobs.validate_checks(
                    self.read(report["png"]),
                    {k: report[k] for k in ("png", "geometry", "appearance", "camera")},
                )
                state.update(phase="RENDERED", report=report)
            else:
                raise Denied("INVALID_HISTORY")
            state["version"] = i
        return state

    @staticmethod
    def lineage(state: dict) -> dict:
        return dict(
            schema="local-report/1",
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
            profile=jobs.PROFILE,
            workers=version_info(),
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
                "render": set(),
                "rollback": set(),
            }
            need(
                action in fields
                and set(request) == fields[action] | {"project", "version"},
                "INVALID_REQUEST",
            )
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
                    snapshot = dict(
                        schema="room/1",
                        source=source,
                        scene=self.store(encode(scene)),
                        manifest=self.store(encode(protected(scene))),
                        importer=sha(jobs.IMPORT.read_bytes()),
                    )
                    event["baseline"] = self.store(encode(snapshot))
                event["source"] = self.store(raw)
            elif action == "select":
                need(request["camera"] == "Interior", "UNKNOWN_CAMERA")
                event["camera"] = request["camera"]
            elif action == "propose":
                event = turn(state, request["prompt"], int(time.time()))
            elif action in ("approve", "reject", "rollback"):
                if action != "rollback":
                    need(request["id"] == state["proposal"]["id"], "STALE_PLAN")
                base = json.loads(
                    self.read(json.loads(self.read(state["baseline"]))["scene"])
                )
                event, _ = decision(state, action, int(time.time()), base)
            elif action == "render":
                lineage = self.lineage(state)
                png, capture, checks = jobs.still(state["scene"])
                need(self.store(png) == checks["png"])
                event["report"] = dict(
                    checks, lineage=lineage, capture=self.store(capture)
                )
            self.append(state["revision"], event)
            return self.state()
