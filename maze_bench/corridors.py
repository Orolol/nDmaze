"""Geometry-derived traversals, including reversible twist events."""

from dataclasses import dataclass
from enum import StrEnum

from .geometry import (AXES, Z, Orientation, Pose, Primitive, Rotation, Vec3,
                       compact, integrate, neg, scale, sub)


class OrientationMode(StrEnum):
    FULL_24 = "full-24"
    GLOBAL_UP = "global-up"
    PLANAR = "planar"


@dataclass(frozen=True)
class Twist:
    """At cells[segment + 1], around cells[segment + 1] - cells[segment].

    Positive means clockwise looking forward. In reverse, apply the same local
    sign BEFORE moving along that segment, reversing the order of co-located events.
    """

    segment: int
    sign: int

    def __post_init__(self) -> None:
        if type(self.segment) is not int or self.segment < 0:
            raise ValueError("Twist segment must be a nonnegative integer")
        if type(self.sign) is not int or self.sign not in (-1, 1):
            raise ValueError("Twist sign must be -1 or +1")


@dataclass(frozen=True)
class Corridor:
    cells: tuple[Vec3, ...]
    twists: tuple[Twist, ...] = ()

    def __post_init__(self) -> None:
        if len(self.cells) < 2 or len(set(self.cells)) != len(self.cells):
            raise ValueError("A corridor needs at least two distinct cells and no self-intersections")
        if any(len(cell) != 3 or any(type(n) is not int for n in cell) for cell in self.cells):
            raise ValueError("Corridor cells must be integer triples")
        if any(sub(b, a) not in AXES for a, b in zip(self.cells, self.cells[1:])):
            raise ValueError("Consecutive cells must be lattice neighbors")
        if any(twist.segment >= self.length for twist in self.twists):
            raise ValueError("Twist outside corridor")

    @property
    def length(self) -> int:
        """Number of unit moves, excluding the source cell."""
        return len(self.cells) - 1

    def exit_direction(self, reverse: bool = False) -> Vec3:
        return sub(self.cells[-2], self.cells[-1]) if reverse else sub(self.cells[1], self.cells[0])


@dataclass(frozen=True)
class Traversal:
    pose: Pose
    departure: tuple[Primitive, ...]
    passage: tuple[Primitive, ...]

    @property
    def primitives(self) -> tuple[Primitive, ...]:
        return self.departure + self.passage


def face(orientation: Orientation, direction: Vec3,
         mode: OrientationMode) -> tuple[Orientation, tuple[Primitive, ...]]:
    """Deterministic no-roll turn, followed by explicit Global-up corrections."""
    mode = OrientationMode(mode)
    turns = {
        "forward": (), "back": (Rotation.YAW_RIGHT, Rotation.YAW_RIGHT),
        "left": (Rotation.YAW_LEFT,), "right": (Rotation.YAW_RIGHT,),
        "up": (Rotation.PITCH_UP,), "down": (Rotation.PITCH_DOWN,),
    }[orientation.local_name(direction)]
    previous = orientation
    result = [Primitive(turn) for turn in turns]
    for turn in turns:
        orientation = orientation.rotate(turn)
    if mode == OrientationMode.GLOBAL_UP:
        if direction[2] == 0:
            desired_up = Z
        else:
            # For a vertical frame, the last horizontal direction is encoded in up.
            previous_horizontal = (previous.forward if previous.forward[2] == 0
                                   else scale(-previous.forward[2], previous.up))
            desired_up = scale(-direction[2], previous_horizontal)
        candidates = ((), (Rotation.ROLL_CW,), (Rotation.ROLL_CCW,),
                      (Rotation.ROLL_CW, Rotation.ROLL_CW))
        for correction in candidates:
            corrected = orientation
            for turn in correction:
                corrected = corrected.rotate(turn)
            if corrected.up == desired_up:
                result.extend(Primitive(turn) for turn in correction)
                orientation = corrected
                break
        else:
            raise ValueError("Cannot stabilize Global-up frame")
    return orientation, tuple(result)


def traverse(corridor: Corridor, pose: Pose, *, reverse: bool = False,
             mode: OrientationMode = OrientationMode.FULL_24) -> Traversal:
    mode = OrientationMode(mode)
    start = corridor.cells[-1] if reverse else corridor.cells[0]
    if pose.position != start:
        raise ValueError("Pose is not at corridor entrance")
    if mode == OrientationMode.PLANAR:
        if any(cell[2] != 0 for cell in corridor.cells) or corridor.twists:
            raise ValueError("Planar corridors must lie in Z=0 and have no twists")
        if pose.orientation.up != Z:
            raise ValueError("Planar orientation must have global up")

    orientation, departure = face(pose.orientation, corridor.exit_direction(reverse), mode)
    passage: list[Primitive] = []
    indices = range(corridor.length - 1, -1, -1) if reverse else range(corridor.length)
    for segment in indices:
        direction = sub(corridor.cells[segment + 1], corridor.cells[segment])
        if reverse:
            direction = neg(direction)
        orientation, turns = face(orientation, direction, mode)
        passage.extend(turns)
        twists = [twist for twist in corridor.twists if twist.segment == segment]
        if reverse:
            twists.reverse()
        rotations = ([Primitive(Rotation.ROLL_CW if twist.sign == 1 else Rotation.ROLL_CCW)
                      for twist in twists] if mode == OrientationMode.FULL_24 else [])
        events = rotations + [Primitive("forward", 1)] if reverse else [Primitive("forward", 1)] + rotations
        passage.extend(events)
        for primitive in rotations:
            orientation = orientation.rotate(Rotation(primitive.kind))

    passage_tuple = compact(passage)
    arrival = integrate(pose, departure + passage_tuple)
    target = corridor.cells[0] if reverse else corridor.cells[-1]
    if arrival.position != target or arrival.orientation != orientation:
        raise AssertionError("Geometry and derived odometry disagree")
    return Traversal(arrival, departure, passage_tuple)
