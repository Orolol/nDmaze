"""Versioned, exact controlled English with a strict inverse parser."""

import re

from .geometry import Primitive, Rotation

RENDERER_VERSION = "exact-en-v1"
ROTATION_TEXT = {
    Rotation.YAW_LEFT: "You turn left by a quarter-turn.",
    Rotation.YAW_RIGHT: "You turn right by a quarter-turn.",
    Rotation.PITCH_UP: "You pitch upward by a quarter-turn.",
    Rotation.PITCH_DOWN: "You pitch downward by a quarter-turn.",
    Rotation.ROLL_CW: "You roll clockwise around your forward direction by a quarter-turn.",
    Rotation.ROLL_CCW: "You roll counter-clockwise around your forward direction by a quarter-turn.",
}
TEXT_ROTATION = {text: rotation for rotation, text in ROTATION_TEXT.items()}


def render(primitives: tuple[Primitive, ...]) -> str:
    return "\n".join(
        (f"You travel forward for {primitive.units} {'unit' if primitive.units == 1 else 'units'}."
         if primitive.kind == "forward" else ROTATION_TEXT[Rotation(primitive.kind)])
        for primitive in primitives
    )


def parse(text: str) -> tuple[Primitive, ...]:
    if not text:
        return ()
    result: list[Primitive] = []
    for line in text.split("\n"):
        if line in TEXT_ROTATION:
            result.append(Primitive(TEXT_ROTATION[line]))
            continue
        match = re.fullmatch(r"You travel forward for ([1-9][0-9]*) (unit|units)\.", line)
        if not match:
            raise ValueError(f"Not canonical exact odometry: {line!r}")
        units = int(match[1])
        if match[2] != ("unit" if units == 1 else "units"):
            raise ValueError("Noncanonical distance agreement")
        result.append(Primitive("forward", units))
    return tuple(result)
