"""Versioned Strict Render policy. No renderer, database or provider credentials."""

from typing import TypedDict
import re

from .jobs import need, digest, encode

VERSIONS = dict(
    provider="local",
    guidance="refusal-nb/1",
    model="room-grammar/2",
    prompt="scene-dialogue/1",
    schema="visual-plan/2",
    catalogue="strict/1",
    policy="approval/2",
)
OWNER = "local-owner"
TTL = 300
PALETTE = {"#668676": "sage", "#ba684c": "clay", "#436486": "blue"}


class Proposal(TypedDict):
    id: str
    versions: dict[str, str]
    project: str
    source: str
    baseline: str
    version: int
    camera: str
    manifest: str
    actor: str
    issued: int
    expires: int
    status: str
    instruction: str
    operation: str
    target: str
    property: str
    permission: str
    before: str
    color: str
    confidence: str
    evidence: dict
    warnings: list[str]
    assumptions: list[str]
    dependencies: dict
    rollback: str
    impact: str


def _canonical(view: dict, color: str, prompt: str, issued: int) -> Proposal:
    """Construct the only payload the executor can accept from trusted facts."""
    need(
        view["camera"] == "Interior"
        and type(view["version"]) is int
        and view["version"] >= 0
        and type(issued) is int
        and issued >= 0
        and all(
            isinstance(view[k], str) and re.fullmatch("[0-9a-f]{64}", view[k])
            for k in ("baseline", "source", "manifest")
        )
        and isinstance(view["project"], str)
        and re.fullmatch("[0-9a-f]{32}", view["project"]),
        "INVALID_CONTEXT",
    )
    before = view["surfaces"].get("Accent")
    need(
        type(color) is str
        and color in PALETTE
        and type(before) is str
        and re.fullmatch("#[0-9a-f]{6}", before)
        and color != before,
        "INVALID_PLAN",
    )
    need(type(prompt) is str and 0 < len(prompt) <= 256, "INVALID_REQUEST")
    body = dict(
        versions=dict(VERSIONS),
        actor=OWNER,
        project=view["project"],
        source=view["source"],
        baseline=view["baseline"],
        manifest=view["manifest"],
        version=view["version"],
        camera="Interior",
        issued=issued,
        expires=issued + TTL,
        status="pending",
        instruction=digest([view.get("prior"), prompt]),
        operation="appearance.tint/1",
        target="Accent",
        property="color",
        permission="owner.explicit-once",
        before=before,
        color=color,
        confidence="Exact ID and palette match. No probability assigned.",
        evidence=dict(
            object="Accent",
            field="objects[Accent].color",
            value=before,
            source=view["source"],
        ),
        assumptions=["Imported world-space scene is the reference."],
        warnings=["Synthetic preview only. FBX import drift remains."],
        dependencies=dict(
            mode="Strict Render", scene="room/1", palette="atrium/1", camera="Interior"
        ),
        rollback=view["baseline"],
        impact=f"Recolour Accent from {before} to {PALETTE[color]} ({color}). Geometry, other surfaces and camera stay locked.",
    )
    return dict(body, id=digest(body))


def build(view: dict, response: dict, prompt: str, now: int) -> Proposal:
    need(
        type(response) is dict
        and set(response) == {"kind", "text", "target", "color"}
        and response["kind"] == "propose"
        and response["target"] == "Accent",
        "INVALID_PLAN",
    )
    return _canonical(view, response["color"], prompt, now)


def consent_scope(view: dict, prompt: str, color: str):
    """Independently check explicit target and value, without calling the planner."""
    need(prompt.isascii() and prompt.isprintable(), "INVALID_PLAN")
    text = " ".join(prompt.lower().split())
    words = re.sub(r"[.?!]$", "", text).split()
    if words[:2] in (["can", "you"], ["could", "you"]):
        words = words[2:]
    if words[:1] == ["please"]:
        words = words[1:]
    if words[-1:] == ["please"]:
        words = words[:-1]
    prior = view.get("prior") or {}
    label = PALETTE[color]
    if prior.get("kind") == "clarify":
        if (
            words in ([label], ["use", label])
            and prior.get("target") == "Accent"
            and prior.get("color") is None
        ):
            return
        if (
            " ".join(words)
            in ("accent", "the accent", "accent wall", "the accent wall")
            and prior.get("target") is None
            and prior.get("color") == color
        ):
            return
    for name in ("accent", "the accent", "accent wall", "the accent wall"):
        if " ".join(words) in (
            f"give {name} a {label} finish",
            f"i'd like {label} on {name}",
            f"i would like {label} on {name}",
        ):
            return
    if words and words[0] in {
        "paint",
        "tint",
        "make",
        "repaint",
        "recolor",
        "recolour",
        "change",
        "set",
    }:
        words = words[1:]
    if words[:1] == ["the"]:
        words = words[1:]
    need(words[:1] == ["accent"], "INVALID_PLAN")
    words = words[1:]
    for options in (("wall",), ("colour", "color"), ("to",)):
        if words and words[0] in options:
            words = words[1:]
    need(words == [label], "INVALID_PLAN")


def validate(view: dict, proposal: Proposal, prompt: str, now: int):
    """Deny extra fields and type coercion, even with a recomputed client hash."""
    need(type(proposal) is dict and type(now) is int, "INVALID_PLAN")
    expected = _canonical(view, proposal.get("color"), prompt, proposal.get("issued"))
    need(encode(proposal) == encode(expected), "INVALID_PLAN")
    consent_scope(view, prompt, proposal["color"])
    need(expected["issued"] <= now < expected["expires"], "PLAN_EXPIRED")


def validate_slots(prompt: str, reply: dict):
    """A clarification may carry only one explicitly supplied slot."""
    target, color = reply["target"], reply["color"]
    if reply["kind"] != "clarify":
        return
    need(not (target and color), "INVALID_CLARIFICATION")
    if target is None and color is None:
        return
    text = " ".join(prompt.lower().split()).rstrip(".?!")
    text = re.sub(r"^(?:can you |could you )?(?:please )?", "", text).removesuffix(
        " please"
    )
    text = re.sub(
        r"^(?:make|paint|tint|repaint|recolor|recolour|change|set) ", "", text
    ).removeprefix("the ")
    if target is not None:
        need(
            target == "Accent"
            and color is None
            and re.fullmatch(
                r"accent(?: wall)?(?: (?:warmer|cooler|lighter|darker|brighter|nicer|(?:sage|clay|blue) or (?:sage|clay|blue)))?",
                text,
            ),
            "INVALID_CLARIFICATION",
        )
    else:
        need(
            isinstance(color, str)
            and color in PALETTE
            and re.fullmatch(
                r"(?:(?:wall|surface|it|this|that|feature wall|door|batten|leaf|panel)(?: colou?r)?(?: to)? )?"
                + PALETTE[color],
                text,
            ),
            "INVALID_CLARIFICATION",
        )
