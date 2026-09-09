from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from maze_bench.audit import read_rows, reference_pose
from maze_bench.geometry import Pose
from maze_bench.probes import pose_dict
from maze_bench.providers import BackendError, Completion, ModelConfig, OpenRouterResponsesBackend
from maze_bench.turn_probes import (ARMS, TURN_PROMPT, TURN_SCHEMA, ExactTurnBackend,
                                    TurnMemory, TurnPlan, make_episode)
from maze_bench.turn_runner import (analyze_turns, audit_turn_run, load_turn_report,
                                    replay_rows, resume_turns, run_turns)


class TurnProbeTests(unittest.TestCase):
    def test_frozen_plan_independent_reference_and_pairing(self):
        plan = TurnPlan()
        self.assertEqual(plan.manifest()["planned_calls"], 512)
        self.assertEqual(len(plan.episodes()), 32)
        self.assertEqual(plan.episodes(), plan.episodes())
        for seed in plan.seeds:
            episodes = [episode for episode in plan.episodes() if episode["seed"] == seed]
            self.assertEqual(len({episode["geometry_hash"] for episode in episodes}), 1)
            for mode in ("global-up", "full-24"):
                a, b = [episode for episode in episodes if episode["mode"] == mode]
                self.assertEqual(a["steps"], b["steps"])
            for episode in episodes:
                prefix = []
                for step in episode["steps"]:
                    prefix.append(step["trajectory"])
                    self.assertEqual(step["expected"], reference_pose("\n".join(prefix)))
                self.assertEqual(episode["steps"][-1]["expected"]["position"], [0, 0, 0])
        with self.assertRaises(ValueError):
            TurnPlan(seeds=(20000,))
        with self.assertRaises(ValueError):
            TurnPlan(last_k=-1)

    def test_public_memory_bounded_and_replay_no_old_scratchpads(self):
        steps = make_episode(200, "full-24", "bounded")["steps"]
        bounded, replay = TurnMemory("bounded", 4, 4000), TurnMemory("replay", 4, 4000)
        for step in steps[:7]:
            completion = {
                "status": "completed", "text": json.dumps({**pose_dict(Pose()), "scratchpad": f"note-{step['turn']}"})}
            bounded.accept(step, completion)
            replay.accept(step, completion)
        request = bounded.request(steps[7])
        context = json.loads(request["user"])
        self.assertEqual([entry["turn"] for entry in context["history"]], [4, 5, 6, 7])
        self.assertEqual(len(replay.history), 7)
        self.assertEqual(context["scratchpad"], "note-7")
        self.assertNotIn("note-6", request["user"])
        for forbidden in ("expected", "geometry", "private_route", "full-24", "s200", "fixture"):
            self.assertNotIn(forbidden, request["user"])
        self.assertEqual(request["system"], TURN_PROMPT)
        self.assertEqual(context["current"]["turn"], 8)
        context["history"][0]["estimate"]["position"][0] = 1000
        self.assertEqual(bounded.history[0]["estimate"]["position"], [0, 0, 0])

    def test_invalid_received_response_is_not_corrected_and_preserves_notes(self):
        memory = TurnMemory("bounded", 0, 2)
        step = make_episode(200, "full-24", "bounded")["steps"][0]
        answer = {**pose_dict(Pose()), "scratchpad": "é🙂"}
        estimate, error = memory.accept(step, {"status": "completed", "text": json.dumps(answer)})
        self.assertEqual(estimate, pose_dict(Pose()))  # deliberately wrong but valid
        self.assertIsNone(error)
        self.assertEqual(memory.scratchpad, "é🙂")  # Unicode points, not UTF-8 bytes
        for changed, status, expected_error in (
            ({**answer, "scratchpad": "abc"}, "completed", "scratchpad_overflow"),
            ({**answer, "forward": [True, 0, 0]}, "completed", "invalid_response"),
            ({**answer, "up": [1, 0, 0]}, "completed", "invalid_response"),
            ({**answer, "extra": 1}, "completed", "invalid_response"),
            (answer, "incomplete", "incomplete_response"),
        ):
            estimate, error = memory.accept(step, {"status": status, "text": json.dumps(changed)})
            self.assertIsNone(estimate)
            self.assertEqual(error, expected_error)
            self.assertEqual(memory.scratchpad, "é🙂")
            self.assertEqual(memory.history, [])

    def test_control_uses_only_current_movement_and_own_notes(self):
        for mode in ("global-up", "full-24"):
            memory, backend = TurnMemory("bounded", 0, 4000), ExactTurnBackend()
            for step in make_episode(200, mode, "bounded")["steps"]:
                request = memory.request(step)
                completion = backend.complete(request["system"], request["user"], TURN_SCHEMA)
                estimate, error = memory.accept(step, completion.record())
                self.assertEqual(estimate, step["expected"])
                self.assertIsNone(error)

    def test_exact_runner_audit_readonly_and_transcript_tampering(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            report = run_turns(TurnPlan(seeds=(200,), split="dev"), ExactTurnBackend(), directory, concurrency=4)
            self.assertEqual(report["received_responses"], 64)
            self.assertTrue(all(entry["pose_exact"] == 1 for entry in report["conditions"]))
            self.assertEqual(report["conclusion"], "mechanical_control_not_H1_evidence")
            before = {path.name: path.read_bytes() for path in directory.iterdir()}
            audit = audit_turn_run(directory)
            self.assertEqual(audit["public_contexts_reconstructed"], 64)
            self.assertEqual(before, {path.name: path.read_bytes() for path in directory.iterdir()})
            manifest, restored = load_turn_report(directory)
            self.assertEqual(restored, report)
            rows = read_rows(directory)
            for field, value in (("request", {"system": "bad", "user": "bad"}),
                                 ("turn", 2), ("scores", {}), ("scratchpad_after", "gold leaked")):
                changed = deepcopy(rows)
                changed[0][field] = value
                with self.assertRaises(ValueError):
                    replay_rows(manifest, changed)
            with self.assertRaises(ValueError):
                replay_rows(manifest, rows + [rows[0]])
            with self.assertRaises(FileExistsError):
                run_turns(TurnPlan(seeds=(200,), split="dev"), ExactTurnBackend(), directory)

    def test_partial_resume_preserves_received_wrong_answer_and_context(self):
        class Interrupted(ExactTurnBackend):
            calls = 0

            def complete(self, *args):
                self.calls += 1
                if self.calls == 6:
                    raise BackendError("simulated interruption")
                if self.calls == 1:
                    return Completion("{}", "exact-turn-control")
                return super().complete(*args)

        with tempfile.TemporaryDirectory() as temporary:
            source, target = Path(temporary) / "source", Path(temporary) / "target"
            with self.assertRaises(BackendError):
                run_turns(TurnPlan(seeds=(200,), split="dev"), Interrupted(), source)
            original = read_rows(source)
            self.assertEqual(len(original), 5)
            backend = ExactTurnBackend()
            with patch.object(backend, "complete", wraps=backend.complete) as call:
                report = resume_turns(source, backend, target, concurrency=2)
            self.assertEqual(call.call_count, 59)
            self.assertEqual(read_rows(target)[:5], original)
            self.assertEqual(report["response_errors"], 1)
            self.assertTrue(audit_turn_run(target)["complete"])
            self.assertEqual(audit_turn_run(target)["recovery_chain"][0]["inherited_trials"], 5)
            with self.assertRaises(ValueError):
                resume_turns(target, backend, Path(temporary) / "third")

    def test_inference_clusters_turns_by_seed_not_as_128_replicates(self):
        class PatternBackend(ExactTurnBackend):
            def metadata(self):
                return {"backend": "synthetic-LLM-fixture", "is_language_model": True}

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            report = run_turns(TurnPlan(), PatternBackend(), directory, concurrency=4)
            self.assertEqual(report["primary"]["n_seeds"], 8)
            self.assertEqual(report["primary"]["delta"], 0)
            self.assertEqual(report["conclusion"], "H1_not_established_by_this_experiment")
            manifest, _ = load_turn_report(directory)
            rows = read_rows(directory)
            # Coherent synthetic trajectories: force invalid answers only in Full-24;
            # reconstruct subsequent public contexts so inference is tested independently.
            states = {episode["id"]: TurnMemory(episode["policy"], 4, 4000) for episode in manifest["episodes"]}
            episodes = {episode["id"]: episode for episode in manifest["episodes"]}
            for row in rows:
                key = row["episode_id"]
                step = episodes[key]["steps"][row["turn"] - 1]
                state = states[key]
                row["request"] = state.request(step)
                if episodes[key]["mode"] == "full-24":
                    row["completion"]["text"] = "{}"
                estimate, row["response_error"] = state.accept(step, row["completion"])
                from maze_bench.turn_probes import score_turn
                row["scores"] = score_turn(estimate, step["expected"])
                row["scratchpad_after"] = state.scratchpad
            positive = analyze_turns(manifest, rows)
            self.assertEqual(positive["primary"]["delta"], 1)
            self.assertEqual(positive["conclusion"], "H1_supported_conditional_on_this_fixed_fixture_family")
            incomplete = analyze_turns(manifest, rows[:-1])
            self.assertEqual(incomplete["conclusion"], "incomplete_no_inference")

    def test_call_cap_prevents_network_and_stateless_body_does_not_link_calls(self):
        with tempfile.TemporaryDirectory() as temporary:
            backend = ExactTurnBackend()
            with patch.object(backend, "complete") as call:
                with self.assertRaises(ValueError):
                    run_turns(TurnPlan(), backend, Path(temporary) / "run", max_calls=511)
                call.assert_not_called()
        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-only"}):
            backend = OpenRouterResponsesBackend(ModelConfig("openai/gpt-5.6-luna"))
            body = backend.request_body(TURN_PROMPT, "{}", TURN_SCHEMA)
        self.assertFalse(body["store"])
        self.assertEqual(body["tools"], [])
        self.assertNotIn("previous_response_id", body)
        self.assertNotIn("conversation", body)


if __name__ == "__main__":
    unittest.main()
