"""One local owner. Append-only events and content-addressed bytes."""

from __future__ import annotations
import json
import secrets
import sqlite3
from pathlib import Path
from typing import TypedDict

from . import jobs
from .jobs import need, Denied, encode, sha, digest

COLORS = {"clay": "#ba684c", "sage": "#668676", "blue": "#436486"}
ROUTE = "Blender 4.3.2 · io_scene_fbx 5.12.5 · Binary FBX 7400"
WARNINGS = [
    "Synthetic preview only. No compatibility or delivery approval.",
    "FBX lost active camera selection. Choose Interior explicitly. Vertex, pose and clip drift occurred. Checks use the imported baseline.",
]


class Proposal(TypedDict):
    id: str
    target: str
    color: str
    version: int
    baseline: str
    camera: str
    project: str
    operation: str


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
    return dict(
        project=state["project"],
        baseline=state["baseline"],
        version=state["version"],
        camera=state["camera"],
        surfaces={o["id"]: o["color"] for o in state["scene"]["objects"]},
    )


def plan(view: dict, prompt: str) -> Proposal:
    need(isinstance(prompt, str) and len(prompt) <= 80, "UNSUPPORTED_REQUEST")
    name = prompt.strip().lower().removeprefix("make accent ")
    need(
        name in COLORS
        and view["camera"] == "Interior"
        and "Accent" in view["surfaces"],
        "UNSUPPORTED_REQUEST",
    )
    need(COLORS[name] != view["surfaces"]["Accent"], "UNCHANGED")
    body = dict(
        project=view["project"],
        baseline=view["baseline"],
        version=view["version"],
        camera=view["camera"],
        operation="appearance.tint/1",
        target="Accent",
        color=COLORS[name],
    )
    return dict(body, id=digest(body))


def policy(state: dict, proposal: Proposal):
    # Treat the planner as untrusted, including a future remote implementation.
    need(
        type(proposal) is dict
        and state["phase"] == "READY"
        and state["camera"] == "Interior",
        "INVALID_PLAN",
    )
    color = proposal.get("color")
    targets = [o for o in state["scene"]["objects"] if o["id"] == "Accent"]
    need(
        len(targets) == 1 and color in COLORS.values() and color != targets[0]["color"],
        "INVALID_PLAN",
    )
    expected = dict(
        project=state["project"],
        baseline=state["baseline"],
        version=state["version"],
        camera="Interior",
        operation="appearance.tint/1",
        target="Accent",
        color=color,
    )
    need(
        encode(proposal) == encode(dict(expected, id=digest(expected))), "INVALID_PLAN"
    )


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
            elif action == "propose":
                need(state["phase"] == "READY")
                policy(state, event["proposal"])
                state.update(phase="PROPOSED", proposal=event["proposal"])
            elif action in ("approve", "reject"):
                need(
                    state["phase"] == "PROPOSED"
                    and state["proposal"]["id"] == event["id"]
                )
                if action == "approve":
                    state.update(
                        phase="APPLIED",
                        override=state["proposal"],
                        scene=effective(base, state["proposal"]),
                        approval=i,
                    )
                else:
                    state.update(phase="READY")
                state["proposal"] = None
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
            elif action == "rollback":
                need(state["phase"] in ("APPLIED", "RENDERED"))
                state.update(
                    phase="READY", override=None, report=None, scene=base, approval=None
                )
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
            approval=state["approval"],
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
            need(
                type(request["version"]) is int
                and request["version"] == state["version"]
                and request["project"] == state["project"],
                "STALE_PROJECT",
            )
            allowed = {
                "upload": ["EMPTY"],
                "select": ["READY"],
                "propose": ["READY"],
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
                event["proposal"] = plan(context(state), request["prompt"])
                policy(state, event["proposal"])
            elif action in ("approve", "reject"):
                need(request["id"] == state["proposal"]["id"], "STALE_PLAN")
                event["id"] = request["id"]
            elif action == "render":
                lineage = self.lineage(state)
                png, capture, checks = jobs.still(state["scene"])
                need(self.store(png) == checks["png"])
                event["report"] = dict(
                    checks, lineage=lineage, capture=self.store(capture)
                )
            self.append(state["revision"], event)
            return self.state()
