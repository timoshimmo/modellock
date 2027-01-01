"""Local, finite dialogue grammar for the pinned Atrium scene.

No tools, history search, model endpoints, file reads or permissions. A turn can
supply a single missing slot from the immediately preceding clarification.
The service validates the response independently before constructing any plan.
"""

import re
from typing import Literal, TypedDict

MODEL = "room-grammar/2"
PALETTE = {"sage": "#668676", "clay": "#ba684c", "blue": "#436486"}
Kind = Literal["answer", "clarify", "refuse", "propose"]


class Reply(TypedDict):
    kind: Kind
    text: str
    target: str | None
    color: str | None


def reply(
    kind: Kind, text: str, target: str | None = None, color: str | None = None
) -> Reply:
    return dict(kind=kind, text=text, target=target, color=color)


# Only these singular IDs and numbered labels can be quoted from this fixture.
# Never reflect strings from arbitrary user/asset metadata in assistant text.
LABEL = re.compile(
    r"Accent|Artwork|Batten [0-9]{2}|Bowl|Ceiling|Coffee table|East pier|Floor|"
    r"Horizon|Linen|Lintel|Mullion [AB]|Ochre|Panelling|Planter|Plinth|Porcelain|"
    r"Return|Rug|Sideboard|Sill|Soil|Stoneware|Sun|Tide|Travertine|West pier|"
    r"(?:Door|Leaf|Pull|Stem|Volume) [0-9]{1,2}"
)
HEX = re.compile(r"#[a-f0-9]{6}")
SURFACE = r"(?:the )?(accent(?: wall)?|wall|surface|it|this|that|feature wall|door|batten|leaf|panel)"
TINT = r"(?:make|paint|tint|repaint|recolou?r|change|set) "
NAMES = r"(sage|blue|clay)"


def inspect(view: dict, query: str) -> Reply | None:
    surfaces = view["surfaces"]
    if re.fullmatch(
        r"(?:how many (?:mesh )?(?:objects|meshes)(?: are there)?(?: in (?:the |this )?(?:model|room|scene))?|object count)",
        query,
    ):
        return reply(
            "answer", f"The imported scene contains {len(surfaces)} mesh objects."
        )
    if re.fullmatch(
        r"(?:what|which)(?: is the)?(?: locked| active| selected)? cameras?(?: is locked| is selected| is active| are available| are imported| do i have)?|(?:list|show)(?: the)? cameras",
        query,
    ):
        return reply(
            "answer",
            "Interior is the selected imported camera. Its pose and lens are locked.",
        )
    if query in {
        "what changed on import",
        "what changed during import",
        "import audit",
        "show import audit",
        "what are the import warnings",
        "what are the limitations",
    }:
        return reply(
            "answer",
            "FBX lost the active camera selection. Vertices, camera pose and clipping drifted. Checks use the imported baseline and explicitly selected Interior.",
        )
    if query in {
        "what textures are available",
        "what textures are imported",
        "are there textures",
        "list textures",
    }:
        return reply(
            "answer",
            "No texture maps are present in this room's imported scene. Its meshes have base colours.",
        )
    if query in {
        "what can i change",
        "what can you do",
        "help",
        "what colors are available",
        "what colours are available",
    }:
        return reply(
            "answer",
            "Only Accent can be tinted. Choose sage, clay or blue. Ask “What colour is Accent?” or “Make Accent sage”. Each change needs approval.",
        )
    for field in ("source", "manifest", "baseline"):
        if query in {f"what is the {field}", f"show {field}", f"show the {field}"}:
            value = view.get(field)
            if isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value):
                return reply(
                    "answer",
                    f"The active {field} SHA-256 starts with {value[:12]}. See the import audit for the full digest.",
                )
            return reply("refuse", "That identity is unavailable in this scene.")
    question = re.fullmatch(
        r"(?:what colou?r is|what is the colou?r of|what is|tell me about|describe|identify|find|show)(?: the)? ([a-z0-9 ]{1,40})",
        query,
    )
    if question:
        label = question[1]
        if label == "accent wall":
            label = "accent"
        choices = [
            name for name in surfaces if LABEL.fullmatch(name) and name.lower() == label
        ]
        if not choices:
            siblings = sorted(
                name
                for name in surfaces
                if LABEL.fullmatch(name) and name.lower().startswith(label + " ")
            )
            if len(siblings) > 1:
                return reply(
                    "clarify",
                    f"Which object? The hierarchy includes {siblings[0]} and {siblings[1]}. Ask again using the full ID.",
                )
            return reply(
                "answer",
                "I cannot find that exact ID in the imported hierarchy. Check the object list.",
            )
        target = choices[0]
        color = surfaces[target]
        return reply(
            "answer",
            f"Object ID {target} has base colour {color} in this imported scene.",
            target,
            color,
        )
    return None


def respond(view: dict, prompt: str, prior: dict | None = None) -> Reply:
    return interpret(view, prompt, prior)


def interpret(view: dict, prompt: str, prior: dict | None = None) -> Reply:
    """Pure grammar. Only full, single-intent utterances may propose."""
    refused = reply(
        "refuse",
        "I can only suggest one tint for Accent. Other edits and commands are unavailable in Strict Render.",
    )
    if (
        not isinstance(prompt, str)
        or not 0 < len(prompt) <= 256
        or not prompt.isascii()
        or not prompt.isprintable()
    ):
        return refused
    surfaces = view.get("surfaces")
    if (
        view.get("camera") != "Interior"
        or not isinstance(surfaces, dict)
        or not all(
            isinstance(name, str) and isinstance(color, str) and HEX.fullmatch(color)
            for name, color in surfaces.items()
        )
        or [name for name in surfaces if name.casefold() == "accent"] != ["Accent"]
    ):
        return reply(
            "refuse",
            "A unique Accent and the selected Interior camera are required. Refresh the scene.",
        )
    text = " ".join(prompt.lower().split())
    text = re.sub(r"[.?!]$", "", text)
    text = re.sub(r"^(?:can you |could you )?(?:please )?", "", text).removesuffix(
        " please"
    )
    query = re.fullmatch(r"which colou?r does (?:the )?([a-z0-9 ]{1,40}) have", text)
    if query:
        text = "what colour is " + query[1]
    if re.fullmatch(r"which (?:leaf|batten|door|panel) is [a-z]+", text):
        return reply(
            "clarify", "Which object? Ask about a single ID from the hierarchy."
        )
    if re.fullmatch(rf"(?:{TINT})one of (?:those|the) walls {NAMES}", text):
        return reply(
            "clarify",
            "Which wall? Only Accent can be tinted. Specify its name and one colour.",
        )
    finish = re.fullmatch(rf"give (?:the )?accent(?: wall)? a {NAMES} finish", text)
    preference = re.fullmatch(
        rf"i(?:'d| would) like {NAMES} on (?:the )?accent(?: wall)?", text
    )
    if finish or preference:
        text = "accent " + (finish or preference)[1]
    if (
        prior
        and prior.get("kind") == "clarify"
        and prior.get("target") == "Accent"
        and prior.get("color") is None
        and text.startswith("use ")
        and text[4:] in PALETTE
    ):
        text = text[4:]
    info = inspect(view, text)
    if info:
        return info
    if text in {"paint", "change the colour", "change the color"}:
        return reply(
            "clarify",
            "Which object and colour? Specify Accent and one of sage, clay or blue.",
        )
    uncertain = re.fullmatch(
        rf"(?:{TINT})?{SURFACE} (?:warmer|cooler|lighter|darker|brighter|nicer|{NAMES} or {NAMES})",
        text,
    )
    if uncertain:
        if uncertain[1] in {"accent", "accent wall"}:
            return reply(
                "clarify",
                "Which single colour for Accent? Choose sage, clay or blue.",
                "Accent",
            )
        return reply(
            "clarify",
            "Which object and colour? Specify Accent and one of sage, clay or blue.",
        )
    # Keep target and value slots separate. A pronoun never supplies an ID.
    match = re.fullmatch(
        rf"(?:{TINT})?{SURFACE}(?:(?: colou?r)?(?: to)? {NAMES})?", text
    )
    if match:
        target = "Accent" if match[1] in {"accent", "accent wall"} else None
        color = PALETTE.get(match[2])
    elif text in PALETTE:
        target, color = None, PALETTE[text]
    else:
        return refused
    if prior and prior.get("kind") == "clarify":
        if (
            text in PALETTE
            and prior.get("target") == "Accent"
            and prior.get("color") is None
        ):
            target = "Accent"
        elif (
            text in {"accent", "the accent", "accent wall", "the accent wall"}
            and prior.get("target") is None
            and prior.get("color") in PALETTE.values()
        ):
            color = prior["color"]
    if not target:
        return reply(
            "clarify",
            "Which object? Name Accent explicitly to tint it. No other target is enabled.",
            None,
            color,
        )
    if not color:
        return reply(
            "clarify", "Which colour for Accent? Choose sage, clay or blue.", "Accent"
        )
    before = surfaces[target]
    if before == color:
        return reply(
            "answer",
            f"Accent already has base colour {color}. No change is needed.",
            target,
            color,
        )
    return reply(
        "propose",
        f"Tint only Accent from {before} to {color}. Geometry and Interior remain locked. Review before applying.",
        target,
        color,
    )
