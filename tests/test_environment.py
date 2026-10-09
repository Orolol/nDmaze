import unittest

from maze_bench.__main__ import run_demo
from maze_bench.corridors import Corridor, OrientationMode
from maze_bench.environment import EnvironmentConfig, MazeEnvironment, OdometryMode
from maze_bench.geometry import ORIENTATIONS, Pose, integrate
from maze_bench.micro import SCENARIOS, micro_world
from maze_bench.renderer import parse
from maze_bench.world import Edge, Room, World
from tests import test_geometry


def move_to(environment, node):
    exit_id = next(index for index, (_, edge) in enumerate(environment._exits(), 1)
                   if edge.other(environment.node) == node)
    return environment.step({"action": "move", "exit": exit_id})


class MicroTests(unittest.TestCase):
    def test_all_corridors_all_orientations(self):
        checker = test_geometry.CorridorTests()
        for scenario in SCENARIOS:
            world = micro_world(scenario)
            for edge in world.edges.values():
                for orientation in ORIENTATIONS:
                    with self.subTest(scenario=scenario, edge=edge.id, orientation=orientation):
                        checker.assert_reversible(edge.corridor, orientation)

    def test_four_conditions_both_micro_environments(self):
        for scenario in SCENARIOS:
            for orientation in (OrientationMode.FULL_24, OrientationMode.GLOBAL_UP):
                for odometry in OdometryMode:
                    with self.subTest(scenario=scenario, orientation=orientation, odometry=odometry):
                        environment = MazeEnvironment(micro_world(scenario), EnvironmentConfig(orientation, odometry))
                        transcript = run_demo(environment)
                        report = environment.report()
                        self.assertEqual(report["outcome"], "success")
                        self.assertEqual(report["recall"]["eligible_events"], 2)
                        self.assertEqual(report["recall"]["recall_success"], 1)
                        self.assertEqual(report["invalid_action_rate"], 0)
                        self.assertEqual(report["homing_spl"], 1)
                        if odometry == OdometryMode.TOPOLOGY_ONLY:
                            self.assertTrue(all(entry["observation"]["traversal"] is None for entry in transcript))
                        elif odometry == OdometryMode.QUALITATIVE:
                            texts = [entry["observation"]["traversal"] for entry in transcript[1:]
                                     if entry["action"]["action"] == "move"]
                            self.assertTrue(all(text and not any(ch.isdigit() for ch in text) for text in texts))
                        else:
                            pose = Pose()
                            for entry in transcript:
                                text = entry["observation"]["traversal"]
                                if text:
                                    pose = integrate(pose, parse(text))
                            self.assertEqual(pose, environment.pose)

    def test_observations_do_not_expose_engine_identifiers(self):
        environment = MazeEnvironment(micro_world())
        forbidden = {"position", "orientation", "node", "node_id", "edge", "target", "source", "cells", "twists"}

        def check(value):
            if isinstance(value, dict):
                self.assertFalse(forbidden & value.keys())
                for child in value.values():
                    check(child)
            elif isinstance(value, list):
                for child in value:
                    check(child)

        for entry in run_demo(environment):
            check(entry["observation"])

    def test_roll_relabels_exits_on_revisit(self):
        environment = MazeEnvironment(micro_world())
        for node in ("B", "C"):
            move_to(environment, node)
        first = environment.observe()["observation"]
        orientation = environment.pose.orientation
        for node in ("D", "A", "B", "C"):
            move_to(environment, node)
        second = environment.observe()["observation"]
        self.assertEqual(first["landmark"], second["landmark"])
        self.assertEqual(orientation.forward, environment.pose.orientation.forward)
        self.assertNotEqual(orientation.up, environment.pose.orientation.up)
        self.assertNotEqual(first["exits"], second["exits"])


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.environment = MazeEnvironment(micro_world())

    def test_invalid_actions_cost_steps_without_changing_pose(self):
        original = self.environment.pose
        actions = (None, [], {}, {"action": "move", "exit": True},
                   {"action": "move", "exit": 999}, {"action": "move", "exit": 1, "extra": 1},
                   {"action": "open", "object": 1}, {"action": "declare_home"})
        for step, action in enumerate(actions, 1):
            observation = self.environment.step(action)
            self.assertEqual(observation["step"], step)
            self.assertEqual(self.environment.pose, original)
        self.assertEqual(self.environment.invalid_actions, len(actions))
        self.assertEqual(self.environment.report()["invalid_action_rate"], 1)

    def test_invalid_step_can_exhaust_episode(self):
        environment = MazeEnvironment(micro_world(), EnvironmentConfig(step_budget=1))
        self.assertEqual(environment.step(None)["outcome"], "step_budget_expired")
        with self.assertRaises(RuntimeError):
            environment.step(None)

    def test_observation_cannot_mutate_state(self):
        observation = self.environment.observe()
        observation["inventory"]["keys"].append(99)
        observation["observation"]["events"].append("fake")
        self.assertNotIn(99, self.environment.keys)
        self.assertNotIn("fake", self.environment.observe()["observation"]["events"])

    def test_no_recall_event_without_prior_chest_encounter(self):
        for node in ("E", "F", "G"):
            move_to(self.environment, node)
        self.assertEqual(self.environment.keys, {1})
        self.assertEqual(self.environment.recall_events, [])
        self.assertIsNone(self.environment.report()["recall"]["recall_spl"])

    def test_recall_known_graph_is_frozen_and_observed_is_lower_bound(self):
        for node in ("B", "C", "D", "A", "E", "F", "G"):
            move_to(self.environment, node)
        event = self.environment.recall_events[0]
        self.assertEqual(event.shortest, 5)  # G F E A D C, actually traversed.
        self.assertEqual(event.observed_oracle_shortest, 1)  # G C is an oracle-known exit.
        self.assertEqual(event.travelled, 0)
        move_to(self.environment, "C")
        self.environment.step({"action": "open", "object": 1})
        self.assertEqual(event.shortest, 5)
        self.assertEqual(event.travelled, 1)
        self.assertEqual(event.score, 1)

    def test_recall_timeout_counts_invalid_actions_and_late_open_stays_failure(self):
        for node in ("B", "C", "G"):
            move_to(self.environment, node)
        event = self.environment.recall_events[0]
        self.assertEqual(event.action_budget, 4)  # Three action slots plus OPEN.
        for _ in range(event.action_budget):
            self.environment.step(None)
        self.assertEqual(event.end_reason, "budget_expired")
        move_to(self.environment, "C")
        self.environment.step({"action": "open", "object": 1})
        self.assertFalse(event.success)
        self.assertIn(1, self.environment.opened_chests)

    def test_open_on_final_allowed_action_succeeds(self):
        for node in ("B", "C", "G"):
            move_to(self.environment, node)
        event = self.environment.recall_events[0]
        self.environment.step(None)
        self.environment.step(None)
        move_to(self.environment, "C")
        self.environment.step({"action": "open", "object": 1})
        self.assertEqual(event.actions, event.action_budget)
        self.assertTrue(event.success)

    def test_episode_end_closes_active_events(self):
        environment = MazeEnvironment(micro_world(), EnvironmentConfig(step_budget=3))
        for node in ("B", "C", "G"):
            move_to(environment, node)
        self.assertEqual(environment.recall_events[0].end_reason, "episode_ended")
        self.assertEqual(environment.report()["recall"]["active_events"], 0)

    def test_home_requires_explicit_correct_declaration(self):
        # The demo's last declaration is intercepted to check the state at home.
        original_step = self.environment.step

        def intercept(action):
            if action == {"action": "declare_home"}:
                self.assertFalse(self.environment.done)
                self.assertEqual(self.environment.node, self.environment.world.start)
                move_to(self.environment, "B")
            return original_step(action)

        self.environment.step = intercept
        run_demo(self.environment)
        self.assertEqual(self.environment.outcome, "wrong_home")
        self.assertEqual(self.environment.report()["homing_spl"], 0)

    def test_planar_environment(self):
        world = World((Room("a", (0, 0, 0), "bowl", first_key=True),
                       Room("b", (1, 0, 0), "bell", chest=1)),
                      (Edge("ab", "a", "b", Corridor(((0, 0, 0), (1, 0, 0)))),), "a", name="planar")
        environment = MazeEnvironment(world, EnvironmentConfig(OrientationMode.PLANAR))
        move_to(environment, "b")
        environment.step({"action": "open", "object": 1})
        move_to(environment, "a")
        self.assertEqual(environment.step({"action": "declare_home"})["outcome"], "success")

    def test_key_colocated_with_unseen_chest_does_not_create_event(self):
        world = World((Room("a", (0, 0, 0), "bowl"),
                       Room("b", (1, 0, 0), "bell", chest=1, first_key=True)),
                      (Edge("ab", "a", "b", Corridor(((0, 0, 0), (1, 0, 0)))),), "a", name="colocated")
        environment = MazeEnvironment(world)
        move_to(environment, "b")
        self.assertEqual(environment.keys, {1})
        self.assertEqual(environment.recall_events, [])

    def test_starting_chest_is_an_eligible_future_target(self):
        world = World((Room("a", (0, 0, 0), "bowl", chest=1),
                       Room("b", (1, 0, 0), "bell", first_key=True)),
                      (Edge("ab", "a", "b", Corridor(((0, 0, 0), (1, 0, 0)))),), "a", name="home-chest")
        environment = MazeEnvironment(world)
        move_to(environment, "b")
        move_to(environment, "a")
        environment.step({"action": "open", "object": 1})
        self.assertEqual(environment.recall_events[0].score, 1)
        self.assertFalse(environment.done)
        environment.step({"action": "declare_home"})
        self.assertEqual(environment.report()["homing_spl"], 1)


if __name__ == "__main__":
    unittest.main()
