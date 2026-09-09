"""Frozen, forced-route longitudinal pose probes, with explicit public memory."""

from copy import deepcopy
from dataclasses import asdict, dataclass, replace
import json
import random

from .corridors import Corridor, Twist, traverse
from .geometry import ORIENTATIONS, Orientation, Pose, integrate
from .micro import DEMO_ROUTE, SCENARIOS, micro_world
from .probes import POSE_PROMPT, POSE_SCHEMA, digest, pose_dict, score_pose
from .providers import Completion
from .renderer import parse, render
from .world import World

VERSION = "multiturn-pose-v3"
MODES = ("global-up", "full-24")
POLICIES = ("bounded", "replay")
ARMS = tuple(f"{mode}-{policy}" for mode in MODES for policy in POLICIES)
ROUTE = tuple(node for node in DEMO_ROUTE if node not in ("open", "declare_home"))
TURN_PROMPT = POSE_PROMPT[:POSE_PROMPT.index("Return ONLY")] + """\nYou receive successive movement accounts, one corridor traversal per turn.
The initial pose above applies ONLY before turn 1, not before every turn.
Each current movement starts at the end of the previous turn. Never apply a
previously integrated movement twice. Report your CURRENT pose after applying
the current movement. No future route or correctness feedback is available.
Your only cross-turn memory is the supplied scratchpad and history. History
contains past movements and YOUR estimates, which may be wrong, not ground truth.
The context_policy is bounded (last K interactions) or replay (all past
interactions). Old scratchpads are never in history. Replace the entire scratchpad
on every response, within scratchpad_limit_chars Unicode characters. Store what
you need for the next turn. No hidden reasoning or other state is carried over.
Return ONLY JSON with integer triples position, forward, up and a string
scratchpad. No explanation or extra keys. A malformed response, invalid frame,
incomplete response or oversized scratchpad scores zero, preserves the previous
scratchpad and advances the forced route; it is never retried for correctness."""
TURN_SCHEMA = deepcopy(POSE_SCHEMA)
TURN_SCHEMA["properties"]["scratchpad"] = {"type": "string"}
TURN_SCHEMA["required"].append("scratchpad")


def variant_world(seed: int) -> World:
    """Random rigid embedding and twist signs, NOT independent maze topologies."""
    rng = random.Random(f"{VERSION}:fixture:{seed}")
    base = micro_world(rng.choice(SCENARIOS))
    frame = rng.choice(ORIENTATIONS)
    rooms = tuple(replace(room, position=frame.apply(room.position)) for room in base.rooms.values())
    edges = tuple(replace(edge, corridor=Corridor(
        tuple(frame.apply(cell) for cell in edge.corridor.cells),
        tuple(Twist(twist.segment, rng.choice((-1, 1))) for twist in edge.corridor.twists)))
        for edge in base.edges.values())
    return World(rooms, edges, base.start, name=base.name)


def make_episode(seed: int, mode: str, policy: str) -> dict:
    if mode not in MODES or policy not in POLICIES:
        raise ValueError("Invalid orientation or history policy")
    world = variant_world(seed)
    node, pose, steps, geometry = world.start, Pose(), [], []
    for turn, target in enumerate(ROUTE, 1):
        edge = next(edge for edge in world.adjacency[node] if edge.other(node) == target)
        reverse = node == edge.target
        traversal = traverse(edge.corridor, pose, reverse=reverse, mode=mode)
        pose = traversal.pose
        steps.append({"turn": turn, "trajectory": render(traversal.primitives),
                      "expected": pose_dict(pose),
                      "rotations": sum(p.kind != "forward" for p in traversal.primitives),
                      "rolls": sum(p.kind.startswith("roll") for p in traversal.primitives)})
        geometry.append(list(reversed(edge.corridor.cells)) if reverse else list(edge.corridor.cells))
        node = target
    return {"id": f"s{seed}-{mode}-{policy}", "seed": seed, "mode": mode, "policy": policy,
            "arm": f"{mode}-{policy}", "fixture": world.name, "geometry": geometry,
            "geometry_hash": digest(geometry), "private_route": [world.start, *ROUTE], "steps": steps}


@dataclass(frozen=True)
class TurnPlan:
    seeds: tuple[int, ...] = tuple(range(30000, 30008))
    split: str = "test"
    last_k: int = 4
    scratchpad_chars: int = 4000
    order_seed: int = 90212

    def __post_init__(self):
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("Seeds must be nonempty and unique")
        if self.split not in ("dev", "test") or any(type(seed) is not int or seed < 0 or
                (seed >= 30000 if self.split == "dev" else seed < 30000) for seed in self.seeds):
            raise ValueError("V3 development seeds are [0,30000); test seeds are >=30000")
        if type(self.last_k) is not int or self.last_k < 0:
            raise ValueError("last_k must be a nonnegative integer")
        if type(self.scratchpad_chars) is not int or self.scratchpad_chars < 0:
            raise ValueError("scratchpad_chars must be a nonnegative integer")

    def episodes(self) -> list[dict]:
        rng = random.Random(self.order_seed)
        seeds = list(self.seeds)
        rng.shuffle(seeds)
        episodes = []
        for seed in seeds:
            arms = [(mode, policy) for mode in MODES for policy in POLICIES]
            rng.shuffle(arms)
            episodes.extend(make_episode(seed, mode, policy) for mode, policy in arms)
        return episodes

    def manifest(self) -> dict:
        return {"version": VERSION, **asdict(self), "arms": list(ARMS), "turns": len(ROUTE),
                "primary_metric": "mean_orientation_exact_turns_9_to_16",
                "primary_turns": list(range(9, 17)), "minimum_seeds_for_inference": 8,
                "primary_contrast": "global-up-bounded minus full-24-bounded",
                "sampling_unit": "rigid-embedding/twist seed on a fixed ten-room geometry and route",
                "planned_calls": len(self.seeds) * len(ARMS) * len(ROUTE),
                "system_prompt": TURN_PROMPT, "response_schema": TURN_SCHEMA,
                "orientation_disclosure": "generic identical prompt in both modes",
                "observation": "current exact odometry only; no landmarks, exit IDs, node IDs or gold",
                "memory": "latest model scratchpad plus past movements and model pose estimates",
                "tools": [], "hidden_reasoning_reinjected": False,
                "secondary_tests": "Exploratory, uncorrected; no verdict from replay or memory contrasts"}


class TurnMemory:
    def __init__(self, policy: str, last_k: int, max_chars: int):
        if policy not in POLICIES or type(last_k) is not int or last_k < 0 or type(max_chars) is not int or max_chars < 0:
            raise ValueError("Invalid memory configuration")
        self.policy, self.last_k, self.max_chars = policy, last_k, max_chars
        self.scratchpad = ""
        self.history: list[dict] = []
        self.last_error: str | None = None

    def request(self, step: dict) -> dict:
        context = {"context_policy": self.policy, "last_k": self.last_k if self.policy == "bounded" else None,
                   "scratchpad_limit_chars": self.max_chars, "scratchpad": self.scratchpad,
                   "last_response_error": self.last_error, "history": deepcopy(self.history),
                   "current": {"turn": step["turn"], "movement": step["trajectory"]}}
        return {"system": TURN_PROMPT, "user": json.dumps(context, ensure_ascii=False, sort_keys=True)}

    def accept(self, step: dict, completion: dict) -> tuple[dict | None, str | None]:
        estimate = None
        error = "incomplete_response" if completion["status"] != "completed" else None
        try:
            if error:
                raise ValueError
            answer = json.loads(completion["text"])
            if not isinstance(answer, dict) or set(answer) != {*POSE_SCHEMA["required"], "scratchpad"}:
                raise ValueError
            if not isinstance(answer["scratchpad"], str):
                raise ValueError
            candidate = {key: answer[key] for key in POSE_SCHEMA["required"]}
            # Validate shape and cube orientation without consulting a gold pose.
            if not score_pose(json.dumps(candidate), candidate)["valid"]:
                raise ValueError
            if len(answer["scratchpad"]) > self.max_chars:
                error = "scratchpad_overflow"
                raise ValueError
            estimate, self.scratchpad = candidate, answer["scratchpad"]
        except (ValueError, TypeError, RecursionError):
            error = error or "invalid_response"
        self.last_error = error
        self.history.append({"turn": step["turn"], "movement": step["trajectory"], "estimate": estimate})
        if self.policy == "bounded":
            self.history = self.history[-self.last_k:] if self.last_k else []
        return estimate, error


def score_turn(estimate: dict | None, expected: dict) -> dict:
    return score_pose(json.dumps(estimate), expected)


class ExactTurnBackend:
    """Public-context-only mechanical control; scratchpad is its sole saved state."""
    def __init__(self, ignore_roll: bool = False):
        self.ignore_roll = ignore_roll

    def metadata(self):
        return {"backend": "exact-turn-control", "is_language_model": False,
                "ignore_roll": self.ignore_roll, "tools": [], "hidden_state": False}

    def complete(self, system, user, schema):
        context = json.loads(user)
        saved = json.loads(context["scratchpad"]) if context["scratchpad"] else pose_dict(Pose())
        pose = Pose(tuple(saved["position"]), Orientation(tuple(saved["forward"]), tuple(saved["up"])))
        primitives = parse(context["current"]["movement"])
        if self.ignore_roll:
            primitives = tuple(p for p in primitives if not p.kind.startswith("roll"))
        answer = pose_dict(integrate(pose, primitives))
        return Completion(json.dumps({**answer, "scratchpad": json.dumps(answer)}),
                          "ignore-roll-turn-control" if self.ignore_roll else "exact-turn-control")
