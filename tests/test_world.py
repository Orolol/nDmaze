import unittest

from maze_bench.corridors import Corridor
from maze_bench.micro import SCENARIOS, micro_world
from maze_bench.world import Edge, Room, World


class WorldTests(unittest.TestCase):
    def test_micro_geometry_is_shared_and_lengths_bounded(self):
        first, second = (micro_world(scenario) for scenario in SCENARIOS)
        self.assertEqual(first.rooms, second.rooms)
        self.assertEqual(len(first.rooms), 10)
        for key, edge in first.edges.items():
            self.assertEqual(edge.corridor.cells, second.edges[key].corridor.cells)
        self.assertLessEqual(first.corridor_stats()["mean"], 6)
        self.assertLessEqual(first.corridor_stats()["max"], 12)

    def test_intersecting_corridor_interiors_are_rejected(self):
        rooms = (Room("a", (-1, 0, 0), "a", first_key=True),
                 Room("b", (1, 0, 0), "b", chest=1),
                 Room("c", (0, -1, 0), "c"), Room("d", (0, 1, 0), "d"))
        edges = (Edge("ab", "a", "b", Corridor(((-1, 0, 0), (0, 0, 0), (1, 0, 0)))),
                 Edge("cd", "c", "d", Corridor(((0, -1, 0), (0, 0, 0), (0, 1, 0)))))
        with self.assertRaisesRegex(ValueError, "interiors"):
            World(rooms, edges, "a", name="crossing")

    def test_a_corridor_may_not_pass_through_another_room(self):
        rooms = (Room("a", (0, 0, 0), "a", first_key=True),
                 Room("b", (2, 0, 0), "b", chest=1), Room("c", (1, 0, 0), "c"))
        edge = Edge("ab", "a", "b", Corridor(((0, 0, 0), (1, 0, 0), (2, 0, 0))))
        with self.assertRaisesRegex(ValueError, "interiors"):
            World(rooms, (edge,), "a", name="room-crossing")

    def test_disconnected_world_is_rejected(self):
        rooms = (Room("a", (0, 0, 0), "a", first_key=True), Room("b", (1, 0, 0), "b", chest=1))
        with self.assertRaisesRegex(ValueError, "connected"):
            World(rooms, (), "a", name="disconnected")

    def test_endpoint_mismatch_is_rejected(self):
        rooms = (Room("a", (0, 0, 0), "a", first_key=True), Room("b", (2, 0, 0), "b", chest=1))
        edge = Edge("ab", "a", "b", Corridor(((0, 0, 0), (1, 0, 0))))
        with self.assertRaisesRegex(ValueError, "endpoints"):
            World(rooms, (edge,), "a", name="mismatch")


if __name__ == "__main__":
    unittest.main()
