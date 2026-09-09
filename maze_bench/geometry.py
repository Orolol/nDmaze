"""Integer cube rotations; the initial frame is (forward=X, left=Y, up=Z)."""

from dataclasses import dataclass
from enum import StrEnum
from itertools import product

Vec3 = tuple[int, int, int]
X: Vec3 = (1, 0, 0)
Y: Vec3 = (0, 1, 0)
Z: Vec3 = (0, 0, 1)
ORIGIN: Vec3 = (0, 0, 0)


def add(a: Vec3, b: Vec3) -> Vec3:
    return tuple(x + y for x, y in zip(a, b, strict=True))


def neg(v: Vec3) -> Vec3:
    return tuple(-x for x in v)


def scale(n: int, v: Vec3) -> Vec3:
    return tuple(n * x for x in v)


def sub(a: Vec3, b: Vec3) -> Vec3:
    return add(a, neg(b))


def dot(a: Vec3, b: Vec3) -> int:
    return sum(x * y for x, y in zip(a, b, strict=True))


def cross(a: Vec3, b: Vec3) -> Vec3:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


AXES = (X, neg(X), Y, neg(Y), Z, neg(Z))
LOCAL_DIRECTIONS = ("forward", "back", "left", "right", "up", "down")


class Rotation(StrEnum):
    YAW_LEFT = "yaw_left"
    YAW_RIGHT = "yaw_right"
    PITCH_UP = "pitch_up"
    PITCH_DOWN = "pitch_down"
    ROLL_CW = "roll_cw"
    ROLL_CCW = "roll_ccw"

    def inverse(self) -> "Rotation":
        return {
            self.YAW_LEFT: self.YAW_RIGHT, self.YAW_RIGHT: self.YAW_LEFT,
            self.PITCH_UP: self.PITCH_DOWN, self.PITCH_DOWN: self.PITCH_UP,
            self.ROLL_CW: self.ROLL_CCW, self.ROLL_CCW: self.ROLL_CW,
        }[self]


@dataclass(frozen=True)
class Orientation:
    forward: Vec3 = X
    up: Vec3 = Z

    def __post_init__(self) -> None:
        if self.forward not in AXES or self.up not in AXES or dot(self.forward, self.up):
            raise ValueError("Orientation requires orthogonal signed unit axes")

    @property
    def right(self) -> Vec3:
        return cross(self.forward, self.up)

    def direction(self, name: str) -> Vec3:
        return {
            "forward": self.forward, "back": neg(self.forward),
            "right": self.right, "left": neg(self.right),
            "up": self.up, "down": neg(self.up),
        }[name]

    def local_name(self, direction: Vec3) -> str:
        return next(name for name in LOCAL_DIRECTIONS if self.direction(name) == direction)

    def rotate(self, rotation: Rotation) -> "Orientation":
        f, r, u = self.forward, self.right, self.up
        return {
            Rotation.YAW_LEFT: Orientation(neg(r), u),
            Rotation.YAW_RIGHT: Orientation(r, u),
            Rotation.PITCH_UP: Orientation(u, neg(f)),
            Rotation.PITCH_DOWN: Orientation(neg(u), f),
            Rotation.ROLL_CW: Orientation(f, r),
            Rotation.ROLL_CCW: Orientation(f, neg(r)),
        }[rotation]

    def apply(self, vector: Vec3) -> Vec3:
        """Map initial-frame coordinates into this frame's world axes."""
        return add(add(scale(vector[0], self.forward), scale(-vector[1], self.right)),
                   scale(vector[2], self.up))

    def compose(self, other: "Orientation") -> "Orientation":
        return Orientation(self.apply(other.forward), self.apply(other.up))

    def inverse(self) -> "Orientation":
        left = neg(self.right)
        return Orientation((self.forward[0], left[0], self.up[0]),
                           (self.forward[2], left[2], self.up[2]))


ORIENTATIONS = tuple(Orientation(f, u) for f, u in product(AXES, repeat=2) if not dot(f, u))


@dataclass(frozen=True)
class Pose:
    position: Vec3 = ORIGIN
    orientation: Orientation = Orientation()


@dataclass(frozen=True)
class Primitive:
    """A positive integral translation or one local quarter-turn."""

    kind: str
    units: int = 0

    def __post_init__(self) -> None:
        if self.kind == "forward":
            if type(self.units) is not int or self.units < 1:
                raise ValueError("FORWARD requires a positive integer distance")
        elif self.kind not in Rotation or self.units != 0:
            raise ValueError("Invalid rotation primitive")


def integrate(pose: Pose, primitives: tuple[Primitive, ...]) -> Pose:
    for primitive in primitives:
        if primitive.kind == "forward":
            pose = Pose(add(pose.position, scale(primitive.units, pose.orientation.forward)),
                        pose.orientation)
        else:
            pose = Pose(pose.position, pose.orientation.rotate(Rotation(primitive.kind)))
    return pose


def compact(primitives: list[Primitive]) -> tuple[Primitive, ...]:
    result: list[Primitive] = []
    for primitive in primitives:
        if result and primitive.kind == result[-1].kind == "forward":
            result[-1] = Primitive("forward", result[-1].units + primitive.units)
        else:
            result.append(primitive)
    return tuple(result)
