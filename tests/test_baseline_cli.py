from contextlib import redirect_stdout
from io import StringIO
import json
import unittest
from unittest.mock import patch

from maze_bench.__main__ import main
from maze_bench.baseline import ExactMapAgent
from maze_bench.corridors import OrientationMode
from maze_bench.environment import EnvironmentConfig, MazeEnvironment
from maze_bench.micro import SCENARIOS, micro_world


class BaselineTests(unittest.TestCase):
    def test_agent_solves_exact_conditions_from_public_observations(self):
        for scenario in SCENARIOS:
            routes = []
            for orientation in (OrientationMode.FULL_24, OrientationMode.GLOBAL_UP):
                with self.subTest(scenario=scenario, orientation=orientation):
                    environment = MazeEnvironment(micro_world(scenario), EnvironmentConfig(orientation))
                    agent = ExactMapAgent()
                    observation = environment.observe()
                    route = []
                    while not observation["done"]:
                        # A JSON roundtrip guarantees that no engine object is passed to the agent.
                        action = agent.act(json.loads(json.dumps(observation)))
                        self.assertEqual(agent.pose, environment.pose)
                        route.append(agent.pose.position)
                        observation = environment.step(action)
                    self.assertEqual(environment.outcome, "success")
                    self.assertEqual(environment.invalid_actions, 0)
                    self.assertIn(environment.world.rooms["J"].position, route)
                    routes.append(route)
            self.assertEqual(routes[0], routes[1], "A perfect integrator's route must not depend on roll")


class CLITests(unittest.TestCase):
    def test_demo_matrix(self):
        output = StringIO()
        with redirect_stdout(output):
            code = main(["demo", "--matrix"])
        self.assertEqual(code, 0)
        report = json.loads(output.getvalue())
        self.assertEqual(len(report["runs"]), 8)
        self.assertTrue(all(run["outcome"] == "success" for run in report["runs"]))

    def test_baseline_matrix(self):
        output = StringIO()
        with redirect_stdout(output):
            code = main(["baseline", "--matrix"])
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(output.getvalue())["runs"]), 4)

    def test_play_malformed_json_consumes_step(self):
        output = StringIO()
        with redirect_stdout(output), patch("sys.stdin", StringIO("not json\n")):
            code = main(["play", "--step-budget", "1"])
        self.assertEqual(code, 0)
        entries = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(entries[1]["step"], 1)
        self.assertEqual(entries[1]["outcome"], "step_budget_expired")
        self.assertEqual(entries[2]["evaluator_report"]["invalid_action_rate"], 1)


if __name__ == "__main__":
    unittest.main()
