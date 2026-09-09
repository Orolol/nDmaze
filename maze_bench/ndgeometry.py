"""Integer rotations of Z^n as signed-permutation frames; n=3 reproduces geometry.py.

A frame lists the world coordinates of the n local axes, in the fixed order
forward, left, up, ana (then unnamed axes). Every elementary rotation is a
quarter-turn in one coordinate plane of the CURRENT frame, "sending" local axis
i toward local axis j: the new axis i is the old axis j, the new axis j is the
old axis -i, every other axis is unchanged. The rotation group of the n-cube
has 2**(n-1) * n! elements: 24 for n=3, 192 for n=4.
"""

from dataclasses import dataclass
from math import factorial

from .geometry import Orientation, Rotation, neg

Vec = tuple[int, ...]
AXIS_NAMES = ("forward", "left", "up", "ana")
OPPOSITE_NAMES = ("back", "right", "down", "kata")


def axis_name(index: int, sign: int = 1) -> str:
    if index >= len(AXIS_NAMES):
        return f"{'+' if sign > 0 else '-'}axis{index}"
    return (AXIS_NAMES if sign > 0 else OPPOSITE_NAMES)[index]


def add(a: Vec, b: Vec) -> Vec:
    return tuple(x + y for x, y in zip(a, b, strict=True))


def scale(n: int, v: Vec) -> Vec:
    return tuple(n * x for x in v)


def unit(dimension: int, index: int, sign: int = 1) -> Vec:
    return tuple(sign if k == index else 0 for k in range(dimension))


def signed_axes(dimension: int) -> tuple[Vec, ...]:
    return tuple(unit(dimension, k, sign) for k in range(dimension) for sign in (1, -1))


def is_signed_unit(vector: object, dimension: int) -> bool:
    return (isinstance(vector, tuple) and len(vector) == dimension
            and all(type(x) is int for x in vector) and sorted(abs(x) for x in vector) == [0] * (dimension - 1) + [1])


def is_signed_orthonormal(axes: tuple[Vec, ...], dimension: int) -> bool:
    if len(axes) != dimension or not all(is_signed_unit(axis, dimension) for axis in axes):
        return False
    return len({next(k for k, x in enumerate(axis) if x) for axis in axes}) == dimension


def determinant(axes: tuple[Vec, ...]) -> int:
    """Sign of a signed permutation matrix whose columns are the axes."""
    support = [next(k for k, x in enumerate(axis) if x) for axis in axes]
    sign = 1
    for axis in axes:
        sign *= sum(axis)
    seen = [False] * len(axes)
    for start in range(len(axes)):
        if seen[start]:
            continue
        length, current = 0, start
        while not seen[current]:
            seen[current] = True
            current = support[current]
            length += 1
        if length % 2 == 0:
            sign = -sign
    return sign


@dataclass(frozen=True)
class Turn:
    """Quarter-turn sending local axis `source` toward local axis `target`."""

    source: int
    target: int

    def __post_init__(self) -> None:
        if type(self.source) is not int or type(self.target) is not int or min(self.source, self.target) < 0 \
                or self.source == self.target:
            raise ValueError("A turn needs two distinct nonnegative local axes")

    @property
    def kind(self) -> str:
        return f"turn_{self.source}_{self.target}"

    @classmethod
    def from_kind(cls, kind: str) -> "Turn":
        prefix, source, target = kind.split("_")
        if prefix != "turn":
            raise ValueError("Not a turn kind")
        return cls(int(source), int(target))

    def inverse(self) -> "Turn":
        return Turn(self.target, self.source)

    @property
    def involves_forward(self) -> bool:
        return 0 in (self.source, self.target)


def turns(dimension: int) -> tuple[Turn, ...]:
    return tuple(Turn(i, j) for i in range(dimension) for j in range(dimension) if i != j)


@dataclass(frozen=True)
class Frame:
    axes: tuple[Vec, ...]

    def __post_init__(self) -> None:
        if not is_signed_orthonormal(self.axes, len(self.axes)) or determinant(self.axes) != 1:
            raise ValueError("Frame requires a proper signed orthonormal basis")

    @classmethod
    def identity(cls, dimension: int) -> "Frame":
        return cls(tuple(unit(dimension, k) for k in range(dimension)))

    @property
    def dimension(self) -> int:
        return len(self.axes)

    def direction(self, name: str) -> Vec:
        for index in range(self.dimension):
            if name == axis_name(index):
                return self.axes[index]
            if name == axis_name(index, -1):
                return neg(self.axes[index])
        raise KeyError(name)

    def local_name(self, direction: Vec) -> str:
        for index, axis in enumerate(self.axes):
            if direction == axis:
                return axis_name(index)
            if direction == neg(axis):
                return axis_name(index, -1)
        raise ValueError("Not a local axis direction")

    def rotate(self, turn: Turn) -> "Frame":
        if max(turn.source, turn.target) >= self.dimension:
            raise ValueError("Turn exceeds the frame dimension")
        axes = list(self.axes)
        axes[turn.source], axes[turn.target] = self.axes[turn.target], neg(self.axes[turn.source])
        return Frame(tuple(axes))

    def apply(self, vector: Vec) -> Vec:
        """Map initial-frame coordinates into this frame's world axes."""
        result = (0,) * self.dimension
        for coefficient, axis in zip(vector, self.axes, strict=True):
            result = add(result, scale(coefficient, axis))
        return result

    def compose(self, other: "Frame") -> "Frame":
        return Frame(tuple(self.apply(axis) for axis in other.axes))

    def inverse(self) -> "Frame":
        return Frame(tuple(tuple(axis[k] for axis in self.axes) for k in range(self.dimension)))


def rotation_group(dimension: int) -> tuple[Frame, ...]:
    """Closure of the identity under all quarter-turns, checked against 2**(n-1) n!."""
    generators = turns(dimension)
    seen = {Frame.identity(dimension)}
    frontier = list(seen)
    while frontier:
        frame = frontier.pop()
        for turn in generators:
            image = frame.rotate(turn)
            if image not in seen:
                seen.add(image)
                frontier.append(image)
    if len(seen) != 2 ** (dimension - 1) * factorial(dimension):
        raise AssertionError("Rotation group closure has the wrong size")
    return tuple(sorted(seen, key=lambda frame: frame.axes))


@dataclass(frozen=True)
class NdPose:
    position: Vec
    frame: Frame

    @classmethod
    def initial(cls, dimension: int) -> "NdPose":
        return cls((0,) * dimension, Frame.identity(dimension))


@dataclass(frozen=True)
class NdPrimitive:
    """A positive integral forward translation or one quarter-turn kind."""

    kind: str
    units: int = 0

    def __post_init__(self) -> None:
        if self.kind == "forward":
            if type(self.units) is not int or self.units < 1:
                raise ValueError("FORWARD requires a positive integer distance")
        elif self.units != 0:
            raise ValueError("Invalid rotation primitive")
        else:
            Turn.from_kind(self.kind)

    @property
    def turn(self) -> Turn | None:
        return None if self.kind == "forward" else Turn.from_kind(self.kind)


def nd_integrate(pose: NdPose, primitives: tuple[NdPrimitive, ...]) -> NdPose:
    for primitive in primitives:
        if primitive.kind == "forward":
            pose = NdPose(add(pose.position, scale(primitive.units, pose.frame.axes[0])), pose.frame)
        else:
            pose = NdPose(pose.position, pose.frame.rotate(primitive.turn))
    return pose


def nd_compact(primitives: list[NdPrimitive]) -> tuple[NdPrimitive, ...]:
    result: list[NdPrimitive] = []
    for primitive in primitives:
        if result and primitive.kind == result[-1].kind == "forward":
            result[-1] = NdPrimitive("forward", result[-1].units + primitive.units)
        else:
            result.append(primitive)
    return tuple(result)


# Bridge with the three-dimensional engine: (forward, left, up) with left = -right.
ROTATION_TURNS = {
    Rotation.YAW_LEFT: Turn(0, 1), Rotation.YAW_RIGHT: Turn(1, 0),
    Rotation.PITCH_UP: Turn(0, 2), Rotation.PITCH_DOWN: Turn(2, 0),
    Rotation.ROLL_CW: Turn(1, 2), Rotation.ROLL_CCW: Turn(2, 1),
}
TURN_ROTATIONS = {turn: rotation for rotation, turn in ROTATION_TURNS.items()}


def frame_from_orientation(orientation: Orientation) -> Frame:
    return Frame((orientation.forward, neg(orientation.right), orientation.up))


def orientation_from_frame(frame: Frame) -> Orientation:
    if frame.dimension != 3:
        raise ValueError("Only three-dimensional frames map to Orientation")
    return Orientation(frame.axes[0], frame.axes[2])
