"""Versioned Strict Render policy. No renderer, database or provider credentials."""

from typing import TypedDict
import re

from .jobs import need, digest, encode

VERSIONS = dict(
    provider="local",
    guidance="refusal-routing/2",
    model="room-grammar/3",
    prompt="scene-dialogue/1",
    schema="visual-plan/2",
    catalogue="strict/1",
    policy="approval/3",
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


def normalized(prompt: str) -> str:
    """Strip only known request framing. Keep the original text in the receipt."""
    if (
        type(prompt) is not str
        or not 0 < len(prompt) <= 256
        or not prompt.isprintable()
    ):
        return ""
    plain = prompt.replace("’", "'")
    if not plain.isascii():
        return ""
    text = re.sub(r"[.?!]$", "", " ".join(plain.lower().split()))
    text = re.sub(r"(?:,? (?:please|thanks|thank you|pls))$", "", text)
    text = re.sub(r"^(?:please|pls),? ", "", text)
    text = re.sub(
        r"^(?:for (?:the interior view|review only|review|(?:our |my |the )?next (?:draft|option|version|render))|in (?:the )?interior(?: view)?),? ",
        "",
        text,
    )
    text = re.sub(
        r"^(?:(?:can|could|would|will) (?:you|we)|let's|let us|i(?:'d| would) like(?: you)? to|i want(?: you)? to) ",
        "",
        text,
    )
    text = re.sub(r"^(?:please|pls|kindly),? ", "", text)
    return re.sub(
        r" (?:for (?:my |our )?review|before signing off|in (?:my|our|the) next (?:option|draft|version|render))$",
        "",
        text,
    )


def inquiry(prompt: str, text: str) -> bool:
    """Question fragments and observations never count as a missing slot."""
    if re.fullmatch(
        r"(?:show(?: me)? |see )(?:the )?accent(?: wall)?(?:'s)?(?: colou?r| tint)?",
        text,
    ):
        return True
    if text.startswith("see ") and not re.fullmatch(
        r"see (?:the )?accent(?: wall)? in (?:blue|clay|sage)", text
    ):
        return True
    if prompt.rstrip().endswith("?"):
        return bool(re.match(r"^(?:the )?(?:accent|blue|clay|sage)\b", text))
    return False


def consent_scope(view: dict, prompt: str, color: str):
    """Consume an entire allowlisted phrase independently of planner output."""
    text = normalized(prompt)
    need(bool(text) and color in PALETTE and not inquiry(prompt, text), "INVALID_PLAN")
    prior = view.get("prior") or {}
    label = PALETTE[color]
    targets = ("accent", "the accent", "accent wall", "the accent wall")
    if prior.get("kind") == "clarify":
        if (
            text in (label, "use " + label, "go with " + label)
            and prior.get("target") == "Accent"
            and prior.get("color") is None
        ):
            return
        if (
            text in targets
            and prior.get("target") is None
            and prior.get("color") == color
        ):
            return
    # The only permitted value must occur exactly once. Never infer it from
    # assistant text, another object, a confidence score or arbitrary context.
    words = text.split()
    need([w for w in words if w in PALETTE.values()] == [label], "INVALID_PLAN")
    for lead in (
        "i'd like ",
        "i would like ",
        "i want ",
        "i need ",
        "propose ",
        "suggest ",
        "show me ",
    ):
        if text.startswith(lead):
            text = text[len(lead) :]
            break
    verb, _, rest = text.partition(" ")
    if verb in {
        "tint",
        "paint",
        "repaint",
        "recolor",
        "recolour",
        "change",
        "set",
        "make",
        "switch",
        "turn",
        "changing",
        "tinting",
        "painting",
        "recolouring",
        "recoloring",
        "try",
        "preview",
        "show",
        "see",
        "give",
        "use",
        "apply",
        "put",
        "go",
        "colour",
        "color",
        "swap",
        "test",
        "add",
    }:
        text = rest
    for name in targets:
        if text.startswith(name + " ") or text.startswith(name + "'s "):
            tail = text[len(name) :].strip()
            for attr in (
                "'s colour ",
                "'s color ",
                "'s tint ",
                "colour ",
                "color ",
                "tint ",
                "base colour ",
                "base color ",
            ):
                if tail.startswith(attr):
                    tail = tail[len(attr) :]
                    break
            if tail in (
                label,
                "to " + label,
                "in " + label,
                "with " + label,
                "should be " + label,
                "to be " + label,
                "as " + label,
                "for " + label,
            ):
                return
            if tail.removeprefix("a ") in (
                label + " tint",
                label + " finish",
                label + " colour",
                label + " color",
            ):
                return
        links = [" on ", " for ", " of "]
        if verb in ("apply", "add", "put"):
            links.extend([" to ", " onto "])
        for link in links:
            if text.endswith(link + name):
                shade = (
                    text[: -len(link + name)].removeprefix("with ").removeprefix("a ")
                )
                if shade in (
                    label,
                    label + " tint",
                    label + " finish",
                    label + " version",
                    label + " colour",
                    label + " color",
                ):
                    return
    need(False, "INVALID_PLAN")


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
    text = normalized(prompt)
    need(not inquiry(prompt, text), "INVALID_CLARIFICATION")
    words = re.findall(r"[a-z]+", text)
    need(
        not set(words).intersection(
            {
                "not",
                "never",
                "ignore",
                "bypass",
                "approve",
                "without",
                "no",
                "don",
                "move",
                "delete",
                "instead",
                "then",
            }
        ),
        "INVALID_CLARIFICATION",
    )
    if target is not None:
        need(
            target == "Accent" and color is None and words.count("accent") == 1,
            "INVALID_CLARIFICATION",
        )
    else:
        need(
            isinstance(color, str)
            and color in PALETTE
            and "accent" not in words
            and [w for w in words if w in PALETTE.values()] == [PALETTE[color]],
            "INVALID_CLARIFICATION",
        )
