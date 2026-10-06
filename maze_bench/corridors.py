"""Geometry-derived traversals, including reversible twist events.

Three-dimensional corridors keep the original engine (`geometry.py`, roll
twists with a local sign). Corridors of dimension four use signed-permutation
frames (`ndgeometry.py`); there a twist is a world-fixed quarter-turn in a plane
orthogonal to its segment, because the space orthogonal to forward has more
than one plane.
"""

from dataclasses import dataclass
from enum import StrEnum

from .geometry import (AXES, Z, Orientation, Pose, Primitive, Rotation, Vec3,
                       compact, integrate, neg, scale, sub)
from .ndgeometry import Frame, NdPose, NdPrimitive, Turn, nd_compact, nd_integrate, signed_axes


class OrientationMode(StrEnum):
    FULL_24 = "full-24"
    GLOBAL_UP = "global-up"
    PLANAR = "planar"
    FULL_192 = "full-192"


# Orientation modes available in each world dimension; the first is the default.
DIMENSION_MODES = {3: (OrientationMode.FULL_24, OrientationMode.GLOBAL_UP, OrientationMode.PLANAR),
                   4: (OrientationMode.FULL_192,)}


def default_orientation(dimension: int) -> OrientationMode:
    if dimension not in DIMENSION_MODES:
        raise ValueError("Supported world dimensions are 3 and 4")
    return DIMENSION_MODES[dimension][0]


@dataclass(frozen=True)
class Twist:
    """At cells[segment + 1], around cells[segment + 1] - cells[segment].

    Three dimensions (no plane): positive means clockwise looking forward. In
    reverse, apply the same local sign BEFORE moving along that segment,
    reversing the order of co-located events.

    Four dimensions: `plane` = (a, b) names two world axes orthogonal to the
    segment; positive sends world +a toward world +b (+a -> +b, +b -> -a), and
    negative is the inverse. In reverse the inverse rotation applies, at the
    same place in the event order as in three dimensions.
    """

    segment: int
    sign: int
    plane: tuple[int, int] | None = None

    def __post_init__(self) -> None:
        if type(self.segment) is not int or self.segment < 0:
            raise ValueError("Twist segment must be a nonnegative integer")
        if type(self.sign) is not int or self.sign not in (-1, 1):
            raise ValueError("Twist sign must be -1 or +1")
        if self.plane is not None:
            plane = tuple(self.plane)
            object.__setattr__(self, "plane", plane)
            if (len(plane) != 2 or any(type(a) is not int or a < 0 for a in plane)
                    or plane[0] >= plane[1]):
                raise ValueError("Twist plane must be two increasing world axis indices")

    def record(self) -> dict:
        # Three-dimensional records keep their original two fields.
        result = {"segment": self.segment, "sign": self.sign}
        if self.plane is not None:
            result["plane"] = list(self.plane)
        return result


@dataclass(frozen=True)
class Corridor:
    cells: tuple[Vec3, ...]
    twists: tuple[Twist, ...] = ()

    def __post_init__(self) -> None:
        if len(self.cells) < 2 or len(set(self.cells)) != len(self.cells):
            raise ValueError("A corridor needs at least two distinct cells and no self-intersections")
        dimension = len(self.cells[0])
        if dimension not in DIMENSION_MODES:
            raise ValueError("Corridor cells must be integer triples or 4-tuples")
        if any(len(cell) != dimension or any(type(n) is not int for n in cell) for cell in self.cells):
            raise ValueError("Corridor cells must be integer triples" if dimension == 3
                             else "Corridor cells must be integer 4-tuples")
        axes = AXES if dimension == 3 else signed_axes(dimension)
        if any(sub(b, a) not in axes for a, b in zip(self.cells, self.cells[1:])):
            raise ValueError("Consecutive cells must be lattice neighbors")
        if any(twist.segment >= self.length for twist in self.twists):
            raise ValueError("Twist outside corridor")
        for twist in self.twists:
            if dimension == 3:
                if twist.plane is not None:
                    raise ValueError("Three-dimensional twists are rolls without a plane")
                continue
            if twist.plane is None or twist.plane[1] >= dimension:
                raise ValueError("Twists above three dimensions need a world plane")
            step = sub(self.cells[twist.segment + 1], self.cells[twist.segment])
            if any(step[axis] for axis in twist.plane):
                raise ValueError("A twist plane must be orthogonal to its segment")

    @property
    def dimension(self) -> int:
        return len(self.cells[0])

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


def traverse(corridor: Corridor, pose: Pose | NdPose, *, reverse: bool = False,
             mode: OrientationMode = OrientationMode.FULL_24) -> Traversal:
    mode = OrientationMode(mode)
    if corridor.dimension != 3:
        if mode not in DIMENSION_MODES[corridor.dimension]:
            raise ValueError(f"{mode.value} is not available in dimension {corridor.dimension}")
        return traverse_nd(corridor.cells, corridor.twists, pose, reverse=reverse)
    if mode == OrientationMode.FULL_192:
        raise ValueError("full-192 requires a four-dimensional world")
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


def face_nd(frame: Frame, direction: tuple[int, ...]) -> tuple[Frame, tuple[NdPrimitive, ...]]:
    """Deterministic turn toward an exit: one quarter-turn sending forward toward
    it, or two turns sending left toward forward for back (as yaw right twice)."""
    name_index = next(k for k, axis in enumerate(frame.axes) if axis in (direction, neg(direction)))
    sign = 1 if frame.axes[name_index] == direction else -1
    if name_index == 0:
        turns = () if sign > 0 else (Turn(1, 0), Turn(1, 0))
    else:
        turns = (Turn(0, name_index),) if sign > 0 else (Turn(name_index, 0),)
    for turn in turns:
        frame = frame.rotate(turn)
    return frame, tuple(NdPrimitive(turn.kind) for turn in turns)


def twist_turn(frame: Frame, plane: tuple[int, int], sign: int) -> Turn:
    """The local quarter-turn equal to the world rotation sending +a toward
    sign * (+b), for a frame whose forward is orthogonal to the plane."""
    a, b = plane
    def world(vector):
        result = list(vector)
        result[a], result[b] = -sign * vector[b], sign * vector[a]
        return tuple(result)
    image = Frame(tuple(world(axis) for axis in frame.axes))
    i = next(k for k, axis in enumerate(frame.axes) if axis[a])
    j = next(k for k, axis in enumerate(frame.axes) if axis[b])
    for turn in (Turn(i, j), Turn(j, i)):
        if frame.rotate(turn) == image:
            return turn
    raise AssertionError("A plane rotation must be one local quarter-turn")


def traverse_nd(cells: tuple[tuple[int, ...], ...], twists: tuple[Twist, ...], pose: NdPose, *,
                reverse: bool = False) -> Traversal:
    """Full-rotation traversal in any dimension, with world-plane twists.

    Kept independent of corridor validation so that the three-dimensional
    engine can be checked against it with roll twists converted to planes."""
    start = cells[-1] if reverse else cells[0]
    if pose.position != start:
        raise ValueError("Pose is not at corridor entrance")
    length = len(cells) - 1

    def step(segment):
        direction = sub(cells[segment + 1], cells[segment])
        return neg(direction) if reverse else direction

    first = length - 1 if reverse else 0
    frame, departure = face_nd(pose.frame, step(first))
    passage: list[NdPrimitive] = []
    for segment in (range(length - 1, -1, -1) if reverse else range(length)):
        frame, turns = face_nd(frame, step(segment))
        passage.extend(turns)
        local = [twist for twist in twists if twist.segment == segment]
        if reverse:
            local.reverse()
        rotations = []
        for twist in local:
            turn = twist_turn(frame, twist.plane, -twist.sign if reverse else twist.sign)
            frame = frame.rotate(turn)
            rotations.append(NdPrimitive(turn.kind))
        events = rotations + [NdPrimitive("forward", 1)] if reverse else [NdPrimitive("forward", 1)] + rotations
        passage.extend(events)

    passage_tuple = nd_compact(passage)
    arrival = nd_integrate(pose, departure + passage_tuple)
    target = cells[0] if reverse else cells[-1]
    if arrival.position != target or arrival.frame != frame:
        raise AssertionError("Geometry and derived odometry disagree")
    return Traversal(arrival, departure, passage_tuple)
