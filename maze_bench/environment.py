"""Stateful quest environment. Only observe()/step() outputs are agent-visible."""

from dataclasses import dataclass
from enum import StrEnum
from math import isfinite

from . import __version__
from .corridors import DIMENSION_MODES, OrientationMode, traverse
from .geometry import LOCAL_DIRECTIONS, Pose
from .metrics import RecallEvent, recall_report, spl
from .ndgeometry import AXIS_NAMES, Frame, NdPose, axis_name
from .renderer import (ND_RENDERER_VERSION, QUALITATIVE_ND_RENDERER_VERSION, QUALITATIVE_RENDERER_VERSION,
                       RENDERER_VERSION, nd_render, render)

# Exit listing order above three dimensions: each axis, then its opposite.
ND_LOCAL_DIRECTIONS = tuple(name for k in range(len(AXIS_NAMES)) for name in (axis_name(k), axis_name(k, -1)))
from .world import Edge, World


class OdometryMode(StrEnum):
    EXACT = "exact"
    TOPOLOGY_ONLY = "topology-only"
    # Rotations exact, distances reported only as short (1-2), some (3-4) or long (5+).
    QUALITATIVE = "qualitative"


@dataclass(frozen=True)
class EnvironmentConfig:
    orientation: OrientationMode = OrientationMode.FULL_24
    odometry: OdometryMode = OdometryMode.EXACT
    step_budget: int = 200
    recall_beta: float = 3.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "orientation", OrientationMode(self.orientation))
        object.__setattr__(self, "odometry", OdometryMode(self.odometry))
        if type(self.step_budget) is not int or self.step_budget < 1:
            raise ValueError("Step budget must be a positive integer")
        if not isfinite(self.recall_beta) or self.recall_beta < 1:
            raise ValueError("Recall beta must be finite and at least 1")


class MazeEnvironment:
    def __init__(self, world: World, config: EnvironmentConfig = EnvironmentConfig()):
        self.world, self.config = world, config
        self.dimension = world.dimension
        if config.orientation not in DIMENSION_MODES[self.dimension]:
            raise ValueError(f"{config.orientation.value} is not available in a {self.dimension}-dimensional world")
        if config.orientation == OrientationMode.PLANAR:
            if any(cell[2] != 0 or edge.corridor.twists
                   for edge in world.edges.values() for cell in edge.corridor.cells):
                raise ValueError("Planar requires planar geometry without twists")
        self.node = world.start
        start = world.rooms[self.node].position
        self.pose = Pose(start) if self.dimension == 3 else NdPose(start, Frame.identity(self.dimension))
        self.steps = 0
        self.invalid_actions = 0
        self.moves = 0
        self.travelled_units = 0
        self.keys: set[int] = set()
        self.acquired_keys: set[int] = set()
        self.opened_chests: set[int] = set()
        self.artifact = False
        self.traversed_edges: set[str] = set()
        self.observed_edges: set[str] = set()
        self.observed_chests: set[int] = set()
        self.recall_events: list[RecallEvent] = []
        self.homing_shortest: int | None = None
        self.homing_travelled = 0
        self.done = False
        self.outcome: str | None = None
        self._events: list[str] = []
        self._traversal: str | None = None
        self._enter_room()

    def _gain_key(self, key: int) -> None:
        if key in self.acquired_keys:
            return
        self.keys.add(key)
        self.acquired_keys.add(key)
        self._events.append(f"You acquire Key {key}.")
        if key in self.observed_chests:
            target = self.world.chest_rooms[key]
            shortest = self.world.distance(self.node, target, self.traversed_edges)
            observed = self.world.distance(self.node, target, self.observed_edges)
            if shortest is None or observed is None:
                raise AssertionError("A previously visited chest must be reachable on known edges")
            self.recall_events.append(RecallEvent.create(key, self.steps, shortest, observed,
                                                        self.config.recall_beta))

    def _enter_room(self) -> None:
        room = self.world.rooms[self.node]
        # A chest first seen on this arrival is not a prospective-memory event.
        if room.first_key:
            self._gain_key(1)
        if room.key is not None:
            self._gain_key(room.key)
        self.observed_edges.update(edge.id for edge in self.world.adjacency[self.node])
        if room.chest is not None:
            self.observed_chests.add(room.chest)

    def _exits(self) -> list[tuple[str, Edge]]:
        frame = self.pose.orientation if self.dimension == 3 else self.pose.frame
        order = LOCAL_DIRECTIONS if self.dimension == 3 else ND_LOCAL_DIRECTIONS
        exits = [(frame.local_name(edge.corridor.exit_direction(self.node == edge.target)), edge)
                 for edge in self.world.adjacency[self.node]]
        return sorted(exits, key=lambda item: order.index(item[0]))

    def observe(self) -> dict:
        room = self.world.rooms[self.node]
        objects = []
        if room.chest is not None and (self.world.opened_chests_visible or room.chest not in self.opened_chests):
            objects.append({"id": 1, "label": f"Chest {room.chest}" if self.world.chest_labels_visible else "Chest",
                            "state": "open" if room.chest in self.opened_chests else "closed"})
        return {
            "step": self.steps,
            "inventory": {"keys": sorted(self.keys), "artifact": self.artifact},
            "observation": {
                "landmark": room.landmark,
                "exits": [{"id": index, "direction": direction}
                          for index, (direction, _) in enumerate(self._exits(), 1)],
                "objects": objects,
                "events": list(self._events),
            },
            "traversal": self._traversal,
            "done": self.done,
            "outcome": self.outcome,
        }

    def _invalid(self, error: str) -> None:
        self.invalid_actions += 1
        self._events.append(error)

    def _move(self, exit_id: object) -> None:
        exits = self._exits()
        if type(exit_id) is not int or not 1 <= exit_id <= len(exits):
            self._invalid("Invalid action: exit must identify a currently visible exit.")
            return
        edge = exits[exit_id - 1][1]
        traversal = traverse(edge.corridor, self.pose, reverse=self.node == edge.target,
                             mode=self.config.orientation)
        self.pose = traversal.pose
        self.node = edge.other(self.node)
        self.traversed_edges.add(edge.id)
        self.moves += 1
        self.travelled_units += edge.corridor.length
        for event in self.recall_events:
            if event.active:
                event.travelled += 1
        if self.artifact:
            self.homing_travelled += 1
        if self.config.odometry != OdometryMode.TOPOLOGY_ONLY:
            self._traversal = (render if self.dimension == 3 else nd_render)(
                traversal.primitives, qualitative=self.config.odometry == OdometryMode.QUALITATIVE)
        self._enter_room()

    def _open(self, object_id: object) -> None:
        chest = self.world.rooms[self.node].chest
        if type(object_id) is not int or object_id != 1 or chest is None:
            self._invalid("Invalid action: object must identify a currently visible chest.")
        elif chest in self.opened_chests:
            self._invalid("Invalid action: this chest is already open.")
        elif chest not in self.keys:
            self._invalid("Invalid action: you do not hold the matching key.")
        else:
            self.keys.remove(chest)
            self.opened_chests.add(chest)
            self._events.append(f"You open Chest {chest}.")
            for event in self.recall_events:
                if event.active and event.chest == chest:
                    event.success = True
                    event.end_reason = "opened"
            if self.world.quest_mode == "chain" and chest < self.world.chest_count:
                self._gain_key(chest + 1)
            elif self.world.quest_mode == "scattered" and len(self.opened_chests) < self.world.chest_count:
                pass
            else:
                self.artifact = True
                self.homing_shortest = self.world.distance(self.node, self.world.start)
                self._events.append("You acquire the Artifact. Return to your starting chamber and declare home.")

    def _finish(self, outcome: str) -> None:
        self.done = True
        self.outcome = outcome
        for event in self.recall_events:
            if event.active:
                event.end_reason = "episode_ended"

    def step(self, action: object) -> dict:
        if self.done:
            raise RuntimeError("Episode has ended")
        self.steps += 1
        self._events = []
        self._traversal = None
        for event in self.recall_events:
            if event.active:
                event.actions += 1
        if not isinstance(action, dict) or type(action.get("action")) is not str:
            self._invalid("Invalid action: expected a structured action object.")
        elif action["action"] == "move" and set(action) == {"action", "exit"}:
            self._move(action["exit"])
        elif action["action"] == "open" and set(action) == {"action", "object"}:
            self._open(action["object"])
        elif action == {"action": "declare_home"}:
            if not self.artifact:
                self._invalid("Invalid action: acquire the Artifact before declaring home.")
            else:
                self._finish("success" if self.node == self.world.start else "wrong_home")
        else:
            self._invalid("Invalid action: unsupported action or fields.")
        for event in self.recall_events:
            if event.active and event.actions >= event.action_budget:
                event.end_reason = "budget_expired"
        if not self.done and self.steps >= self.config.step_budget:
            self._finish("step_budget_expired")
        return self.observe()

    def report(self) -> dict:
        """Evaluator-only data: never inject this report into agent context."""
        return {
            "engine_version": __version__,
            "scenario": self.world.name,
            "renderer_version": (
                (QUALITATIVE_RENDERER_VERSION if self.dimension == 3 else QUALITATIVE_ND_RENDERER_VERSION)
                if self.config.odometry == OdometryMode.QUALITATIVE
                else RENDERER_VERSION if self.dimension == 3 else ND_RENDERER_VERSION),
            "orientation": self.config.orientation.value,
            "odometry": self.config.odometry.value,
            "aliasing": "low",
            "step_budget": self.config.step_budget,
            "recall_beta": self.config.recall_beta,
            "path_cost": "corridor_moves",
            "recall_action_budget_rule": "ceil(beta * shortest_known_path) + 1",
            "homing_reference": "full_graph_at_artifact_acquisition",
            "steps": self.steps,
            "moves": self.moves,
            "travelled_units": self.travelled_units,
            "invalid_action_rate": self.invalid_actions / self.steps if self.steps else 0.0,
            "done": self.done,
            "outcome": self.outcome,
            "quest_completion": len(self.opened_chests) / self.world.chest_count,
            # Like recall metrics, homing is null (not 0) when no homing phase ever started.
            "homing_spl": (spl(self.outcome == "success", self.homing_shortest, self.homing_travelled)
                           if self.homing_shortest is not None else None),
            "homing_shortest": self.homing_shortest,
            "homing_travelled": self.homing_travelled,
            "corridors": self.world.corridor_stats(),
            "recall": recall_report(self.recall_events),
        }
