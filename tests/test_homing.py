from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from maze_bench.audit import audit_run
from maze_bench.baseline import ExactMapAgent
from maze_bench.environment import EnvironmentConfig, MazeEnvironment
from maze_bench.homing import BudgetedBackend, binary_p, binary_power, prepare, load_plan, run, analyze
from maze_bench.generator import GeneratorConfig, generate_world
from maze_bench.llm_runner import (MemoryConfig, replay_quest, run_homing_continuation,
                                   run_llm_episode)
from maze_bench.micro import micro_world
from maze_bench.providers import BackendError, Completion
from maze_bench.providers import ModelConfig
from maze_bench.resilience import AuditedCompletion
from dataclasses import asdict


class Scripted:
    def __init__(self, actions):
        self.actions = iter(actions)
        self.requests = []

    def metadata(self):
        return {"is_language_model": False, "backend": "scripted"}

    def complete(self, system, user, schema):
        self.requests.append({"system": system, "user": json.loads(user)})
        return Completion(json.dumps({"action": next(self.actions), "scratchpad": "same notes"}),
                          "scripted", cost_usd=.001)


def solved_script():
    env = MazeEnvironment(micro_world(), EnvironmentConfig(step_budget=200))
    agent = ExactMapAgent()
    actions, cut = [], None
    while not env.done:
        action = agent.act(env.observe())
        env.step(action)
        actions.append(action)
        if env.artifact and cut is None:
            cut = len(actions)
    return actions[:cut], actions[cut:]


class HomingTests(unittest.TestCase):
    def test_shared_prefix_continuations_have_identical_context_except_reminder(self):
        prefix_actions, home_actions = solved_script()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            report = run_llm_episode(MazeEnvironment(micro_world()), Scripted(prefix_actions),
                                     root / "prefix", stop_at_artifact=True)
            self.assertTrue(report["phase_complete"])
            self.assertFalse(report["complete"])
            original = (root / "prefix" / "trials.jsonl").read_bytes()
            backends = []
            for reminder, name in ((False, "control"), (True, "reminder")):
                backend = Scripted(home_actions)
                result = run_homing_continuation(root / "prefix", backend, root / name, reminder=reminder)
                self.assertEqual(result["environment"]["outcome"], "success")
                self.assertEqual(result["calls"], len(home_actions))
                self.assertEqual(audit_run(root / name)["status"], "passed")
                backends.append(backend)
            self.assertEqual((root / "prefix" / "trials.jsonl").read_bytes(), original)
            for control, reminder in zip(backends[0].requests, backends[1].requests, strict=True):
                landmark = reminder["user"].pop("persistent_initial_landmark")
                self.assertEqual(landmark, micro_world().rooms[micro_world().start].landmark)
                self.assertEqual(control, reminder)
                for forbidden in ("homing_diagnostics", "world_hash", "source_files", "pose"):
                    self.assertNotIn(forbidden, control["user"])

    def test_prefix_expiration_is_not_eligible_and_invalid_answers_replay(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "prefix"
            report = run_llm_episode(MazeEnvironment(micro_world(), EnvironmentConfig(step_budget=2)),
                                     Scripted([{"action": "declare_home"}] * 2), path, stop_at_artifact=True)
            self.assertTrue(report["complete"])
            self.assertEqual(audit_run(path)["status"], "passed")
            with self.assertRaises(ValueError):
                run_homing_continuation(path, Scripted([]), Path(temporary) / "bad", reminder=True)

    def test_tampered_context_and_report_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "quest"
            run_llm_episode(MazeEnvironment(micro_world(), EnvironmentConfig(step_budget=1)),
                             Scripted([{"action": "declare_home"}]), path)
            trial = path / "trials.jsonl"
            original = trial.read_text()
            row = json.loads(original)
            row["request"]["user"]["scratchpad"] = "injected"
            trial.write_text(json.dumps(row) + "\n")
            with self.assertRaisesRegex(ValueError, "context"):
                replay_quest(path)
            trial.write_text(original)
            report = json.loads((path / "report.json").read_text())
            report["homing_diagnostics"]["declaration_success"] = True
            (path / "report.json").write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError, "report"):
                replay_quest(path)

    def test_source_changes_prevent_continuations(self):
        prefix, _ = solved_script()
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)
            run_llm_episode(MazeEnvironment(micro_world()), Scripted(prefix), path / "prefix", stop_at_artifact=True)
            with patch("maze_bench.llm_runner.source_manifest", return_value={}):
                with self.assertRaisesRegex(ValueError, "unchanged source"):
                    run_homing_continuation(path / "prefix", Scripted([]), path / "bad", reminder=False)

    def test_final_home_arrival_is_not_a_new_decision_opportunity(self):
        prefix, home = solved_script()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run_llm_episode(MazeEnvironment(micro_world()), Scripted(prefix), root / "prefix", stop_at_artifact=True)
            report = run_homing_continuation(root / "prefix", Scripted(home[:-1]), root / "home",
                                             reminder=False, action_budget=len(home) - 1)
            self.assertEqual(report["environment"]["outcome"], "step_budget_expired")
            self.assertTrue(report["homing_diagnostics"]["reached_home_after_artifact"])
            self.assertEqual(report["homing_diagnostics"]["home_decision_opportunities"], 0)
            self.assertEqual(audit_run(root / "home")["status"], "passed")

    def test_exact_binary_power_and_randomized_plan_are_reproducible(self):
        self.assertEqual(binary_p(0, 0), 1)
        self.assertEqual(binary_p(5, 0), 1 / 32)
        self.assertEqual(binary_power(24, .2, .2, .2), 0)
        self.assertAlmostEqual(binary_power(24, .2, .6, .12), .830, places=3)
        self.assertLess(binary_power(24, .2, .6, 0), binary_power(24, .2, .6, .2))
        self.assertLessEqual(binary_power(24, .2, .2, .04), .05)
        with self.assertRaises(ValueError):
            binary_power(24, .2, .6, .3)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)
            first = prepare(path / "one", seeds=(2000, 2001))
            second = prepare(path / "two", seeds=(2000, 2001))
            self.assertEqual(first["cases"], second["cases"])
            self.assertEqual(load_plan(path / "one"), first)
            with self.assertRaises(FileExistsError):
                prepare(path / "one", seeds=(2000,))

    def test_whole_frozen_experiment_runs_and_audits_without_network(self):
        env = MazeEnvironment(generate_world(2000, GeneratorConfig(dimension=3)).world, EnvironmentConfig(step_budget=400))
        agent, actions = ExactMapAgent(), []
        while not env.done:
            action = agent.act(env.observe())
            env.step(action)
            actions.append(action)

        class DeterministicProvider:
            def __init__(self):
                self.calls = 0

            def metadata(self):
                return {"backend": "scripted-lm", "is_language_model": True,
                        **asdict(ModelConfig("openai/gpt-5.6-luna", "medium", 4096))}

            def complete(self, system, user, schema):
                self.calls += 1
                step = json.loads(user)["current_observation"]["step"]
                return Completion(json.dumps({"action": actions[step], "scratchpad": "notes"}),
                                  "openai/gpt-5.6-luna", cost_usd=.001, response_id=f"fake-{self.calls}")

        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "experiment"
            prepare(path, seeds=(2000,), split="dev")
            with patch("maze_bench.homing.OpenRouterResponsesBackend", return_value=DeterministicProvider()), \
                    patch("maze_bench.homing.load_env_file") as credential:
                report = run(path)
                credential.assert_called_once()
            self.assertTrue(report["complete"])
            self.assertEqual(report["paired_seeds"], 1)
            self.assertEqual(report["primary"]["delta"], 0)
            self.assertEqual(report["conclusion"], "descriptive_only_no_confirmatory_inference")
            self.assertEqual(audit_run(path)["status"], "passed")
            self.assertEqual(analyze(path)["calls"], report["calls"])
            with self.assertRaises(FileExistsError), patch("maze_bench.homing.load_env_file") as credential:
                run(path)
                credential.assert_not_called()


class BudgetTests(unittest.TestCase):
    def test_cost_guard_never_resamples_or_hides_a_received_answer(self):
        backend = Scripted([{"action": "declare_home"}] * 10)
        guard = BudgetedBackend(backend, .062, .06)
        guard.complete("s", "{}", {})
        guard.complete("s", "{}", {})
        guard.complete("s", "{}", {})
        with self.assertRaises(BackendError):
            guard.complete("s", "{}", {})
        self.assertEqual(len(backend.requests), 3)
        self.assertAlmostEqual(guard.known, .003)

    def test_missing_usage_returns_answer_but_blocks_next_call(self):
        class NoCost(Scripted):
            def complete(self, *args):
                return replace(super().complete(*args), cost_usd=None)
        guard = BudgetedBackend(NoCost([{"action": "declare_home"}]), .30)
        self.assertIsNone(guard.complete("s", "{}", {}).cost_usd)
        self.assertTrue(guard.blocked)
        self.assertEqual(guard.held, .06)
        with self.assertRaises(BackendError):
            guard.complete("s", "{}", {})

    def test_transport_error_retains_reservation_and_input_limit_is_local(self):
        backend = Scripted([])
        guard = BudgetedBackend(backend, .30, max_input_bytes=5)
        with self.assertRaises(BackendError):
            guard.complete("too long", "{}", {})
        self.assertEqual(len(backend.requests), 0)
        guard = BudgetedBackend(backend, .30)
        with self.assertRaises(StopIteration):
            guard.complete("s", "{}", {})
        self.assertTrue(guard.blocked)
        self.assertEqual(guard.held, .06)

    def test_successful_retry_still_reserves_unknown_prior_attempt_cost(self):
        class Retried(Scripted):
            def complete(self, *args):
                result = super().complete(*args)
                return AuditedCompletion(**result.record(), transport_attempts=(
                    {"status": "transport_error"}, {"status": "received"}))
        guard = BudgetedBackend(Retried([{"action": "declare_home"}]), .30)
        guard.complete("s", "{}", {})
        self.assertAlmostEqual(guard.held, .02)
        self.assertAlmostEqual(guard.known, .001)
