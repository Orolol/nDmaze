"""Seeded procedural worlds on Z⁴ (default) or Z³ that satisfy the engine's graph validation.

A world is grown as a random tree of rooms joined by self-avoiding lattice
corridors, then closed with loop corridors between existing rooms. Twists,
landmarks and quest placement are drawn from the same seed. Generation is a
pure function of (seed, config); a seed whose attempts all fail raises
explicitly instead of silently changing the seed. Seed selection is auditable:
every scanned seed is reported with its acceptance or rejection reason.
"""

from dataclasses import asdict, dataclass
import random

from .baseline import ExactMapAgent
from .corridors import DIMENSION_MODES, Corridor, OrientationMode, Twist, default_orientation
from .environment import EnvironmentConfig, MazeEnvironment
from .geometry import AXES, Vec3, add, neg, sub
from .ndgeometry import signed_axes
from .probes import digest
from .world import Edge, Room, World

# The three-dimensional generator is frozen: same random stream, same worlds.
GENERATOR_VERSION = "maze-gen-v1"
ND_GENERATOR_VERSION = "maze-gen-nd-v1"


def generator_version(dimension: int) -> str:
    return GENERATOR_VERSION if dimension == 3 else ND_GENERATOR_VERSION

ADJECTIVES = ("cracked", "polished", "rusted", "painted", "carved", "woven", "gilded",
              "charred", "frosted", "mossy", "hollow", "striped")
MATERIALS = ("stone", "copper", "ceramic", "wooden", "silver", "glass", "bronze",
             "marble", "iron", "clay")
# Landmark density: every room (default), the start plus 20 % of the other
# rooms, the start only, or none at all. Unmarked rooms all share one neutral
# description. In "none", opened chests also vanish from observations, so no
# room stays recognizable once the quest has passed through it.
LANDMARK_MODES = ("all", "sparse", "start-only", "none")
SPARSE_LANDMARK_FRACTION = 0.2
BARE_LANDMARK = "A bare chamber with no distinguishing feature."

# Maze sizes. XS is the original default configuration. Quest settings scale
# with the world: about 3.7 times the median exact-map baseline actions, and
# 400 scratchpad characters per room.
@dataclass(frozen=True)
class SizePreset:
    rooms: int
    chests: int
    loops: int
    step_budget: int
    scratchpad_chars: int


SIZES = {
    "XS": SizePreset(10, 2, 4, 80, 4000),
    "S": SizePreset(16, 3, 6, 140, 6400),
    "M": SizePreset(24, 4, 10, 200, 9600),
    "L": SizePreset(36, 5, 14, 300, 14400),
    "XL": SizePreset(50, 6, 20, 420, 20000),
}

# Layouts. "compact" is the original generator. "stretched" (2026-10-09) keeps
# the room count but draws longer, straighter corridors with fewer twists per
# cell, so that straight runs of every length occur (60 % of 1-2 units, 24 % of
# 3-4, 16 % of 5+ on 20 M worlds) and qualitative distances carry information.
LAYOUTS = {
    "compact": {},
    "stretched": dict(min_length=5, max_length=16, max_corridor_length=28, max_mean_length=16.0,
                      extent=12, straightness=0.8, twist_probability=0.10, walk_tries=120),
}

OBJECTS = ("bowl", "bell", "fish", "pillar", "screen", "vase", "carving", "mask", "ring",
           "niche", "lantern", "anchor", "wheel", "ladder", "cage", "sundial")


@dataclass(frozen=True)
class GeneratorConfig:
    rooms: int = 10
    chests: int = 2
    loops: int = 4
    min_length: int = 1
    max_length: int = 8
    max_corridor_length: int = 12
    max_mean_length: float = 6.0
    twist_probability: float = 0.30
    extent: int = 6
    # Probability of continuing straight when possible during a corridor walk.
    # 0 keeps the original random walk (and its random stream) unchanged.
    straightness: float = 0.0
    layout: str | None = None
    # Quest variants (2026-10-13). "chain": Key 1 in a room, each chest holds the
    # next key. "scattered": every key lies in a room far from its chest, chests
    # nearer the start than keys, opened in any order. Chest labels "unlabeled":
    # chests are shown without their number.
    quest: str = "chain"
    chest_labels: str = "numbered"
    max_attempts: int = 20
    walk_tries: int = 40
    dimension: int = 4
    landmarks: str = "all"
    size: str | None = None

    @classmethod
    def for_size(cls, size: str, layout: str = "compact", **overrides) -> "GeneratorConfig":
        if size not in SIZES:
            raise ValueError(f"Size must be one of {', '.join(SIZES)}")
        if layout not in LAYOUTS:
            raise ValueError(f"Layout must be one of {', '.join(LAYOUTS)}")
        preset = SIZES[size]
        named = {} if layout == "compact" else {"layout": layout, **LAYOUTS[layout]}
        return cls(rooms=preset.rooms, chests=preset.chests, loops=preset.loops, size=size, **named, **overrides)

    def __post_init__(self) -> None:
        integers = (self.rooms, self.chests, self.loops, self.min_length, self.max_length,
                    self.max_corridor_length, self.extent, self.max_attempts, self.walk_tries, self.dimension)
        if any(type(value) is not int for value in integers):
            raise ValueError("Generator counts and lengths must be integers")
        if self.rooms < 3 or not 1 <= self.chests <= self.rooms - 2 or self.loops < 0:
            raise ValueError("Need at least three rooms, and chests must leave a start and a key room")
        if not 1 <= self.min_length <= self.max_length <= self.max_corridor_length:
            raise ValueError("Corridor length bounds must satisfy 1 <= min <= max <= validated maximum")
        if not 0 <= self.straightness < 1:
            raise ValueError("Straightness must be in [0, 1)")
        if not 0 <= self.twist_probability <= 1 or self.max_mean_length <= 0:
            raise ValueError("Twist probability must be in [0,1] and mean bound positive")
        if self.extent < 1 or self.max_attempts < 1 or self.walk_tries < 1:
            raise ValueError("Extent, attempts and walk tries must be positive")
        if self.dimension not in DIMENSION_MODES:
            raise ValueError("Generator dimension must be 3 or 4")
        if self.quest not in ("chain", "scattered") or self.chest_labels not in ("numbered", "unlabeled"):
            raise ValueError("Quest must be chain or scattered; chest labels numbered or unlabeled")
        if self.quest == "scattered" and 2 * self.chests > self.rooms - 1:
            raise ValueError("A scattered quest needs two distinct rooms per chest besides the start")
        if self.landmarks not in LANDMARK_MODES:
            raise ValueError(f"Landmark mode must be one of {', '.join(LANDMARK_MODES)}")
        if self.layout is not None and (self.layout not in LAYOUTS or any(
                getattr(self, key) != value for key, value in LAYOUTS[self.layout].items())):
            raise ValueError("A named layout must use its preset corridor parameters")
        if self.size is not None:
            preset = SIZES.get(self.size)
            if preset is None or (self.rooms, self.chests, self.loops) != (preset.rooms, preset.chests, preset.loops):
                raise ValueError("A named size must use its preset rooms, chests and loops")


@dataclass(frozen=True)
class GeneratedWorld:
    world: World
    seed: int
    attempt: int
    config: GeneratorConfig
    record: dict

    @property
    def geometry_hash(self) -> str:
        return self.record["geometry_hash"]


def _walk(rng: random.Random, start: Vec3, blocked_first: set[Vec3], occupied: set[Vec3],
          room_at: dict[Vec3, str], used: dict[str, set[Vec3]], source: str,
          length: int, extent: int, *, close_loop: bool, straightness: float = 0.0) -> list[Vec3] | None:
    """Self-avoiding lattice walk. Tree mode ends on a free cell after `length`
    steps; loop mode ends as soon as it can enter another room by a free exit."""
    cells = [start]
    axes = AXES if len(start) == 3 else signed_axes(len(start))
    for step in range(length):
        here = cells[-1]
        candidates = []
        for axis in axes:
            cell = add(here, axis)
            if step == 0 and axis in blocked_first:
                continue
            if any(abs(coordinate) > extent for coordinate in cell) or cell in cells:
                continue
            room = room_at.get(cell)
            if room is not None:
                if close_loop and room != source and neg(axis) not in used[room]:
                    return cells + [cell]
                continue
            if cell not in occupied:
                candidates.append(cell)
        if not candidates:
            return None
        if straightness and step > 0:
            ahead = add(here, sub(here, cells[-2]))
            if ahead in candidates and rng.random() < straightness:
                cells.append(ahead)
                continue
        cells.append(rng.choice(candidates))
    return None if close_loop else cells


def _scatter(rng: random.Random, rooms: list[str], adjacency: dict[str, set[str]],
             distance: dict[str, int], chests: int) -> tuple[dict[str, int], dict[str, int]]:
    """Chests on rooms in the nearer half of the graph (from the start), each
    key on the free room farthest from its chest. A heuristic, so that chests
    are usually met before their keys and keys must be carried a long way."""
    def bfs(source):
        seen = {source: 0}
        frontier = [source]
        while frontier:
            node = frontier.pop(0)
            for other in sorted(adjacency[node]):
                if other not in seen:
                    seen[other] = seen[node] + 1
                    frontier.append(other)
        return seen
    others = sorted((room for room in rooms if room != "R0"), key=lambda r: (distance[r], int(r[1:])))
    near = others[:max(chests, len(others) // 2)]
    chest_rooms = rng.sample(near, chests)
    rng.shuffle(chest_rooms)
    chest_of = {room: number for number, room in enumerate(chest_rooms, 1)}
    key_of: dict[str, int] = {}
    for room, number in sorted(chest_of.items(), key=lambda item: item[1]):
        from_chest = bfs(room)
        free = [r for r in others if r not in chest_of and r not in key_of]
        best = max(from_chest[r] for r in free)
        key_of[rng.choice([r for r in free if from_chest[r] == best])] = number
    return chest_of, key_of


def _attempt(seed: int, attempt: int, config: GeneratorConfig) -> World:
    dimension = config.dimension
    version = generator_version(dimension)
    rng = random.Random(f"{version}:{seed}:{attempt}" if dimension == 3 else f"{version}:{dimension}:{seed}:{attempt}")
    origin = (0,) * dimension
    positions: dict[str, Vec3] = {"R0": origin}
    room_at: dict[Vec3, str] = {origin: "R0"}
    occupied: set[Vec3] = {origin}
    used: dict[str, set[Vec3]] = {"R0": set()}
    corridors: list[tuple[str, str, tuple[Vec3, ...]]] = []
    connected: set[frozenset[str]] = set()

    def attach(source: str, target: str, cells: list[Vec3]) -> None:
        corridors.append((source, target, tuple(cells)))
        used[source].add(sub(cells[1], cells[0]))
        used[target].add(sub(cells[-2], cells[-1]))
        occupied.update(cells[1:-1])
        connected.add(frozenset((source, target)))

    tries = 0
    while len(positions) < config.rooms:
        tries += 1
        if tries > config.walk_tries * config.rooms:
            raise ValueError("tree growth exhausted its walk budget")
        source = rng.choice(sorted(positions))
        length = rng.randint(config.min_length, config.max_length)
        cells = _walk(rng, positions[source], used[source], occupied, room_at, used, source,
                      length, config.extent, close_loop=False, straightness=config.straightness)
        if cells is None:
            continue
        target = f"R{len(positions)}"
        positions[target] = cells[-1]
        room_at[cells[-1]] = target
        occupied.add(cells[-1])
        used[target] = set()
        attach(source, target, cells)

    loops = 0
    tries = 0
    while loops < config.loops and tries < config.walk_tries * max(1, config.loops):
        tries += 1
        source = rng.choice(sorted(positions))
        cells = _walk(rng, positions[source], used[source], occupied, room_at, used, source,
                      config.max_length, config.extent, close_loop=True, straightness=config.straightness)
        if cells is None or frozenset((source, room_at[cells[-1]])) in connected:
            continue
        attach(source, room_at[cells[-1]], cells)
        loops += 1
    if loops < config.loops:
        raise ValueError(f"only {loops} of {config.loops} loops could be closed")

    edges = []
    for index, (source, target, cells) in enumerate(corridors):
        if dimension == 3:
            twists = tuple(Twist(segment, rng.choice((-1, 1))) for segment in range(len(cells) - 1)
                           if rng.random() < config.twist_probability)
        else:
            # One of the world planes orthogonal to the segment, then a sense.
            twists = []
            for segment in range(len(cells) - 1):
                if rng.random() < config.twist_probability:
                    moving = next(k for k, x in enumerate(sub(cells[segment + 1], cells[segment])) if x)
                    free = [k for k in range(dimension) if k != moving]
                    planes = [(a, b) for a in free for b in free if a < b]
                    twists.append(Twist(segment, rng.choice((-1, 1)), rng.choice(planes)))
            twists = tuple(twists)
        edges.append(Edge(f"E{index}", source, target, Corridor(cells, twists)))

    # Quest placement: Key 1 in the room farthest from the start; chests on other
    # rooms, the last chest (artifact) nearest the start so homing stays short and
    # earlier chests are likely seen on the way to the key. A heuristic only.
    adjacency: dict[str, set[str]] = {room: set() for room in positions}
    for source, target, _ in corridors:
        adjacency[source].add(target)
        adjacency[target].add(source)
    distance = {"R0": 0}
    frontier = ["R0"]
    while frontier:
        node = frontier.pop(0)
        for other in sorted(adjacency[node]):
            if other not in distance:
                distance[other] = distance[node] + 1
                frontier.append(other)
    key_of: dict[str, int] = {}
    if config.quest == "chain":
        farthest = max(distance.values())
        key_room = rng.choice(sorted(room for room, d in distance.items() if d == farthest))
        candidates = sorted(room for room in positions if room not in ("R0", key_room))
        chest_rooms = rng.sample(candidates, config.chests)
        chest_rooms.sort(key=lambda room: (-distance[room], room))
        chest_of = {room: number for number, room in enumerate(chest_rooms, 1)}
    else:
        key_room = None
        chest_of, key_of = _scatter(rng, sorted(positions, key=lambda r: int(r[1:])), adjacency, distance,
                                    config.chests)

    labels = rng.sample([(a, m, o) for a in ADJECTIVES for m in MATERIALS for o in OBJECTS], config.rooms)
    # Drawn after everything else, so the three modes share geometry and quest.
    marked = set(positions)
    if config.landmarks != "all":
        others = sorted((room for room in positions if room != "R0"), key=lambda r: int(r[1:]))
        count = round(SPARSE_LANDMARK_FRACTION * config.rooms) if config.landmarks == "sparse" else 0
        marked = {"R0", *rng.sample(others, count)} if config.landmarks != "none" else set()
    rooms = tuple(Room(room, positions[room],
                       f"A chamber with a {a} {m} {o}." if room in marked else BARE_LANDMARK,
                       chest=chest_of.get(room), first_key=room == key_room, key=key_of.get(room))
                  for room, (a, m, o) in zip(sorted(positions, key=lambda r: int(r[1:])), labels, strict=True))
    suffix = ("" if config.size in (None, "XS") else f"-{config.size}") + \
        ("" if config.layout is None else f"-{config.layout}") + \
        ("" if config.landmarks == "all" else f"-{config.landmarks}") + \
        ("" if config.quest == "chain" else f"-{config.quest}") + \
        ("" if config.chest_labels == "numbered" else f"-{config.chest_labels}")
    world = World(rooms, tuple(edges), "R0", name=f"{version}-s{seed}{suffix}",
                  opened_chests_visible=config.landmarks != "none",
                  chest_labels_visible=config.chest_labels == "numbered")
    stats = world.corridor_stats()
    if stats["max"] > config.max_corridor_length or stats["mean"] > config.max_mean_length:
        raise ValueError(f"corridor lengths out of bounds (mean {stats['mean']:.2f}, max {stats['max']})")
    return world


def world_record(world: World) -> dict:
    # The scattered-quest key field is recorded only when set, so earlier world
    # records and hashes are unchanged.
    rooms = [{k: v for k, v in asdict(room).items() if not (k == "key" and v is None)}
             for room in world.rooms.values()]
    edges = [{"id": edge.id, "source": edge.source, "target": edge.target,
              "cells": [list(cell) for cell in edge.corridor.cells],
              "twists": [twist.record() for twist in edge.corridor.twists]}
             for edge in world.edges.values()]
    geometry = [[list(cell) for cell in edge.corridor.cells] for edge in world.edges.values()]
    hidden = {**({} if world.opened_chests_visible else {"opened_chests_visible": False}),
              **({} if world.chest_labels_visible else {"chest_labels_visible": False})}
    return {"name": world.name, "start": world.start, "rooms": rooms, "edges": edges, **hidden,
            "corridors": world.corridor_stats(), "geometry_hash": digest(geometry),
            "world_hash": digest({"rooms": rooms, "edges": edges, "start": world.start, **hidden})}


def generate_world(seed: int, config: GeneratorConfig = GeneratorConfig()) -> GeneratedWorld:
    if type(seed) is not int or seed < 0:
        raise ValueError("Generator seed must be a nonnegative integer")
    reasons = []
    for attempt in range(config.max_attempts):
        try:
            world = _attempt(seed, attempt, config)
        except ValueError as error:
            reasons.append(f"attempt {attempt}: {error}")
            continue
        record = {"generator_version": generator_version(config.dimension), "seed": seed, "attempt": attempt,
                  "config": asdict(config), **world_record(world)}
        return GeneratedWorld(world, seed, attempt, config, record)
    raise ValueError(f"Seed {seed} failed all {config.max_attempts} attempts: " + "; ".join(reasons))


def baseline_check(world: World, orientation: OrientationMode | None = None,
                   step_budget: int = 400) -> dict:
    """Evaluator-only solvability check with the exact-map reference agent."""
    orientation = default_orientation(world.dimension) if orientation is None else orientation
    environment = MazeEnvironment(world, EnvironmentConfig(orientation, step_budget=step_budget))
    agent = ExactMapAgent(world.dimension)
    observation = environment.observe()
    while not observation["done"]:
        observation = environment.step(agent.act(observation))
    report = environment.report()
    return {"outcome": report["outcome"], "moves": report["moves"], "steps": report["steps"],
            "recall_events": report["recall"]["eligible_events"],
            "recall_spl": report["recall"]["recall_spl"], "homing_spl": report["homing_spl"]}


def baseline_modes(dimension: int) -> tuple[OrientationMode, ...]:
    """Modes in which seed selection checks the baseline: Full and Global-up in
    three dimensions (Planar needs flat worlds), the single full mode in four."""
    return DIMENSION_MODES[dimension][:2]


def select_seeds(seed_start: int, count: int, config: GeneratorConfig = GeneratorConfig(), *,
                 max_scan: int | None = None, min_recall_events: int = 1) -> dict:
    """Scan seeds in order; keep those that generate and that the baseline solves
    with at least `min_recall_events` prospective-memory events. Every scanned
    seed is listed, so the selection can be audited and reproduced."""
    if type(seed_start) is not int or seed_start < 0 or type(count) is not int or count < 1:
        raise ValueError("Seed start must be nonnegative and count positive")
    max_scan = count * 4 if max_scan is None else max_scan
    accepted, rejected = [], []
    seed = seed_start
    while len(accepted) < count and seed < seed_start + max_scan:
        try:
            generated = generate_world(seed, config)
        except ValueError as error:
            rejected.append({"seed": seed, "reason": "generation_failed", "detail": str(error)[:200]})
            seed += 1
            continue
        checks = {mode.value: baseline_check(generated.world, mode) for mode in baseline_modes(config.dimension)}
        full = checks[default_orientation(config.dimension).value]
        if any(check["outcome"] != "success" for check in checks.values()):
            rejected.append({"seed": seed, "reason": "baseline_failed", "checks": checks})
        elif full["recall_events"] < min_recall_events:
            rejected.append({"seed": seed, "reason": "too_few_recall_events", "checks": checks})
        else:
            accepted.append({"seed": seed, "attempt": generated.attempt, "geometry_hash": generated.geometry_hash,
                             "world_hash": generated.record["world_hash"],
                             "corridors": generated.record["corridors"], "baseline": checks})
        seed += 1
    return {"generator_version": generator_version(config.dimension), "config": asdict(config), "seed_start": seed_start,
            "requested": count, "scanned": seed - seed_start, "min_recall_events": min_recall_events,
            "rule": ("accept iff generation succeeds, the exact-map baseline completes the quest in both "
                     "orientations, and it meets at least min_recall_events; no score of any model is used"
                     if config.dimension == 3 else
                     "accept iff generation succeeds, the exact-map baseline completes the quest in full-192, "
                     "and it meets at least min_recall_events; no score of any model is used"),
            "accepted": accepted, "rejected": rejected, "complete": len(accepted) == count}
