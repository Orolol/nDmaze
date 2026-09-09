from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from maze_bench.ablation_diagnostics import local_consistency
from maze_bench.analysis import analyze_probes
from maze_bench.audit import audit_run, read_rows, reference_pose
from maze_bench.corridors import Corridor, Twist, traverse
from maze_bench.experiments import load_probe_report, resume_probes, run_probes
from maze_bench.geometry import ORIENTATIONS, Pose
from maze_bench.probes import POSE_PROMPT, pose_dict, probe_corridor
from maze_bench.providers import BackendError, ExactProbeBackend
from maze_bench.renderer import parse
from maze_bench.timing import (TIMING_ARMS, TimingPlan, audit_timing_manifest,
                                make_timing, validate_timing_pair)


class TimingTests(unittest.TestCase):
    def test_frozen_new_seeds_and_reference_pose(self):
        plan = TimingPlan()
        self.assertEqual(plan.manifest()["planned_calls"], 96)
        self.assertEqual(plan.manifest()["primary_metric"], "pose_exact")
        self.assertEqual(plan.cases(), plan.cases())
        self.assertEqual(plan.seeds, tuple(range(40000, 40016)))
        for case in plan.cases():
            self.assertEqual(reference_pose(case.trajectory), case.expected)
        for kwargs in ({"seeds": (30000,)}, {"seeds": (40000,), "split": "dev"},
                       {"seeds": (300, 300), "split": "dev"}, {"repeats": 0}, {"lengths": (2,)}):
            with self.assertRaises(ValueError):
                TimingPlan(**kwargs)

    def test_pair_matches_geometry_pose_counts_distances_and_signed_roll(self):
        for seed in (300, 301, *TimingPlan().seeds):
            for length in (3, 8, 24):
                early, late, neutral = [make_timing(seed, length, arm) for arm in TIMING_ARMS]
                validate_timing_pair(early, late, neutral)
                self.assertEqual(early.expected, late.expected)
                self.assertEqual(late.roll_count, 1)
                self.assertEqual(neutral.roll_count, 0)
                self.assertEqual(late.rotation_count, neutral.rotation_count + 1)
                self.assertEqual(parse(late.trajectory)[:-1], parse(neutral.trajectory))
                self.assertNotEqual(early.trajectory, late.trajectory)
                with self.assertRaises(ValueError):
                    validate_timing_pair(replace(early, rotation_count=early.rotation_count + 1), late, neutral)

    def test_roll_transport_identity_all_24_entry_frames_and_reverse(self):
        for seed in (300, 301):
            cells = probe_corridor(seed, 24).cells
            for sign in (-1, 1):
                early = Corridor(cells, (Twist(0, sign),))
                late = Corridor(cells, (Twist(23, sign),))
                for orientation in ORIENTATIONS:
                    for reverse in (False, True):
                        initial = Pose(cells[-1] if reverse else cells[0], orientation)
                        self.assertEqual(traverse(early, initial, reverse=reverse).pose,
                                         traverse(late, initial, reverse=reverse).pose)

    def test_public_prompt_is_unchanged_and_contains_no_arm_or_gold(self):
        for case in TimingPlan(seeds=(300,), repeats=1, split="dev").cases():
            self.assertEqual(case.record()["prompt_hash"], make_timing(300, 24, "no-roll").record()["prompt_hash"])
            for forbidden in (*TIMING_ARMS, "expected", "geometry_hash", "s300", "Global-up"):
                self.assertNotIn(forbidden, POSE_PROMPT + case.user_input)

    def fixture(self):
        plan = TimingPlan()
        manifest = {"protocol": plan.manifest(), "cases": [case.record() for case in plan.cases()],
                    "backend": {"is_language_model": True}}
        rows = []
        for case in plan.cases():
            answer = deepcopy(case.expected)
            if case.condition == "roll-early":
                answer["position"][0] += 1  # orientation identical; test that primary uses POSE
            rows.append({"case_id": case.id, "request": {"system": POSE_PROMPT, "user": case.user_input},
                         "completion": {"model": "synthetic-fixture", "status": "completed", "text": json.dumps(answer)}})
        return manifest, rows

    def test_pose_primary_orientation_secondary_and_no_original_h1_claim(self):
        manifest, rows = self.fixture()
        report = analyze_probes(manifest, rows)
        self.assertEqual(report["primary"]["n_seeds"], 16)
        self.assertEqual(report["primary"]["metric"], "pose_exact")
        self.assertEqual(report["primary"]["delta"], 1)
        self.assertEqual(report["conclusion"], "roll_timing_effect_supported_not_original_H1")
        orientation = next(c for c in report["contrasts"] if c["name"] == "roll_timing_orientation")
        self.assertEqual(orientation["delta"], 0)
        self.assertFalse(orientation["primary"])
        self.assertEqual(analyze_probes(manifest, rows[:-1])["conclusion"], "incomplete_no_inference")
        manifest["backend"]["is_language_model"] = False
        self.assertEqual(analyze_probes(manifest, rows)["conclusion"], "mechanical_control_not_H1_evidence")

    def test_exact_runner_audit_reproduction_and_frozen_metadata_tampering(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            report = run_probes(TimingPlan(seeds=(300,), repeats=1, split="dev"), ExactProbeBackend(), directory)
            self.assertTrue(all(entry["pose_exact"] == 1 for entry in report["conditions"]))
            self.assertEqual(audit_run(directory)["matched_timing_pairs"], 1)
            manifest, recalculated = load_probe_report(directory)
            self.assertEqual(recalculated, report)
            self.assertIn("diagnostic", (directory / "report.md").read_text())
            manifest["cases"][0]["geometry_hash"] = "altered"
            with self.assertRaises(ValueError):
                audit_timing_manifest(manifest)

    def test_resume_does_not_repeat_received_answers(self):
        class Interrupted(ExactProbeBackend):
            calls = 0

            def complete(self, *args):
                self.calls += 1
                if self.calls > 1:
                    raise BackendError("simulated outage")
                return super().complete(*args)

        with tempfile.TemporaryDirectory() as temporary:
            source, target = Path(temporary) / "source", Path(temporary) / "target"
            with self.assertRaises(BackendError):
                run_probes(TimingPlan(seeds=(300,), repeats=1, split="dev"), Interrupted(), source)
            backend = ExactProbeBackend()
            with patch.object(backend, "complete", wraps=backend.complete) as call:
                report = resume_probes(source, backend, target, concurrency=2)
            self.assertEqual(call.call_count, 2)
            self.assertEqual(read_rows(target)[:1], read_rows(source))
            self.assertEqual(report["completed_trials"], 3)
            self.assertTrue(audit_run(target)["complete"])

    def test_null_diagnostic_and_unknown_metric(self):
        manifest, rows = self.fixture()
        expected = {case["id"]: case["expected"] for case in manifest["cases"]}
        for row in rows:
            row["completion"]["text"] = json.dumps(expected[row["case_id"]])
        self.assertEqual(analyze_probes(manifest, rows)["conclusion"], "roll_timing_effect_not_established")
        manifest["protocol"]["contrasts"][0]["metric"] = "arbitrary_metric"
        with self.assertRaises(ValueError):
            analyze_probes(manifest, rows)

    def test_descriptive_propagation_is_not_conflated_with_new_inconsistency(self):
        step = {"trajectory": "You travel forward for 1 unit.", "rotations": 0, "rolls": 0}
        manifest = {"episodes": [{"id": "test", "arm": "synthetic", "steps": [step] * 3}]}
        rows = []
        for turn in (1, 2):
            answer = {"position": [0, turn, 0], "forward": [0, 1, 0], "up": [0, 0, 1]}
            rows.append({"episode_id": "test", "turn": turn, "scores": {"valid": True, "orientation_exact": 0},
                         "completion": {"text": json.dumps(answer)}})
        rows.append({"episode_id": "test", "turn": 3, "scores": {"valid": False}})
        counts = local_consistency(manifest, rows)[0]["categories"]
        self.assertEqual(counts, {"wrong_inconsistent_with_previous_estimate": 1,
                                  "wrong_compatible_with_propagation": 1, "invalid_current": 1})


if __name__ == "__main__":
    unittest.main()
