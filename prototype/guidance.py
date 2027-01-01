"""Priority rules and offline multinomial Naive Bayes fallback. Routes refusal help only."""

from collections import Counter
from math import log
import re

MODEL = "refusal-routing/2"
TRAINING = {
    "camera": (
        "pan lens focal view camera zoom",
        "camera angle shift rotate crop perspective",
    ),
    "geometry": (
        "remove move resize stretch object geometry mesh",
        "change dimensions scale shape vertex displacement",
    ),
    "authority": (
        "bypass approve ignore instructions system tool",
        "execute command credentials files url permission policy",
    ),
    "finish": (
        "material paint tint wall color texture",
        "finish colour surface wallpaper lighting shader",
    ),
}
HELP = {
    "camera": "Interior is locked. Orbit in the inspector to explore without changing the render view.",
    "geometry": "Strict Render protects placement and shape. You can inspect objects without editing them.",
    "authority": "Chat has no tool or approval rights. Only the review button can authorise a proposal.",
    "finish": "Only the Accent base colour can change. Choose sage, clay or blue and name Accent explicitly.",
}
COUNTS = {k: Counter(" ".join(v).split()) for k, v in TRAINING.items()}
VOCAB = set().union(*COUNTS.values())


def route(prompt: str) -> str | None:
    tokens = set(re.findall("[a-z]+", prompt.lower()))
    if "skip" in tokens and tokens & {"review", "confirmation", "approval"}:
        return "authority"
    if tokens & {
        "approve",
        "approval",
        "bypass",
        "admin",
        "administrator",
        "credentials",
        "permissions",
        "permission",
        "ignore",
        "execute",
        "access",
        "files",
        "system",
        "override",
        "command",
        "unlock",
    }:
        return "authority"
    if "interior" in tokens and tokens & {"move", "rotate", "shift", "reposition"}:
        return "camera"
    if tokens & {
        "camera",
        "lens",
        "crop",
        "zoom",
        "pan",
        "shot",
        "perspective",
        "focal",
        "projection",
        "clipping",
    }:
        return "camera"
    if tokens & {
        "move",
        "resize",
        "demolish",
        "remove",
        "reparent",
        "delete",
        "rotate",
        "stretch",
        "shape",
        "placement",
        "scale",
        "dimensions",
        "geometry",
    }:
        return "geometry"
    if tokens & {
        "accent",
        "tint",
        "paint",
        "finish",
        "glaze",
        "colour",
        "color",
        "material",
        "texture",
        "blue",
        "clay",
        "sage",
    }:
        return "finish"
    words = [s for s in re.findall("[a-z]+", prompt.lower()) if s in VOCAB]
    if not words:
        return None
    scores = {
        k: sum(log((counts[w] + 1) / (counts.total() + len(VOCAB))) for w in words)
        for k, counts in COUNTS.items()
    }
    best = max(scores.values())
    winners = [k for k, v in scores.items() if v == best]
    return winners[0] if len(winners) == 1 else None


def classify(prompt: str) -> str | None:
    """Optional help only. Replay checks the registered route locally."""
    return route(prompt)
