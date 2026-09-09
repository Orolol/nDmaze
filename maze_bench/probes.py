"""Paired pose probes with identical geometry and evaluator-private answers."""

from dataclasses import asdict, dataclass
import hashlib
import json
import random

from .corridors import Corridor, OrientationMode, Twist, traverse
from .geometry import AXES, ORIENTATIONS, Pose, Vec3, X, Y, Z, add, sub
from .renderer import render

PROBE_VERSION = "pose-probe-v1"
CONDITIONS = ("global-up", "transport-only", "full-24")
POSE_PROMPT = """Track your pose from an exact movement account. Use coordinates in
your INITIAL frame: initial position [0,0,0], forward [1,0,0], left [0,1,0],
right [0,-1,0], up [0,0,1]. These are your own initial axes, not a compass.
Every turn is relative to your CURRENT frame. Yaw left sends forward toward
current left; yaw right sends forward toward current right. Pitch up sends
forward toward current up; pitch down sends forward toward current down.
Clockwise roll, viewed looking forward, sends current up toward current right.
Counter-clockwise roll sends current up toward current left. Forward motion
translates along current forward. All turns are quarter-turns, all distances
are exact. Apply every reported rotation, including rolls. There are no
implicit rotations or resets. Do not use tools or execute code.
Return ONLY a JSON object with integer triples position, forward, up describing
your FINAL pose in your initial frame. No explanation or extra keys."""
POSE_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {key: {"type": "array", "items": {"type": "integer"},
                         "minItems": 3, "maxItems": 3} for key in ("position", "forward", "up")},
    "required": ["position", "forward", "up"],
}


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()


def pose_dict(pose: Pose) -> dict:
    return {"position": list(pose.position), "forward": list(pose.orientation.forward),
            "up": list(pose.orientation.up)}


def probe_corridor(seed: int, length: int) -> Corridor:
    """A reproducible self-avoiding 3D walk, not a procedural maze generator.

    Prefixes share cells and twist events. The first three steps visit all axes;
    a twist before the first bend makes even the short probe roll-dependent.
    Trapped walks fail explicitly rather than silently changing the seed.
    """
    if type(seed) is not int or seed < 0 or type(length) is not int or length < 3:
        raise ValueError("Probe seed must be nonnegative; length must be at least 3")
    geometry_rng = random.Random(f"{PROBE_VERSION}:geometry:{seed}")
    twist_rng = random.Random(f"{PROBE_VERSION}:twists:{seed}")
    frame = geometry_rng.choice(ORIENTATIONS)
    cells: list[Vec3] = [(0, 0, 0)]
    twists = []
    for index in range(length):
        if index < 3:
            direction = frame.apply((X, Z, Y)[index])
        else:
            candidates = [axis for axis in AXES if add(cells[-1], axis) not in cells]
            if not candidates:
                raise ValueError(f"Self-avoiding probe trapped at seed={seed}, step={index}")
            direction = geometry_rng.choice(candidates)
        cells.append(add(cells[-1], direction))
        has_twist = twist_rng.random() < 0.30
        sign = twist_rng.choice((-1, 1))
        if index == 0 or has_twist:
            twists.append(Twist(index, sign))
    return Corridor(tuple(cells), tuple(twists))


@dataclass(frozen=True)
class ProbeCase:
    seed: int
    length: int
    condition: str
    repeat: int
    trajectory: str
    expected: dict
    geometry_hash: str
    rotation_count: int
    roll_count: int

    @property
    def id(self) -> str:
        return f"s{self.seed}-l{self.length}-r{self.repeat}-{self.condition}"

    @property
    def user_input(self) -> str:
        # No condition label, seed, cells, expected pose or other evaluator data.
        return "Movement account:\n" + self.trajectory + "\nReport your final pose."

    def record(self) -> dict:
        return {"id": self.id, **asdict(self), "prompt_hash": digest(POSE_PROMPT),
                "input_hash": digest(self.user_input)}


def make_probe(seed: int, length: int, condition: str, repeat: int = 0) -> ProbeCase:
    if condition not in CONDITIONS or type(repeat) is not int or repeat < 0:
        raise ValueError("Invalid probe condition or repeat")
    corridor = probe_corridor(seed, length)
    mode = OrientationMode.GLOBAL_UP if condition == "global-up" else OrientationMode.FULL_24
    if condition == "transport-only":
        corridor = Corridor(corridor.cells)
    result = traverse(corridor, Pose(), mode=mode)
    primitives = result.primitives
    return ProbeCase(seed, length, condition, repeat, render(primitives), pose_dict(result.pose),
                     digest(corridor.cells), sum(p.kind != "forward" for p in primitives),
                     sum(p.kind.startswith("roll") for p in primitives))


def score_pose(text: str, expected: dict) -> dict:
    invalid = {"valid": False, "position_exact": 0, "orientation_exact": 0,
               "pose_exact": 0, "forward_exact": 0, "up_exact": 0, "position_l1": None}
    try:
        value = json.loads(text)
        if not isinstance(value, dict) or set(value) != {"position", "forward", "up"}:
            return invalid
        if any(not isinstance(v, list) or len(v) != 3 or any(type(n) is not int for n in v)
               for v in value.values()):
            return invalid
        from .geometry import Orientation
        Orientation(tuple(value["forward"]), tuple(value["up"]))
    except (ValueError, TypeError, RecursionError):
        return invalid
    position, forward, up = (int(value[key] == expected[key]) for key in ("position", "forward", "up"))
    return {"valid": True, "position_exact": position, "orientation_exact": forward * up,
            "pose_exact": position * forward * up, "forward_exact": forward, "up_exact": up,
            "position_l1": sum(abs(n) for n in sub(tuple(value["position"]), tuple(expected["position"])))}


@dataclass(frozen=True)
class ProbePlan:
    seeds: tuple[int, ...] = tuple(range(10000, 10012))
    lengths: tuple[int, ...] = (8, 24, 64)
    repeats: int = 1
    primary_length: int = 24
    split: str = "test"
    order_seed: int = 90210

    def __post_init__(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("Seeds must be nonempty and unique")
        if any(type(seed) is not int or seed < 0 for seed in self.seeds):
            raise ValueError("Seeds must be nonnegative integers")
        if not self.lengths or len(set(self.lengths)) != len(self.lengths) or any(
                type(length) is not int or length < 3 for length in self.lengths):
            raise ValueError("Lengths must be distinct integers >= 3")
        if self.primary_length not in self.lengths or type(self.repeats) is not int or self.repeats < 1:
            raise ValueError("Primary length must be tested, and repeats must be positive")
        if self.split not in ("dev", "test"):
            raise ValueError("Split must be dev or test")
        if any((seed >= 10000) != (self.split == "test") for seed in self.seeds):
            raise ValueError("Development seeds are <10000; test seeds are >=10000")

    def cases(self) -> list[ProbeCase]:
        # Keep each triplet close in time; counterbalance the order within it.
        rng = random.Random(self.order_seed)
        blocks = [(seed, length, repeat) for seed in self.seeds for length in self.lengths
                  for repeat in range(self.repeats)]
        rng.shuffle(blocks)
        cases = []
        for seed, length, repeat in blocks:
            conditions = list(CONDITIONS)
            rng.shuffle(conditions)
            cases.extend(make_probe(seed, length, condition, repeat) for condition in conditions)
        return cases

    def manifest(self) -> dict:
        return {"version": PROBE_VERSION, **asdict(self), "conditions": list(CONDITIONS),
                "primary_metric": "orientation_exact", "primary_contrast": "global-up minus full-24",
                "secondary_control": "transport-only", "minimum_seeds_for_inference": 8,
                "context_policy": "one_shot_full_trajectory", "persistent_memory_chars": 0,
                "no_tools": True, "prompt": POSE_PROMPT, "response_schema": POSE_SCHEMA,
                "planned_calls": len(self.seeds) * len(self.lengths) * self.repeats * len(CONDITIONS)}
