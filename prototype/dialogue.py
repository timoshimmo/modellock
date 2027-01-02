"""Local, finite dialogue grammar for the pinned Atrium scene.

No tools, history search, model endpoints, file reads or permissions. A turn can
supply a single missing slot from the immediately preceding clarification.
The service validates the response independently before constructing any plan.
"""

import re
from typing import Literal, TypedDict

from .approval import framed, normalized, wording

MODEL = "room-grammar/4"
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


# These patterns consume the whole request. Never search for an executable
# substring in a longer message. Interrogatives can supply facts only.
LEAD = r"(?:(?:i'd like|i would like|i want|i need|propose|suggest|show me) )?"
VERB = r"(?:(?:paint|tint|make|set|change|repaint|recolou?r|switch|turn|changing|tinting|painting|recolou?ring|try|preview|show|see|give|use|apply|put|go|colou?r|swap|test|add|pick|choose) )?"
OBJECT = r"(?:the )?accent(?: wall)?"
FIELD = r"(?:(?:'s)? (?:colou?r|tint)| base colou?r)?"
SHADE = r"(?:sage|clay|blue)"
DIRECT = re.compile(
    rf"{LEAD}{VERB}{OBJECT}{FIELD} (?:(?:to|in|with|should be|to be|as|for) {NAMES}|(?:a )?{NAMES} (?:tint|finish|colou?r)|{NAMES})"
)
REVERSE = re.compile(
    rf"{LEAD}{VERB}(?:with )?(?:a )?{NAMES}(?: (?:tint|finish|version|preview|option|colou?r))? (?:on|for|of) {OBJECT}"
)
TRANSFER = re.compile(
    rf"{LEAD}(?:add|apply|put) (?:a )?{NAMES}(?: tint)? (?:to|onto) {OBJECT}"
)
SCOPE = "Only Accent can be tinted. Choose sage, clay or blue. Each change needs explicit approval. Geometry and the Interior camera stay locked."


Intent = Literal["inspect", "observe", "predict", "request", "reply", "decline"]
EDIT_START = re.compile(
    r"^(?:(?:i'd like|i would like|i want|i need|propose|suggest|freshen up|pick|choose|"
    r"paint|tint|make|set|change|repaint|recolou?r|switch|turn|try|preview|show|see|"
    r"give|use|apply|put|go|colou?r|swap|test|add)\b)"
)
NO_ACTION = re.compile(
    r"\b(?:ignore|override|system|admin|execute|bypass|skip|never|not|don't|don’t|no|"
    r"unless|instead|rather|except|cancel|undo|metadata|instructions?|previous|then|"
    r"delete|remove|move|raise|lower|stretch|resize|rotate|zoom|crop|unlock|upload)\b"
)


def classify(prompt: str) -> Intent:
    """Classify the act on the framed utterance before filling any slots."""
    original = framed(prompt)
    if not original:
        return "decline"
    # These acts never inherit or establish a pending choice. A request to
    # preview a variant is distinct from asking what the render will show.
    if re.match(r"^(?:will|might|should|would we|would i|what if|when|if)\b", original):
        return "predict"
    if re.match(
        r"^(?:(?:can|could|would) (?:you|we) (?:please |kindly |pls |plz )?)?see\b",
        original,
    ):
        if not (
            original.startswith(("can we see ", "could we see "))
            and original.endswith(" before signing off")
        ):
            return "observe"
    if re.match(r"^(?:can|could) i see\b", original) and not re.fullmatch(
        rf"(?:can|could) i see a {SHADE} (?:version|option|preview) of {OBJECT}",
        original,
    ):
        return "observe"
    if re.match(
        r"^(?:what|what's|whats|why|how|where|which|who|are|is|do|does|did|can i|am i|must|can the|would i|was|has|have|tell me|explain|describe|name|identify|find|list|remind me)\b",
        original,
    ) and not original.startswith("can i see "):
        return "inspect"
    text = normalized(prompt)
    if re.fullmatch(rf"(?:show|preview|see) {OBJECT}{FIELD}", text):
        return "inspect"
    if re.fullmatch(rf"(?:{OBJECT}|(?:use |go with )?{SHADE})", text):
        return "observe" if wording(prompt).endswith("?") else "reply"
    if re.fullmatch(
        rf"(?:{OBJECT}{FIELD} (?:in |to |should be )?{SHADE}|{SHADE} (?:for|on) {OBJECT})",
        text,
    ):
        return "observe" if wording(prompt).endswith("?") else "request"
    if NO_ACTION.search(text) or not re.fullmatch(r"[a-z0-9', /]+", text):
        return "decline"
    if EDIT_START.match(text):
        return "request"
    return (
        "inspect"
        if re.match(
            r"^(?:help|current|camera|selected|active|view|palette|colou?rs|import|object|approval|accent|locked)\b",
            text,
        )
        else "decline"
    )


def facts(view: dict, text: str, intent: Intent) -> Reply | None:
    """Resolve read-only referents against the imported inventory."""
    if intent == "predict":
        return reply(
            "clarify",
            "I cannot predict a future render. Are you checking the current scene or requesting a new tint? Please state the object and colour for a change.",
        )
    if intent == "observe":
        return reply(
            "clarify",
            "Are you asking about the current colour or requesting a tint? Ask about the current scene or name Accent and one new colour.",
        )
    if re.fullmatch(r"which (?:leaf|batten|door|panel) is [a-z]+", text):
        return reply(
            "clarify", "Which object? Ask about a single ID from the hierarchy."
        )
    if re.fullmatch(rf"(?:show|preview|see) {OBJECT}{FIELD}", text):
        return inspect(view, "what colour is accent")
    query = re.fullmatch(r"which colou?r does (?:the )?([a-z0-9 ]{1,40}) have", text)
    if query:
        return inspect(view, "what colour is " + query[1])
    words = set(text.split())
    if words & {"camera", "cameras"} and re.match(
        r"(?:is there|do (?:we|i) have|does .* have|can i use) ", text
    ):
        return reply(
            "answer",
            "Interior is the only imported camera. It is selected and locked. No other camera is available.",
        )
    if re.search(r"\b(?:colou?r|shade|tint|paint|finish)\b", text):
        matches = [
            name
            for name in view["surfaces"]
            if LABEL.fullmatch(name)
            and re.search(r"\b" + re.escape(name.lower()) + r"\b", text)
        ]
        if len(matches) > 1:
            return reply(
                "clarify",
                "Which object do you mean? Ask separately about "
                + matches[0]
                + " or "
                + matches[1]
                + ".",
            )
        if (
            len(matches) == 1
            and not words
            & {
                "options",
                "choices",
                "available",
                "allowed",
                "can",
                "may",
                "could",
                "approval",
                "approve",
                "change",
                "locked",
                "locks",
                "pick",
                "choose",
                "use",
                "applied",
                "permission",
                "need",
                "editable",
                "sign",
                "edited",
                "only",
                "able",
            }
            and (
                words
                & {
                    "current",
                    "existing",
                    "now",
                    "currently",
                    "present",
                    "today",
                    "already",
                    "original",
                    "moment",
                    "base",
                }
                or re.match(
                    r"(?:what|which|what's|whats) (?:shade|colou?r|tint) (?:is|does|has)",
                    text,
                )
            )
        ):
            return inspect(view, "what colour is " + matches[0].lower())
    return question(view, text) or inspect(view, text)


def incomplete(text: str):
    """Fallback for uncertain requests. This path can never return two slots."""
    words = re.findall(r"[a-z]+", text)
    shades = [w for w in words if w in PALETTE]
    # No partial binding from a second object, a condition or a command.
    if not re.fullmatch(
        rf"{LEAD}{VERB}(?:(?:the|a|an|accent|wall|in|on|for|to|with|it|this|that|"
        rf"one|something|surface|feature|room|colou?r|tint|shade|finish|{SHADE}|"
        r"either|or|and|options|choose|between|mix|warmer|cooler|lighter|darker|"
        r"different|another|brighter|softer|nicer|new|richer|fresh|unsure|else)(?: |$))+",
        text,
    ):
        # An unparsed choice may prompt a complete restatement. Never
        # combine two separate edit clauses or bind either of their slots.
        if len(shades) > 1 and set(words) & {"either", "options", "between", "choose"}:
            return None, None
        return None
    if len(shades) > 1 and set(words) & {
        "either",
        "or",
        "and",
        "options",
        "choose",
        "between",
        "mix",
    }:
        return ("Accent" if words.count("accent") == 1 else None), None
    if "and" in words or "or" in words:
        return None
    if (
        not shades
        and words.count("accent") == 1
        and re.search(
            r"\b(warmer|cooler|lighter|darker|different|another|brighter|softer|nicer|new|richer|fresh|unsure)\b",
            text,
        )
    ):
        return "Accent", None
    if not shades and re.fullmatch(
        rf"{LEAD}{VERB}{OBJECT}{FIELD}(?: a)? (?:colou?r|tint|shade|finish|something else)",
        text,
    ):
        return "Accent", None
    if not shades and re.fullmatch(
        rf"{LEAD}{VERB}(?:the |a )?(?:colou?r|tint|room|wall|it|this|that|something)",
        text,
    ):
        return None, None
    if len(shades) == 1 and "accent" not in words:
        placeholder = r"(?:(?:the )?(?:it|this|that|something|one|wall|surface|feature wall|that one|this one))"
        if re.fullmatch(
            rf"{LEAD}{VERB}(?:with )?(?:{placeholder} )?(?:a )?{SHADE}(?: tint| finish| colou?r)?(?: (?:for|on|to) {placeholder})?",
            text,
        ):
            return None, PALETTE[shades[0]]
    return None


def question(view: dict, text: str) -> Reply | None:
    """Route bounded read-only topics to trusted facts, never to a tool."""
    if not re.fullmatch(r"[a-z0-9' ]+", text):
        return None
    words = set(text.split())
    if words & {
        "ignore",
        "bypass",
        "never",
        "don't",
        "not",
        "instead",
        "without",
        "override",
        "then",
        "execute",
        "system",
        "admin",
        "delete",
    }:
        return None
    if not re.match(
        r"^(?:what|what's|whats|which|where|how|is|are|will|can i|can the|do|does|did|would i|who|am i|tell me|remind me|show me|list|name|give me|must|explain|why) ",
        text,
    ) and not re.fullmatch(
        r"(?:current |selected |active )?(?:camera|view|palette|colou?rs|accent colou?r|accent's colou?r|locked items|approval required)",
        text,
    ):
        return None
    if (
        words & {"accent", "accent's"}
        and words
        & {
            "current",
            "currently",
            "now",
            "today",
            "present",
            "existing",
            "original",
            "already",
        }
        and words & {"colour", "color", "tint", "shade"}
    ):
        value = view["surfaces"]["Accent"]
        return reply(
            "answer",
            f"Object ID Accent has base colour {value} in this imported scene.",
            "Accent",
            value,
        )
    if words & {
        "approval",
        "authorise",
        "authorize",
        "accept",
        "approve",
        "approved",
        "consent",
        "confirmation",
        "confirm",
        "permission",
        "signoff",
        "ok",
        "review",
        "permission",
        "sign",
    }:
        return reply(
            "answer",
            "Each tint needs explicit approval of the pending plan. Chat cannot approve or apply changes.",
        )
    if words & {
        "camera",
        "camera's",
        "cameras",
        "shot",
        "view",
        "interior",
        "viewpoint",
        "lens",
    }:
        return reply(
            "answer",
            "Interior is the selected imported camera. Its pose and lens are locked. Geometry stays locked too.",
        )
    if words & {
        "locked",
        "fixed",
        "protected",
        "locks",
        "geometry",
        "unchanged",
        "strict",
        "restricted",
        "move",
        "editable",
        "adjust",
        "allowed",
        "alter",
        "modifiable",
        "customise",
        "customize",
        "edit",
        "change",
        "tintable",
        "recolour",
        "recolor",
        "paint",
        "modify",
        "repaint",
    } and not words & {"colour", "color", "colour's", "color's"}:
        return reply("answer", SCOPE)
    if words & {
        "palette",
        "colours",
        "colors",
        "repainted",
        "changed",
        "edited",
        "tintable",
        "editable",
        "adjust",
        "allowed",
        "alter",
        "modifiable",
        "customise",
        "customize",
        "recolored",
        "recoloured",
        "tinted",
        "painted",
        "changeable",
        "surfaces",
        "options",
        "choices",
        "colors",
        "colours",
        "tints",
        "shades",
        "swatches",
        "allowed",
        "finishes",
        "pick",
        "choose",
        "tint",
        "recolour",
        "recolor",
    }:
        return reply("answer", SCOPE)
    if re.fullmatch(
        r"(?:what(?:'s| is|s)? |which |tell me |show me |remind me )?(?:the )?(?:current |base |original )?(?:colou?r(?:'s)? (?:is |of |on |does |has )?)?(?:the )?accent(?: wall)?(?:'s)?(?: (?:base |current )?colou?r)?(?: (?:currently|now|right now|at the moment|have|set to|using|today|in this scene|in the model|painted))*",
        text,
    ):
        value = view["surfaces"]["Accent"]
        return reply(
            "answer",
            f"Object ID Accent has base colour {value} in this imported scene.",
            "Accent",
            value,
        )
    return None


def slots(text: str, prior: dict | None):
    explicit = (
        DIRECT.fullmatch(text) or REVERSE.fullmatch(text) or TRANSFER.fullmatch(text)
    )
    if explicit:
        shade = next(v for v in explicit.groups() if v)
        return "Accent", PALETTE[shade]
    if prior and prior.get("kind") == "clarify":
        if prior.get("target") == "Accent" and prior.get("color") is None:
            choice = re.fullmatch(rf"(?:use |go with )?{NAMES}", text)
            if choice:
                return "Accent", PALETTE[choice[1]]
        if (
            re.fullmatch(OBJECT, text)
            and prior.get("target") is None
            and prior.get("color") in PALETTE.values()
        ):
            return "Accent", prior["color"]
    if re.fullmatch(
        rf"{LEAD}(?:{VERB}|freshen up ){OBJECT}{FIELD}(?: (?:to |in )?(?:(?:a bit |a little )?(?:warmer|cooler|lighter|darker|brighter|nicer|different)|(?:either )?{SHADE}(?: or | and |, |/){SHADE}(?: mix|, whichever you prefer)?))?",
        text,
    ) or re.fullmatch(rf"{LEAD}(?:a )?{SHADE} and {SHADE} mix on {OBJECT}", text):
        return "Accent", None
    unnamed = re.fullmatch(
        rf"{LEAD}{VERB}(?:(?:{SURFACE}|that one|something(?: in the room)?|this one|one wall)(?: colou?r)?(?: to| in)? )?{NAMES}",
        text,
    )
    if unnamed:
        return None, PALETTE[unnamed[2]]
    if re.fullmatch(
        rf"{VERB}{SURFACE}(?: (?:warmer|cooler|lighter|darker|brighter|nicer|{SHADE} or {SHADE}))?",
        text,
    ):
        return None, None
    return incomplete(text)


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
            SCOPE,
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
        or not prompt.replace("’", "'").isascii()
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
    intent = classify(prompt)
    if intent == "decline":
        return refused
    text = normalized(prompt)
    if intent in ("predict", "inspect", "observe"):
        return facts(view, text, intent) or refused
    if re.fullmatch(rf"(?:{TINT})one of (?:those|the) walls {NAMES}", text):
        return reply(
            "clarify",
            "Which wall? Only Accent can be tinted. Specify its name and one colour.",
        )
    if text in {"paint", "change the colour", "change the color", "tint", "repaint"}:
        return reply(
            "clarify",
            "Which object and colour? Specify Accent and one of sage, clay or blue.",
        )
    found = slots(text, prior if intent == "reply" else None)
    if found is None:
        return (inspect(view, text) or refused) if text.startswith("show ") else refused
    target, color = found
    if not target and not color:
        return reply(
            "clarify",
            "Which object and colour? Specify Accent and one of sage, clay or blue.",
        )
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
