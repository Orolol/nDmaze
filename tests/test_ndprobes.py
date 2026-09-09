from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from maze_bench.analysis import analyze_probes
from maze_bench.audit import audit_run, nd_reference_pose, read_rows
from maze_bench.experiments import load_probe_report, resume_probes, run_probes
from maze_bench.geometry import Pose, Primitive, integrate
from maze_bench.h1 import main as h1_main
from maze_bench.ndgeometry import TURN_ROTATIONS, NdPose, frame_from_orientation, nd_integrate, turns
from maze_bench.ndprobes import (ND_CONDITIONS, NdExactBackend, NdPlan, NdPrimitive, audit_nd_manifest,
                                 make_nd_case, nd_parse, nd_prompt, nd_render, nd_walk, score_nd_pose)
from maze_bench.providers import BackendError


class RendererTests(unittest.TestCase):
    def test_exact_roundtrip_and_rejections(self):
        primitives = tuple(NdPrimitive(turn.kind) for turn in turns(4)) + (
            NdPrimitive("forward", 1), NdPrimitive("forward", 3), NdPrimitive("forward", 12))
        self.assertEqual(nd_parse(nd_render(primitives)), primitives)
        self.assertEqual(nd_parse(""), ())
        self.assertIn("sending your forward toward your ana.", nd_render(primitives))
        for invalid in ("You travel forward for 1 units.", "You travel forward for 0 units.",
                        "You rotate by a quarter-turn, sending your forward toward your north.",
                        "You turn left by a quarter-turn."):
            with self.assertRaises(ValueError):
                nd_parse(invalid)

    def test_prompts_name_every_axis_and_leak_nothing(self):
        for dimension in (3, 4):
            prompt = nd_prompt(dimension)
            self.assertIn(f"{dimension}-dimensional", prompt)
            self.assertIn("ana" if dimension == 4 else "up", prompt)
            for forbidden in (*ND_CONDITIONS, "expected", "geometry_hash", "seed", "yaw", "roll"):
                self.assertNotIn(forbidden, prompt)
        self.assertNotIn("kata", nd_prompt(3))
        with self.assertRaises(ValueError):
            nd_prompt(5)


class WalkTests(unittest.TestCase):
    def test_walks_are_self_avoiding_reproducible_and_schedule_matched(self):
        equal_counts = 0
        for seed in (0, 1, 2, *range(60000, 60040)):
            cases = {condition: make_nd_case(seed, 24, condition) for condition in ND_CONDITIONS}
            for condition, case in cases.items():
                walk = nd_walk(seed, 24, case.dimension)
                self.assertEqual(len(set(walk.cells)), 25)
                self.assertEqual(walk, nd_walk(seed, 24, case.dimension))
                self.assertEqual(nd_reference_pose(case.trajectory, case.dimension), case.expected)
                self.assertEqual(len(case.expected), case.dimension + 1)
                self.assertGreaterEqual(case.rotation_count, 2)
                # Prefix property: the first steps of a longer walk are the shorter walk.
                short = nd_walk(seed, 8, case.dimension)
                self.assertEqual(walk.cells[:9], short.cells)
            self.assertEqual(cases["d3"].roll_count, cases["d4"].roll_count)
            equal_counts += cases["d3"].rotation_count == cases["d4"].rotation_count
        self.assertGreaterEqual(equal_counts, 30)

    def test_d3_arm_is_the_legacy_engine_in_generic_words(self):
        for seed in range(60000, 60020):
            case = make_nd_case(seed, 24, "d3")
            primitives = nd_parse(case.trajectory)
            legacy = tuple(Primitive("forward", p.units) if p.kind == "forward" else Primitive(TURN_ROTATIONS[p.turn])
                           for p in primitives)
            pose = integrate(Pose(), legacy)
            modern = nd_integrate(NdPose.initial(3), primitives)
            self.assertEqual((pose.position, frame_from_orientation(pose.orientation)), (modern.position, modern.frame))

    def test_invalid_arguments(self):
        for kwargs in ({"seed": -1, "length": 24, "dimension": 3}, {"seed": 1, "length": 2, "dimension": 3},
                       {"seed": 1, "length": 24, "dimension": 1}):
            with self.assertRaises(ValueError):
                nd_walk(**kwargs)
        with self.assertRaises(ValueError):
            make_nd_case(1, 24, "d5")


class ScoreTests(unittest.TestCase):
    def test_scores_exact_partial_and_invalid_answers(self):
        case = make_nd_case(60000, 24, "d4")
        exact = score_nd_pose(json.dumps(case.expected), case.expected)
        self.assertEqual(exact, {"valid": True, "position_exact": 1, "orientation_exact": 1, "pose_exact": 1,
                                 "forward_exact": 1, "up_exact": 1, "position_l1": 0})
        answer = deepcopy(case.expected)
        answer["position"][1] += 2
        partial = score_nd_pose(json.dumps(answer), case.expected)
        self.assertEqual((partial["position_exact"], partial["orientation_exact"], partial["position_l1"]), (0, 1, 2))
        answer = deepcopy(case.expected)
        answer["ana"] = [-value for value in answer["ana"]]  # a reflection: well-formed, but not the pose
        reflected = score_nd_pose(json.dumps(answer), case.expected)
        self.assertEqual((reflected["valid"], reflected["orientation_exact"], reflected["position_exact"]),
                         (True, 0, 1))
        for text in ("", "not json", "[]", json.dumps({**case.expected, "extra": 1}),
                     json.dumps({**case.expected, "up": [0, 0, 0, 0]}),
                     json.dumps({**case.expected, "up": case.expected["forward"]}),
                     json.dumps({**case.expected, "position": [0, 0, 0]}),
                     json.dumps({**case.expected, "position": [0, 0, 0.5, 0]})):
            self.assertFalse(score_nd_pose(text, case.expected)["valid"])


class PlanTests(unittest.TestCase):
    def test_frozen_plan_seed_ranges_and_manifest(self):
        plan = NdPlan()
        manifest = plan.manifest()
        self.assertEqual(manifest["planned_calls"], 400)
        self.assertEqual(manifest["primary_metric"], "pose_exact")
        self.assertEqual(plan.seeds, tuple(range(60000, 60100)))
        self.assertEqual(plan.cases(), plan.cases())
        small = NdPlan(seeds=(60000, 60001), repeats=1)
        self.assertEqual(sorted(case.condition for case in small.cases()), ["d3", "d3", "d4", "d4"])
        for case in small.cases():
            self.assertEqual(case.record()["prompt_hash"] == make_nd_case(60000, 24, "d4").record()["prompt_hash"],
                             case.condition == "d4")
            for forbidden in (*ND_CONDITIONS, "expected", "geometry_hash", "s6000", "condition"):
                self.assertNotIn(forbidden, case.system_input + case.user_input)
        for kwargs in ({"seeds": (50000,)}, {"seeds": (60000,), "split": "dev"}, {"seeds": (300, 300), "split": "dev"},
                       {"repeats": 0}, {"lengths": (2,)}, {"primary_length": 8}):
            with self.assertRaises(ValueError):
                NdPlan(**kwargs)

    def fixture(self, plan=None):
        plan = plan or NdPlan(seeds=tuple(range(60000, 60016)), repeats=1)
        manifest = {"protocol": plan.manifest(), "cases": [case.record() for case in plan.cases()],
                    "backend": {"is_language_model": True}}
        rows = []
        for case in plan.cases():
            answer = deepcopy(case.expected)
            if case.condition == "d4":
                answer["position"][0] += 1  # orientation identical; primary must use POSE
            rows.append({"case_id": case.id, "request": {"system": case.system_input, "user": case.user_input},
                         "completion": {"model": "synthetic-fixture", "status": "completed", "text": json.dumps(answer)}})
        return manifest, rows

    def test_analysis_labels_and_rescoring_with_the_nd_scorer(self):
        manifest, rows = self.fixture()
        report = analyze_probes(manifest, rows)
        self.assertEqual(report["primary"]["n_seeds"], 16)
        self.assertEqual(report["primary"]["metric"], "pose_exact")
        self.assertEqual(report["primary"]["delta"], 1)
        self.assertEqual(report["conclusion"], "dimension_effect_supported_not_original_H1")
        orientation = next(c for c in report["contrasts"] if c["name"] == "dimension_orientation")
        self.assertEqual(orientation["delta"], 0)
        self.assertEqual(analyze_probes(manifest, rows[:-1])["conclusion"], "incomplete_no_inference")
        expected = {case["id"]: case["expected"] for case in manifest["cases"]}
        for row in rows:
            row["completion"]["text"] = json.dumps(expected[row["case_id"]])
        self.assertEqual(analyze_probes(manifest, rows)["conclusion"], "dimension_effect_not_established")
        manifest["backend"]["is_language_model"] = False
        self.assertEqual(analyze_probes(manifest, rows)["conclusion"], "mechanical_control_not_H1_evidence")

    def test_exact_runner_audit_report_and_tampering(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            plan = NdPlan(seeds=(300, 301), repeats=1, split="dev")
            report = run_probes(plan, NdExactBackend(), directory)
            self.assertTrue(all(entry["pose_exact"] == 1 for entry in report["conditions"]))
            self.assertEqual(report["conclusion"], "mechanical_control_not_H1_evidence")
            self.assertEqual(audit_run(directory)["matched_dimension_blocks"], 2)
            manifest, recalculated = load_probe_report(directory)
            self.assertEqual(recalculated, report)
            self.assertIn("Z⁴", (directory / "report.md").read_text())
            for row in read_rows(directory):
                self.assertEqual(row["request"]["system"], nd_prompt(4 if row["case_id"].endswith("d4") else 3))
            manifest["cases"][0]["geometry_hash"] = "altered"
            with self.assertRaises(ValueError):
                audit_nd_manifest(manifest)
            control = run_probes(plan, NdExactBackend(ignore_twists=True), Path(temporary) / "control")
            self.assertEqual(control["conclusion"], "mechanical_control_not_H1_evidence")
            self.assertFalse(all(entry["pose_exact"] == 1 for entry in control["conditions"]))

    def test_resume_keeps_received_answers(self):
        class Interrupted(NdExactBackend):
            calls = 0

            def complete(self, *args):
                self.calls += 1
                if self.calls > 1:
                    raise BackendError("simulated outage")
                return super().complete(*args)

        with tempfile.TemporaryDirectory() as temporary:
            source, target = Path(temporary) / "source", Path(temporary) / "target"
            with self.assertRaises(BackendError):
                run_probes(NdPlan(seeds=(300,), repeats=1, split="dev"), Interrupted(), source)
            backend = NdExactBackend()
            with patch.object(backend, "complete", wraps=backend.complete) as call:
                report = resume_probes(source, backend, target, concurrency=2)
            self.assertEqual(call.call_count, 1)
            self.assertEqual(read_rows(target)[:1], read_rows(source))
            self.assertEqual(report["completed_trials"], 2)
            self.assertTrue(audit_run(target)["complete"])

    def test_cli_plan_and_exact_run(self):
        with tempfile.TemporaryDirectory() as temporary, patch("sys.stdout") as stdout:
            self.assertEqual(h1_main(["plan", "--protocol", "nd-v1", "--split", "dev", "--seed-start", "300",
                                      "--seeds", "1", "--repeats", "1"]), 0)
            self.assertEqual(h1_main(["run", "--protocol", "nd-v1", "--backend", "ignore-roll", "--split", "dev",
                                      "--seed-start", "300", "--seeds", "1", "--repeats", "1",
                                      "--output", str(Path(temporary) / "run")]), 0)
            manifest, _ = load_probe_report(Path(temporary) / "run")
            self.assertEqual(manifest["backend"]["backend"], "nd-ignore-twist-control")
            self.assertTrue(stdout.write.called)


if __name__ == "__main__":
    unittest.main()
