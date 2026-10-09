"""Versioned, exact controlled English with a strict inverse parser."""

import re

from .geometry import Primitive, Rotation
from .ndgeometry import AXIS_NAMES, NdPrimitive, Turn, axis_name

RENDERER_VERSION = "exact-en-v1"
# Uniform rotation language for any dimension, shared by the dimension probes
# and the four-dimensional maze: "sending your A toward your B".
ND_RENDERER_VERSION = "exact-en-nd-v1"
# Qualitative odometry: exact rotations, distances as announced categories.
QUALITATIVE_RENDERER_VERSION = "qualitative-en-v1"
QUALITATIVE_ND_RENDERER_VERSION = "qualitative-en-nd-v1"


def distance_text(units: int, qualitative: bool = False) -> str:
    if not qualitative:
        return f"You travel forward for {units} {'unit' if units == 1 else 'units'}."
    category = "a short distance" if units <= 2 else "some distance" if units <= 4 else "a long distance"
    return f"You travel forward {category}."
ROTATION_TEXT = {
    Rotation.YAW_LEFT: "You turn left by a quarter-turn.",
    Rotation.YAW_RIGHT: "You turn right by a quarter-turn.",
    Rotation.PITCH_UP: "You pitch upward by a quarter-turn.",
    Rotation.PITCH_DOWN: "You pitch downward by a quarter-turn.",
    Rotation.ROLL_CW: "You roll clockwise around your forward direction by a quarter-turn.",
    Rotation.ROLL_CCW: "You roll counter-clockwise around your forward direction by a quarter-turn.",
}
TEXT_ROTATION = {text: rotation for rotation, text in ROTATION_TEXT.items()}


def render(primitives: tuple[Primitive, ...], qualitative: bool = False) -> str:
    return "\n".join(
        (distance_text(primitive.units, qualitative)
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


def nd_render(primitives: tuple[NdPrimitive, ...], qualitative: bool = False) -> str:
    lines = []
    for primitive in primitives:
        if primitive.kind == "forward":
            lines.append(distance_text(primitive.units, qualitative))
        else:
            turn = primitive.turn
            lines.append(f"You rotate by a quarter-turn, sending your {axis_name(turn.source)} "
                         f"toward your {axis_name(turn.target)}.")
    return "\n".join(lines)


def nd_parse(text: str) -> tuple[NdPrimitive, ...]:
    if not text:
        return ()
    result: list[NdPrimitive] = []
    names = {name: index for index, name in enumerate(AXIS_NAMES)}
    for line in text.split("\n"):
        turn = re.fullmatch(r"You rotate by a quarter-turn, sending your ([a-z]+) toward your ([a-z]+)\.", line)
        if turn:
            if turn[1] not in names or turn[2] not in names:
                raise ValueError(f"Unknown axis name: {line!r}")
            result.append(NdPrimitive(Turn(names[turn[1]], names[turn[2]]).kind))
            continue
        match = re.fullmatch(r"You travel forward for ([1-9][0-9]*) (unit|units)\.", line)
        if not match:
            raise ValueError(f"Not canonical exact odometry: {line!r}")
        units = int(match[1])
        if match[2] != ("unit" if units == 1 else "units"):
            raise ValueError("Noncanonical distance agreement")
        result.append(NdPrimitive("forward", units))
    return tuple(result)
