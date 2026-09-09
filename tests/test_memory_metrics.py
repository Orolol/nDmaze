import unittest

from maze_bench.environment import EnvironmentConfig, MazeEnvironment
from maze_bench.memory import BoundedMemory, system_prompt
from maze_bench.metrics import RecallEvent, recall_report, spl
from maze_bench.micro import micro_world


class MemoryTests(unittest.TestCase):
    def test_character_limit_is_unicode_code_points_and_overflow_is_atomic(self):
        memory = BoundedMemory("instructions", max_chars=4)
        memory.update_scratchpad("é🙂中a")
        with self.assertRaises(ValueError):
            memory.update_scratchpad("é🙂中ab")
        self.assertEqual(memory.scratchpad, "é🙂中a")

    def test_only_last_k_interactions_survive_without_reasoning(self):
        environment = MazeEnvironment(micro_world())
        memory = BoundedMemory(system_prompt(EnvironmentConfig()), last_k=2)
        for _ in range(3):
            observation = environment.step(None)
            memory.record({"action": "invalid", "reasoning": "Do not retain this"}, observation)
        context = memory.context(observation)
        self.assertEqual([entry["observation"]["step"] for entry in context["last_interactions"]], [2, 3])
        self.assertNotIn("reasoning", context["last_interactions"][0]["action"])
        context["last_interactions"][0]["observation"]["inventory"]["keys"].append(99)
        self.assertEqual(memory.context(observation)["last_interactions"][0]["observation"]["inventory"]["keys"], [])

    def test_zero_history_and_zero_scratchpad(self):
        memory = BoundedMemory("instructions", last_k=0, max_chars=0)
        observation = MazeEnvironment(micro_world()).observe()
        memory.record({}, observation)
        self.assertEqual(memory.context(observation)["last_interactions"], [])
        with self.assertRaises(ValueError):
            memory.update_scratchpad("a")


class MetricTests(unittest.TestCase):
    def test_spl_success_failure_shortcuts_and_zero_distance(self):
        self.assertEqual(spl(True, 4, 8), 0.5)
        self.assertEqual(spl(False, 4, 8), 0)
        self.assertEqual(spl(True, 4, 2), 1)
        self.assertEqual(spl(True, 0, 0), 1)
        self.assertEqual(spl(True, 0, 1), 0)
        self.assertEqual(spl(False, 0, 0), 0)

    def test_macro_average_keeps_failures_and_no_event_is_undefined(self):
        success = RecallEvent.create(1, 2, 2, 1, 3)
        success.travelled = 4
        success.success = True
        success.end_reason = "opened"
        failure = RecallEvent.create(2, 5, 2, 1, 3)
        failure.travelled = 2
        failure.end_reason = "budget_expired"
        report = recall_report([success, failure])
        self.assertEqual(report["recall_spl"], 0.25)
        self.assertEqual(report["recall_success"], 0.5)
        self.assertAlmostEqual(report["micro_path_ratio"], 4 / 6)
        self.assertIsNone(recall_report([])["recall_spl"])

    def test_zero_distance_still_allows_open(self):
        self.assertEqual(RecallEvent.create(1, 0, 0, 0, 3).action_budget, 1)


if __name__ == "__main__":
    unittest.main()
