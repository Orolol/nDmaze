"""Exact-odometry reference agent; input is strictly the public observation.

This baseline has an unbounded structured map. It is a functional ceiling, not
a memory-matched competitor for bounded-scratchpad language models.
"""

from collections import deque

from .geometry import Pose, Vec3, integrate, neg
from .ndgeometry import NdPose, nd_integrate
from .renderer import nd_parse, parse


class ExactMapAgent:
    def __init__(self, dimension: int = 3):
        self.dimension = dimension
        self.pose = Pose() if dimension == 3 else NdPose.initial(dimension)
        self.start = self.pose.position
        self.exits: dict[Vec3, tuple[Vec3, ...]] = {}
        self.links: dict[tuple[Vec3, Vec3], Vec3] = {}
        self.chests: dict[int, Vec3] = {}
        # Unlabeled chests: positions seen, positions opened, and for each
        # position the keys already tried there without success.
        self.unknown_chests: set[Vec3] = set()
        self.opened: set[Vec3] = set()
        self.tried: dict[Vec3, set[int]] = {}
        self.pending_open: tuple[Vec3, frozenset[int]] | None = None
        self.pending_move: tuple[Vec3, Vec3] | None = None
        self.last_step = -1

    @property
    def _frame(self):
        return self.pose.orientation if self.dimension == 3 else self.pose.frame

    def _path(self, target: Vec3 | None = None) -> list[Vec3] | None:
        """BFS to a target or the nearest room with an unexplored exit."""
        frontier = deque([(self.pose.position, [])])
        seen = {self.pose.position}
        while frontier:
            node, directions = frontier.popleft()
            unknown = [direction for direction in self.exits[node] if (node, direction) not in self.links]
            if node == target or (target is None and unknown):
                return directions + ([unknown[0]] if target is None else [])
            for direction in self.exits[node]:
                other = self.links.get((node, direction))
                if other is not None and other not in seen:
                    seen.add(other)
                    frontier.append((other, directions + [direction]))
        return None

    def act(self, observation: dict) -> dict:
        if observation["done"]:
            raise ValueError("Cannot act in a completed episode")
        if observation["step"] <= self.last_step:
            raise ValueError("Each observation must be processed once, in order")
        self.last_step = observation["step"]
        if self.pending_move is not None:
            if observation["traversal"] is None:
                raise ValueError("ExactMapAgent requires exact traversal odometry")
            if self.dimension == 3:
                self.pose = integrate(self.pose, parse(observation["traversal"]))
            else:
                self.pose = nd_integrate(self.pose, nd_parse(observation["traversal"]))
            source, direction = self.pending_move
            self.links[source, direction] = self.pose.position
            self.links[self.pose.position, neg(self._frame.direction("forward"))] = source
            self.pending_move = None
        local = observation["observation"]
        if self.pending_open is not None:
            # Learn from the last attempt on an unlabeled chest.
            position, held = self.pending_open
            opened = [event for event in local["events"] if event.startswith("You open Chest ")]
            if opened:
                self.chests[int(opened[0].removeprefix("You open Chest ").rstrip("."))] = position
                self.opened.add(position)
            else:
                self.tried.setdefault(position, set()).update(held)
            self.pending_open = None
        visible_exits = {self._frame.direction(exit_["direction"]): exit_["id"]
                         for exit_ in local["exits"]}
        # Break exploration/BFS ties in the reconstructed initial frame. Local
        # exit numbering changes with roll and would otherwise change the route
        # even for a perfect integrator, confounding the orientation comparison.
        self.exits[self.pose.position] = tuple(sorted(visible_exits))
        keys = observation["inventory"]["keys"]
        for object_ in local["objects"]:
            if object_["label"] == "Chest":
                position = self.pose.position
                if object_["state"] == "open":
                    self.opened.add(position)
                    continue
                self.unknown_chests.add(position)
                if set(keys) - self.tried.get(position, set()):
                    self.pending_open = (position, frozenset(keys))
                    return {"action": "open", "object": object_["id"]}
                continue
            chest = int(object_["label"].removeprefix("Chest "))
            self.chests[chest] = self.pose.position
            if chest in keys and object_["state"] == "closed":
                return {"action": "open", "object": object_["id"]}
        if observation["inventory"]["artifact"]:
            if self.pose.position == self.start:
                return {"action": "declare_home"}
            path = self._path(self.start)
        else:
            # Known chests for held keys first, then unlabeled chests not yet
            # tried with the keys now held, then exploration. With one key and
            # labeled chests this is the original rule.
            targets = [self.chests[key] for key in keys if key in self.chests]
            if not targets and keys:
                targets = sorted(position for position in self.unknown_chests - self.opened
                                 if set(keys) - self.tried.get(position, set()))
            paths = [path for path in (self._path(target) for target in targets) if path is not None]
            path = min(paths, key=len) if paths else self._path()
        if not path:
            raise RuntimeError("No eligible target or unexplored exit remains")
        direction = path[0]
        self.pending_move = (self.pose.position, direction)
        return {"action": "move", "exit": visible_exits[direction]}
