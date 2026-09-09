"""Dimension probes: the same pose task in Z^3 and Z^4 with one uniform rotation language.

Both arms share the bend and twist schedule of a seed, so their rotation counts
match except where a self-avoiding walk blocks the straight-ahead cell. The 3D
arm uses this module's generic renderer, not the yaw/pitch/roll wording of the
earlier pilots, so it is comparable to the 4D arm rather than to v1-v5.
"""

from dataclasses import asdict, dataclass
import json
import random
import re
import textwrap

from .ndgeometry import (AXIS_NAMES, NdPose, NdPrimitive, Turn, add, axis_name,
                         is_signed_orthonormal, nd_compact, nd_integrate, neg, unit)
from .probes import ProbeCase, digest
from .providers import Completion

ND_VERSION = "nd-pose-v1"
ND_RENDERER_VERSION = "exact-en-nd-v1"
ND_CONDITIONS = ("d3", "d4")
DIMENSIONS = {"d3": 3, "d4": 4}
BEND_PROBABILITY = 0.5
TWIST_PROBABILITY = 0.3


def condition_dimension(condition: str) -> int:
    if condition not in DIMENSIONS:
        raise ValueError("Unknown dimension condition")
    return DIMENSIONS[condition]


def nd_prompt(dimension: int) -> str:
    if not 2 <= dimension <= len(AXIS_NAMES):
        raise ValueError("Prompt supports dimensions 2 to 4")
    names = AXIS_NAMES[:dimension]
    opposites = tuple(axis_name(k, -1) for k in range(dimension))
    axes = ", ".join(f"{name} {json.dumps(list(unit(dimension, k)))}" for k, name in enumerate(names))
    listing = ", ".join(names)
    paragraphs = (
        f"Track your pose from an exact movement account in {dimension}-dimensional space. "
        f"Use integer coordinates in your INITIAL frame: initial position {json.dumps([0] * dimension)}, "
        f"{axes}. The directions {', '.join(opposites)} are the opposites of {listing}. "
        "These are your own initial axes, not a compass.",
        'Every rotation is relative to your CURRENT frame. "Sending A toward B" is a quarter-turn '
        "in the plane of your current A and B directions: afterwards your A direction points where "
        "B pointed, your B direction points where the opposite of A pointed, and every other "
        "direction is unchanged. Forward motion translates along current forward. All rotations are "
        "quarter-turns, all distances are exact. Apply every reported rotation, including rotations "
        "that do not involve forward. There are no implicit rotations or resets. Do not use tools "
        "or execute code.",
        f"Return ONLY a JSON object with integer {dimension}-tuples position, {listing} describing "
        "your FINAL pose in your initial frame. No explanation or extra keys.")
    return "\n".join(textwrap.fill(paragraph, width=78) for paragraph in paragraphs)


def nd_schema(dimension: int) -> dict:
    keys = ("position", *AXIS_NAMES[:dimension])
    return {"type": "object", "additionalProperties": False,
            "properties": {key: {"type": "array", "items": {"type": "integer"},
                                 "minItems": dimension, "maxItems": dimension} for key in keys},
            "required": list(keys)}


def nd_render(primitives: tuple[NdPrimitive, ...]) -> str:
    lines = []
    for primitive in primitives:
        if primitive.kind == "forward":
            lines.append(f"You travel forward for {primitive.units} {'unit' if primitive.units == 1 else 'units'}.")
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


def nd_pose_dict(pose: NdPose) -> dict:
    return {"position": list(pose.position),
            **{axis_name(k): list(axis) for k, axis in enumerate(pose.frame.axes)}}


@dataclass(frozen=True)
class NdWalk:
    cells: tuple[tuple[int, ...], ...]
    primitives: tuple[NdPrimitive, ...]
    forced_bends: int


def nd_walk(seed: int, length: int, dimension: int) -> NdWalk:
    """A reproducible self-avoiding walk on Z^n, generated in the local frame.

    The bend and twist schedules depend only on the seed, so the d3 and d4 arms
    of one seed rotate at the same steps. Which perpendicular axis a bend takes
    and which non-forward plane a twist uses depend on the dimension. A twist
    always precedes the first step and a bend the second, so short probes are
    already twist-dependent. A blocked straight-ahead cell forces a bend; a
    trapped walk fails explicitly rather than silently changing the seed.
    """
    if type(seed) is not int or seed < 0 or type(length) is not int or length < 3:
        raise ValueError("Probe seed must be nonnegative; length must be at least 3")
    if type(dimension) is not int or dimension < 2:
        raise ValueError("Dimension must be at least 2")
    schedule = random.Random(f"{ND_VERSION}:schedule:{seed}")
    choice = random.Random(f"{ND_VERSION}:choice:{seed}:d{dimension}")
    twist_planes = [Turn(i, j) for i in range(1, dimension) for j in range(1, dimension) if i != j]
    pose = NdPose.initial(dimension)
    cells = [pose.position]
    primitives: list[NdPrimitive] = []
    forced = 0
    for index in range(length):
        wants_bend, wants_twist = schedule.random() < BEND_PROBABILITY, schedule.random() < TWIST_PROBABILITY
        if index == 0 or wants_twist:
            twist = NdPrimitive(choice.choice(twist_planes).kind)
            primitives.append(twist)
            pose = nd_integrate(pose, (twist,))
        straight_free = add(pose.position, pose.frame.axes[0]) not in cells
        if index == 1 or wants_bend or not straight_free:
            if not (index == 1 or wants_bend):
                forced += 1
            candidates = [Turn(0, k) if sign > 0 else Turn(k, 0)
                          for k in range(1, dimension) for sign in (1, -1)
                          if add(pose.position, (pose.frame.axes[k] if sign > 0 else neg(pose.frame.axes[k])))
                          not in cells]
            if not candidates:
                raise ValueError(f"Self-avoiding probe trapped at seed={seed}, dimension={dimension}, step={index}")
            bend = NdPrimitive(choice.choice(candidates).kind)
            primitives.append(bend)
            pose = nd_integrate(pose, (bend,))
        step = NdPrimitive("forward", 1)
        primitives.append(step)
        pose = nd_integrate(pose, (step,))
        cells.append(pose.position)
    return NdWalk(tuple(cells), nd_compact(primitives), forced)


@dataclass(frozen=True)
class NdCase(ProbeCase):
    dimension: int
    forced_bends: int

    @property
    def system_input(self) -> str:
        return nd_prompt(self.dimension)

    @property
    def response_schema(self) -> dict:
        return nd_schema(self.dimension)

    def record(self) -> dict:
        return {**super().record(), "prompt_hash": digest(self.system_input)}


def make_nd_case(seed: int, length: int, condition: str, repeat: int = 0) -> NdCase:
    if type(repeat) is not int or repeat < 0:
        raise ValueError("Invalid repeat")
    dimension = condition_dimension(condition)
    walk = nd_walk(seed, length, dimension)
    pose = nd_integrate(NdPose.initial(dimension), walk.primitives)
    return NdCase(seed, length, condition, repeat, nd_render(walk.primitives), nd_pose_dict(pose),
                  digest(walk.cells), sum(p.kind != "forward" for p in walk.primitives),
                  sum(p.kind != "forward" and not p.turn.involves_forward for p in walk.primitives),
                  dimension, walk.forced_bends)


def score_nd_pose(text: str, expected: dict) -> dict:
    keys = list(expected)
    dimension = len(expected["position"])
    invalid = {"valid": False, "position_exact": 0, "orientation_exact": 0, "pose_exact": 0,
               "forward_exact": 0, "up_exact": 0, "position_l1": None}
    try:
        value = json.loads(text)
        if not isinstance(value, dict) or set(value) != set(keys):
            return invalid
        if any(not isinstance(v, list) or len(v) != dimension or any(type(n) is not int for n in v)
               for v in value.values()):
            return invalid
        axes = tuple(tuple(value[key]) for key in keys[1:])
        if not is_signed_orthonormal(axes, dimension):
            return invalid
    except (ValueError, TypeError, RecursionError):
        return invalid
    exact = {key: int(value[key] == expected[key]) for key in keys}
    orientation = int(all(exact[key] for key in keys[1:]))
    return {"valid": True, "position_exact": exact["position"], "orientation_exact": orientation,
            "pose_exact": exact["position"] * orientation, "forward_exact": exact["forward"],
            "up_exact": exact["up"],
            "position_l1": sum(abs(a - b) for a, b in zip(value["position"], expected["position"], strict=True))}


@dataclass(frozen=True)
class NdPlan:
    seeds: tuple[int, ...] = tuple(range(60000, 60100))
    lengths: tuple[int, ...] = (24,)
    repeats: int = 2
    primary_length: int = 24
    split: str = "test"
    order_seed: int = 90214

    def __post_init__(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("Seeds must be nonempty and unique")
        if self.split not in ("dev", "test") or any(type(seed) is not int or seed < 0 or
                (seed >= 10000 if self.split == "dev" else seed < 60000) for seed in self.seeds):
            raise ValueError("Dev seeds are <10000; nd-pose test seeds must be >=60000")
        if not self.lengths or len(set(self.lengths)) != len(self.lengths) or any(
                type(length) is not int or length < 3 for length in self.lengths):
            raise ValueError("Lengths must be distinct integers >=3")
        if self.primary_length not in self.lengths or type(self.repeats) is not int or self.repeats < 1:
            raise ValueError("Primary length must be tested and repeats positive")

    def cases(self) -> list[NdCase]:
        rng = random.Random(self.order_seed)
        blocks = [(seed, length, repeat) for seed in self.seeds for length in self.lengths
                  for repeat in range(self.repeats)]
        rng.shuffle(blocks)
        cases = []
        for seed, length, repeat in blocks:
            conditions = list(ND_CONDITIONS)
            rng.shuffle(conditions)
            cases.extend(make_nd_case(seed, length, condition, repeat) for condition in conditions)
        return cases

    def manifest(self) -> dict:
        return {"version": ND_VERSION, "case_type": "nd", "scorer": "nd-pose", **asdict(self),
                "conditions": list(ND_CONDITIONS), "dimensions": DIMENSIONS,
                "renderer_version": ND_RENDERER_VERSION,
                "bend_probability": BEND_PROBABILITY, "twist_probability": TWIST_PROBABILITY,
                "primary_metric": "pose_exact", "primary_contrast": "d3 minus d4",
                "primary_description": "d3 − d4 pour la pose complète exacte",
                "inference_target": "dimension_not_original_H1", "minimum_seeds_for_inference": 16,
                "context_policy": "one_shot_full_trajectory", "persistent_memory_chars": 0,
                "no_tools": True, "prompt": {condition: nd_prompt(DIMENSIONS[condition]) for condition in ND_CONDITIONS},
                "response_schema": {condition: nd_schema(DIMENSIONS[condition]) for condition in ND_CONDITIONS},
                "planned_calls": len(self.seeds) * len(self.lengths) * self.repeats * len(ND_CONDITIONS),
                "contrasts": [
                    {"name": "dimension_pose", "reference": "d3", "treatment": "d4",
                     "metric": "pose_exact", "primary": True},
                    {"name": "dimension_orientation", "reference": "d3", "treatment": "d4",
                     "metric": "orientation_exact", "primary": False},
                    {"name": "dimension_position", "reference": "d3", "treatment": "d4",
                     "metric": "position_exact", "primary": False}],
                "scope": "One-shot pose composition on self-avoiding walks in Z^3 versus Z^4 with one uniform rotation language; not H1, navigation or memory capacity.",
                "secondary_tests": "Exploratory, uncorrected; no H1 verdict from this diagnostic.",
                "limitations": "Arms share bend and twist steps per seed but not the specific axes; a blocked straight cell forces an extra bend, counted per case. The 3D arm uses the generic renderer, so it is not directly comparable to the yaw/pitch/roll pilots v1-v5. 4D axis names ana/kata are defined only by the prompt."}


def audit_nd_manifest(manifest: dict) -> int:
    protocol = manifest["protocol"]
    plan = NdPlan(tuple(protocol["seeds"]), tuple(protocol["lengths"]), protocol["repeats"],
                  protocol["primary_length"], protocol["split"], protocol["order_seed"])
    if json.loads(json.dumps(plan.manifest())) != protocol:
        raise ValueError("Dimension protocol differs from its reproducible specification")
    if json.loads(json.dumps([case.record() for case in plan.cases()])) != manifest["cases"]:
        raise ValueError("Dimension stimuli differ from their reproducible specification")
    return len(plan.seeds) * len(plan.lengths) * plan.repeats


class NdExactBackend:
    """A mechanical control for the dimension probes, never evidence about language models."""

    def __init__(self, *, ignore_twists: bool = False):
        self.ignore_twists = ignore_twists

    def metadata(self) -> dict:
        return {"backend": "nd-ignore-twist-control" if self.ignore_twists else "nd-exact-integrator",
                "is_language_model": False, "model": "none", "tools": [],
                "memory": "unbounded_structured", "reasoning_effort": None}

    def complete(self, system: str, user: str, schema: dict) -> Completion:
        dimension = schema["properties"]["position"]["minItems"]
        trajectory = user.removeprefix("Movement account:\n").removesuffix("\nReport your final pose.")
        primitives = nd_parse(trajectory)
        if self.ignore_twists:
            primitives = tuple(p for p in primitives if p.kind == "forward" or p.turn.involves_forward)
        pose = nd_integrate(NdPose.initial(dimension), primitives)
        return Completion(json.dumps(nd_pose_dict(pose)), self.metadata()["backend"])


def nd_markdown(report: dict, manifest: dict) -> str:
    lines = ["# Sondes de dimension — Z³ contre Z⁴", "",
             f"Conclusion : `{report['conclusion']}`.",
             "Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.", "",
             f"Réponses : {report['completed_trials']}/{report['planned_trials']}.",
             "Modèle(s) : " + ", ".join(report["resolved_models"]), "",
             "Principal : pose complète exacte, d3 − d4, "
             f"à {manifest['protocol']['primary_length']} unités de déplacement.", "",
             "| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide | Rotations | Twists |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for entry in report["conditions"]:
        lines.append(f"| {entry['condition']} | {entry['length']} | {entry['trials']} | {entry['pose_exact']:.1%} | "
                     f"{entry['orientation_exact']:.1%} | {entry['position_exact']:.1%} | {entry['valid']:.1%} | "
                     f"{entry['mean_rotation_count']:.1f} | {entry['mean_roll_count']:.1f} |")
    lines += ["", "| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |",
              "|---|---|---|---:|---:|---|---:|"]
    for contrast in report["contrasts"]:
        if contrast["delta"] is not None:
            lines.append(f"| {contrast['name']} (L={contrast['length']}) | {contrast['metric']} | {contrast['primary']} | "
                         f"{contrast['n_seeds']} | {contrast['delta']:.1%} | "
                         f"[{contrast['ci95'][0]:.1%}, {contrast['ci95'][1]:.1%}] | {contrast['p_one_sided']:.6f} |")
    lines += ["", "Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.",
              manifest["protocol"]["limitations"], manifest["protocol"]["secondary_tests"], "",
              f"Coût des réponses reçues : {report['usage'].get('cost_usd')} USD.", ""]
    if report.get("abort"):
        lines += ["Interruption d'infrastructure : " + report["abort"]["reason"], ""]
    if manifest.get("recovery"):
        lines += [f"Reprise : {manifest['recovery']['inherited_trials']} réponses héritées, aucun resampling.", ""]
    return "\n".join(lines)
