import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

from maze_bench.analysis import analyze_probes, paired_statistics
from maze_bench.experiments import load_probe_report, resume_probes, run_probes, source_manifest
from maze_bench.probes import (CONDITIONS, POSE_PROMPT, ProbePlan, make_probe,
                               probe_corridor, score_pose)
from maze_bench.providers import BackendError, Completion, ExactProbeBackend


class ProbeTests(unittest.TestCase):
    def test_geometry_is_paired_and_prefixes_share_events(self):
        for seed in range(10000, 10012):
            short, long = probe_corridor(seed, 8), probe_corridor(seed, 64)
            self.assertEqual(short.cells, long.cells[:9])
            self.assertEqual(short.twists, tuple(t for t in long.twists if t.segment < 8))
            cases = [make_probe(seed, 24, condition) for condition in CONDITIONS]
            self.assertEqual(len({case.geometry_hash for case in cases}), 1)
            self.assertEqual(len({tuple(case.expected["position"]) for case in cases}), 1)
            self.assertGreater(cases[2].roll_count, 0)
            self.assertEqual(cases[1].roll_count, 0)

    def test_no_gold_or_condition_is_sent_to_model(self):
        case = make_probe(10000, 24, "full-24")
        for forbidden in ("expected", "geometry_hash", "10000", "full-24", "cells"):
            self.assertNotIn(forbidden, case.user_input)
        self.assertNotIn("Global-up", POSE_PROMPT)

    def test_seed_split_and_primary_length_are_validated(self):
        for kwargs in ({"seeds": (1, 2), "split": "test"},
                       {"seeds": (10000,), "split": "dev"},
                       {"lengths": (8,), "primary_length": 24}, {"seeds": (10000, 10000)}):
            with self.assertRaises(ValueError):
                ProbePlan(**kwargs)
        plan = ProbePlan((0, 1), (8,), 1, 8, "dev")
        self.assertEqual(plan.cases(), plan.cases())

    def test_scoring_rejects_nonphysical_frames_and_boolean_coordinates(self):
        expected = {"position": [1, 2, 3], "forward": [1, 0, 0], "up": [0, 0, 1]}
        self.assertEqual(score_pose(json.dumps(expected), expected)["pose_exact"], 1)
        for value in ({**expected, "forward": [0, 0, 1]},
                      {**expected, "position": [True, 2, 3]},
                      {**expected, "extra": 1}, {**expected, "up": [0, 0, -2]}):
            self.assertFalse(score_pose(json.dumps(value), expected)["valid"])
        self.assertFalse(score_pose("```json\n{}\n```", expected)["valid"])


class AnalysisTests(unittest.TestCase):
    def fixture(self, *, language_model=True, fail_full=True, repeats=1):
        plan = ProbePlan(tuple(range(10000, 10008)), (8,), repeats, 8)
        manifest = {"protocol": plan.manifest(), "cases": [case.record() for case in plan.cases()],
                    "backend": {"is_language_model": language_model}}
        rows = []
        for case in plan.cases():
            text = "{}" if case.condition == "full-24" and fail_full else json.dumps(case.expected)
            rows.append({"case_id": case.id, "completion": {"text": text, "status": "completed", "model": "fixture"}})
        return manifest, rows

    def test_known_paired_effect_and_seed_clustering(self):
        manifest, rows = self.fixture(repeats=3)
        report = analyze_probes(manifest, rows)
        self.assertEqual(report["conclusion"], "H1_supported_for_this_model_and_protocol")
        self.assertEqual(report["primary"]["n_seeds"], 8)  # Not 24 repeats or 72 calls.
        self.assertEqual(report["primary"]["ci95"], [1, 1])
        self.assertEqual(report["primary"]["p_one_sided"], 1 / 256)

    def test_null_effect_does_not_establish_hypothesis(self):
        manifest, rows = self.fixture(fail_full=False)
        report = analyze_probes(manifest, rows)
        self.assertEqual(report["conclusion"], "H1_not_established_by_this_experiment")
        self.assertEqual(report["primary"]["delta"], 0)
        self.assertEqual(report["primary"]["p_one_sided"], 1)

    def test_controls_and_incomplete_runs_cannot_establish_h1(self):
        manifest, rows = self.fixture(language_model=False)
        self.assertEqual(analyze_probes(manifest, rows)["conclusion"], "mechanical_control_not_H1_evidence")
        self.assertEqual(analyze_probes(manifest, rows[:-1])["conclusion"], "incomplete_no_inference")
        with self.assertRaises(ValueError):
            analyze_probes(manifest, rows + rows[:1])

    def test_returned_model_change_invalidates_inference(self):
        manifest, rows = self.fixture()
        rows[0]["completion"]["model"] = "another-model"
        self.assertEqual(analyze_probes(manifest, rows)["conclusion"], "model_changed_no_inference")

    def test_sign_flip_direction_and_bootstrap_are_reproducible(self):
        positive = paired_statistics([1, .5, .5, 1], samples=500)
        self.assertEqual(positive, paired_statistics([1, .5, .5, 1], samples=500))
        self.assertEqual(positive["p_one_sided"], 1 / 16)
        self.assertEqual(paired_statistics([-1] * 4, samples=500)["p_one_sided"], 1)


class JournalTests(unittest.TestCase):
    def test_abort_diagnostics_never_include_raw_transport_details(self):
        class BrokenBackend(ExactProbeBackend):
            def complete(self, *args):
                try:
                    raise urllib.error.URLError(OSError(1, "fake-secret-in-remote-error"))
                except urllib.error.URLError:
                    raise BackendError("sanitized transport failure") from None

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            with self.assertRaises(BackendError):
                run_probes(ProbePlan((0,), (8,), 1, 8, "dev"), BrokenBackend(), directory)
            abort_text = (directory / "abort.json").read_text()
            self.assertNotIn("fake-secret-in-remote-error", abort_text)
            self.assertEqual(json.loads(abort_text)["transport_errno"], 1)

    def test_resume_keeps_wrong_answers_and_only_calls_missing_cases(self):
        class InterruptedBackend(ExactProbeBackend):
            calls = 0

            def complete(self, *args):
                self.calls += 1
                if self.calls > 1:
                    raise BackendError("simulated outage")
                return Completion("{}", "exact-integrator")  # Deliberately wrong; must remain wrong.

        with tempfile.TemporaryDirectory() as temporary:
            original = Path(temporary) / "original"
            target = Path(temporary) / "resumed"
            with self.assertRaises(BackendError):
                run_probes(ProbePlan((0,), (8,), 1, 8, "dev"), InterruptedBackend(), original)
            previous_bytes = (original / "trials.jsonl").read_bytes()
            backend = ExactProbeBackend()
            with patch.object(backend, "complete", wraps=backend.complete) as call:
                report = resume_probes(original, backend, target, concurrency=2)
            self.assertEqual(call.call_count, 2)
            self.assertEqual(report["completed_trials"], 3)
            self.assertEqual((original / "trials.jsonl").read_bytes(), previous_bytes)
            self.assertTrue((target / "trials.jsonl").read_bytes().startswith(previous_bytes))
            self.assertEqual(sum(row["valid"] for row in report["conditions"]), 2)
            self.assertEqual(load_probe_report(target)[0]["recovery"]["inherited_trials"], 1)
            with self.assertRaises(ValueError):
                resume_probes(target, backend, Path(temporary) / "complete-again")
            with self.assertRaises(ValueError):
                resume_probes(original, ExactProbeBackend(ignore_roll=True), Path(temporary) / "changed-backend")
            with patch("maze_bench.experiments.source_manifest", return_value={**source_manifest(), "probes.py": "changed"}):
                with self.assertRaises(ValueError):
                    resume_probes(original, backend, Path(temporary) / "changed-stimulus")

    def test_concurrent_calls_preserve_pairing_and_journal(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            report = run_probes(ProbePlan((0, 1), (8,), 1, 8, "dev"),
                                ExactProbeBackend(), directory, concurrency=4)
            manifest, restored = load_probe_report(directory)
            self.assertEqual(report, restored)
            self.assertEqual(manifest["execution"]["concurrency"], 4)
            self.assertEqual(report["completed_trials"], 6)
            self.assertTrue(all(row["pose_exact"] == 1 for row in report["conditions"]))

    def test_concurrent_infrastructure_failure_is_not_model_error(self):
        class BrokenBackend(ExactProbeBackend):
            def complete(self, *args):
                raise BackendError("simulated outage")

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            with self.assertRaises(BackendError):
                run_probes(ProbePlan((0, 1), (8,), 1, 8, "dev"), BrokenBackend(),
                           directory, concurrency=4)
            self.assertEqual(load_probe_report(directory)[1]["conclusion"], "incomplete_no_inference")

    def test_exact_control_roundtrip_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            report = run_probes(ProbePlan((0,), (8,), 1, 8, "dev"), ExactProbeBackend(), directory)
            self.assertTrue(all(row["pose_exact"] == 1 for row in report["conditions"]))
            _, restored = load_probe_report(directory)
            self.assertEqual(report, restored)
            self.assertTrue((directory / "report.md").exists())
            with self.assertRaises(FileExistsError):
                run_probes(ProbePlan((0,), (8,), 1, 8, "dev"), ExactProbeBackend(), directory)

    def test_transport_failure_leaves_incomplete_report(self):
        class BrokenBackend(ExactProbeBackend):
            def complete(self, *args):
                raise BackendError("simulated outage")

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            with self.assertRaises(BackendError):
                run_probes(ProbePlan((0,), (8,), 1, 8, "dev"), BrokenBackend(), directory)
            _, report = load_probe_report(directory)
            self.assertEqual(report["conclusion"], "incomplete_no_inference")
            self.assertEqual(report["completed_trials"], 0)
            self.assertEqual(report["abort"]["reason"], "simulated outage")


if __name__ == "__main__":
    unittest.main()
