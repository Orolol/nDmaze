"""Validated embedded graphs. Node and edge identities are engine-private."""

from collections import deque
from dataclasses import dataclass

from .corridors import Corridor
from .geometry import Vec3

Vec = tuple[int, ...]


@dataclass(frozen=True)
class Room:
    id: str
    position: Vec3 | Vec
    landmark: str
    chest: int | None = None
    first_key: bool = False
    # Scattered quest only: the key lying in this room, picked up on entry.
    key: int | None = None


@dataclass(frozen=True)
class Edge:
    id: str
    source: str
    target: str
    corridor: Corridor

    def other(self, node: str) -> str:
        if node not in (self.source, self.target):
            raise ValueError("Node is not an endpoint")
        return self.target if node == self.source else self.source


class World:
    def __init__(self, rooms: tuple[Room, ...], edges: tuple[Edge, ...], start: str,
                 *, name: str, opened_chests_visible: bool = True, chest_labels_visible: bool = True):
        self.name = name
        # False: chests are shown without their number ("Chest"); the matching
        # key is found only by trying to open them.
        self.chest_labels_visible = chest_labels_visible
        # False: an opened chest disappears from observations, so its room
        # becomes indistinguishable from the others (landmark mode "none").
        self.opened_chests_visible = opened_chests_visible
        self.rooms = {room.id: room for room in rooms}
        self.edges = {edge.id: edge for edge in edges}
        self.start = start
        if not rooms or len(self.rooms) != len(rooms) or len(self.edges) != len(edges):
            raise ValueError("Room and edge IDs must be unique; world must not be empty")
        if start not in self.rooms:
            raise ValueError("Start is not a room")
        if len({room.position for room in rooms}) != len(rooms):
            raise ValueError("Rooms must have distinct coordinates")
        self.dimension = len(rooms[0].position)
        for room in rooms:
            if len(room.position) != self.dimension or self.dimension not in (3, 4) \
                    or any(type(n) is not int for n in room.position):
                raise ValueError("Room coordinates must be integer triples" if self.dimension == 3
                                 else "Room coordinates must be integer triples or 4-tuples of one dimension")
            if room.chest is not None and (type(room.chest) is not int or room.chest < 1):
                raise ValueError("Chest number must be a positive integer")
        chests = [room.chest for room in rooms if room.chest is not None]
        if not chests or sorted(chests) != list(range(1, len(chests) + 1)):
            raise ValueError("Chest numbers must be unique and contiguous from 1")
        keys = [room.key for room in rooms if room.key is not None]
        # Chain quest: Key 1 lies in one room, every chest holds the next key.
        # Scattered quest: every key lies in its own room, chests open in any order.
        self.quest_mode = "scattered" if keys else "chain"
        if self.quest_mode == "chain" and sum(room.first_key for room in rooms) != 1:
            raise ValueError("Exactly one room must contain the first key")
        if self.quest_mode == "scattered":
            if any(room.first_key for room in rooms) or sorted(keys) != sorted(chests):
                raise ValueError("A scattered quest needs exactly one key per chest and no first key")
            if any(room.key is not None and room.key == room.chest for room in rooms):
                raise ValueError("A key may not lie in the room of its own chest")
            if self.rooms[start].key is not None:
                raise ValueError("No key may lie in the starting chamber")
        self.key_rooms = {room.key: room.id for room in rooms if room.key is not None}
        self.chest_count = len(chests)
        self.chest_rooms = {room.chest: room.id for room in rooms if room.chest is not None}
        self.adjacency: dict[str, list[Edge]] = {room.id: [] for room in rooms}
        occupied = {room.position for room in rooms}
        for edge in edges:
            if edge.source == edge.target or edge.source not in self.rooms or edge.target not in self.rooms:
                raise ValueError("Edges must connect two different existing rooms")
            if edge.corridor.dimension != self.dimension:
                raise ValueError("Corridors must have the dimension of the rooms")
            if (edge.corridor.cells[0] != self.rooms[edge.source].position or
                    edge.corridor.cells[-1] != self.rooms[edge.target].position):
                raise ValueError("Corridor endpoints do not match room coordinates")
            interior = set(edge.corridor.cells[1:-1])
            if occupied & interior:
                raise ValueError("Corridor interiors may not intersect corridors or rooms")
            occupied.update(interior)
            self.adjacency[edge.source].append(edge)
            self.adjacency[edge.target].append(edge)
        for node, incident in self.adjacency.items():
            directions = [edge.corridor.exit_direction(node == edge.target) for edge in incident]
            if len(set(directions)) != len(directions):
                raise ValueError("Two exits cannot have the same direction in a room")
        if any(self.distance(start, node) is None for node in self.rooms):
            raise ValueError("World must be connected")

    def distance(self, source: str, target: str, allowed: set[str] | None = None) -> int | None:
        """Unweighted shortest path: one corridor traversal costs one move action."""
        frontier = deque([(source, 0)])
        seen = {source}
        while frontier:
            node, distance = frontier.popleft()
            if node == target:
                return distance
            for edge in self.adjacency[node]:
                if allowed is not None and edge.id not in allowed:
                    continue
                other = edge.other(node)
                if other not in seen:
                    seen.add(other)
                    frontier.append((other, distance + 1))
        return None

    def corridor_stats(self) -> dict:
        lengths = sorted(edge.corridor.length for edge in self.edges.values())
        return {"unit_lengths": lengths, "mean": sum(lengths) / len(lengths), "max": max(lengths)}
