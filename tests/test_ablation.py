import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from maze_bench.ablation import ARMS, AblationPlan, disclosed_prompt, make_ablation
from maze_bench.analysis import analyze_probes
from maze_bench.audit import audit_run, reference_pose
from maze_bench.experiments import load_probe_report, resume_probes, run_probes
from maze_bench.geometry import Pose, X, Z, integrate, scale
from maze_bench.probes import POSE_PROMPT, digest
from maze_bench.providers import BackendError, ExactProbeBackend
from maze_bench.renderer import parse


class AblationTests(unittest.TestCase):
    def test_audit_rejects_a_saved_report_disagreeing_with_raw_answers(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            run_probes(AblationPlan(seeds=(100,), repeats=1, split="dev"), ExactProbeBackend(), directory)
            with patch("maze_bench.audit.load_probe_report", wraps=load_probe_report) as load:
                manifest, report = load_probe_report(directory)
                load.side_effect = None
                load.return_value = (manifest, {**report, "completed_trials": 0})
                with self.assertRaises(ValueError):
                    audit_run(directory)

    def test_independent_reference_and_read_only_audit(self):
        for case in AblationPlan().cases():
            self.assertEqual(reference_pose(case.trajectory), case.expected)
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            run_probes(AblationPlan(seeds=(100,), repeats=1, split="dev"), ExactProbeBackend(), directory)
            before = {path.name: path.read_bytes() for path in directory.iterdir()}
            audit = audit_run(directory)
            self.assertTrue(audit["complete"])
            self.assertTrue(audit["report_matches_recalculation"])
            self.assertEqual(audit["independent_expected_poses"], 4)
            self.assertEqual(before, {path.name: path.read_bytes() for path in directory.iterdir()})

    def test_default_plan_and_new_test_seeds(self):
        plan = AblationPlan()
        self.assertEqual(len(plan.cases()), 128)
        self.assertEqual(plan.manifest()["planned_calls"], 128)
        self.assertEqual(plan.cases(), plan.cases())
        self.assertEqual(set(plan.seeds), set(range(20000, 20016)))
        with self.assertRaises(ValueError):
            AblationPlan(seeds=(10000,))

    def test_disclosure_only_changes_system_prompt(self):
        for mode in ("global-up", "full-24"):
            generic = make_ablation(100, 24, mode, "generic")
            informed = make_ablation(100, 24, mode, "informed")
            self.assertEqual(generic.user_input, informed.user_input)
            self.assertEqual(generic.expected, informed.expected)
            self.assertEqual(generic.system_input, POSE_PROMPT)
            self.assertNotEqual(generic.system_input, informed.system_input)
            self.assertEqual(informed.record()["prompt_hash"], digest(informed.system_input))
            self.assertNotEqual(informed.record()["prompt_hash"], generic.record()["prompt_hash"])
            for forbidden in ("geometry_hash", "expected", "s100-l24", "seed"):
                self.assertNotIn(forbidden, informed.system_input + informed.user_input)
        pair = [make_ablation(100, 24, mode, "informed") for mode in ("global-up", "full-24")]
        self.assertEqual(pair[0].geometry_hash, pair[1].geometry_hash)
        self.assertEqual(pair[0].expected["position"], pair[1].expected["position"])

    def test_disclosed_rule_is_true_at_every_forward_and_at_arrival(self):
        observed_frames = set()
        for seed in (*range(100, 120), *range(20000, 20016)):
            case = make_ablation(seed, 24, "global-up", "informed")
            pose, last_horizontal = Pose(), X
            for primitive in parse(case.trajectory):
                if primitive.kind == "forward":
                    f, up = pose.orientation.forward, pose.orientation.up
                    if f[2] == 0:
                        last_horizontal = f
                        self.assertEqual(up, Z)
                    else:
                        self.assertEqual(up, scale(-f[2], last_horizontal))
                    observed_frames.add(pose.orientation)
                pose = integrate(pose, (primitive,))
            f, up = pose.orientation.forward, pose.orientation.up
            self.assertEqual(up, Z if f[2] == 0 else scale(-f[2], last_horizontal))
        self.assertEqual(len(observed_frames), 12)

    def fixture(self):
        plan = AblationPlan()
        manifest = {"protocol": plan.manifest(), "cases": [case.record() for case in plan.cases()],
                    "backend": {"is_language_model": True}}
        # Same weak generic performance; improvement only in informed Global-up.
        rows = [{"case_id": case.id,
                 "completion": {"model": "fixture", "status": "completed",
                                "text": json.dumps(case.expected) if case.condition == "global-up-informed" else "{}"}}
                for case in plan.cases()]
        return manifest, rows

    def test_factorial_contrasts_cluster_repeats_by_seed(self):
        manifest, rows = self.fixture()
        report = analyze_probes(manifest, rows)
        self.assertEqual(report["primary"]["n_seeds"], 16)
        self.assertEqual(report["primary"]["delta"], 1)
        self.assertEqual(report["conclusion"], "H1_supported_for_this_model_and_protocol")
        contrasts = {contrast["name"]: contrast for contrast in report["contrasts"]}
        self.assertEqual(contrasts["H1_generic"]["delta"], 0)
        self.assertEqual(contrasts["disclosure_interaction"]["delta"], 1)
        self.assertFalse(contrasts["disclosure_interaction"]["primary"])
        # Dropping one repetition excludes its whole seed from the interaction.
        report = analyze_probes(manifest, rows[:-1])
        interaction = next(c for c in report["contrasts"] if c["name"] == "disclosure_interaction")
        self.assertEqual(interaction["n_seeds"], 15)
        self.assertEqual(report["conclusion"], "incomplete_no_inference")

    def test_runner_sends_recorded_prompts_and_detects_transcript_tampering(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            backend = ExactProbeBackend()
            with patch.object(backend, "complete", wraps=backend.complete) as send:
                report = run_probes(AblationPlan(seeds=(100,), repeats=1, split="dev"), backend, directory)
            self.assertTrue(all(row["pose_exact"] == 1 for row in report["conditions"]))
            self.assertEqual(report["conclusion"], "mechanical_control_not_H1_evidence")
            self.assertEqual({call.args[0] for call in send.call_args_list},
                             {disclosed_prompt(mode, disclosure) for mode in ("global-up", "full-24")
                              for disclosure in ("generic", "informed")})
            manifest, restored = load_probe_report(directory)
            self.assertEqual(restored, report)
            rows = [json.loads(line) for line in (directory / "trials.jsonl").read_text().splitlines()]
            rows[0]["request"]["system"] += "tampered"
            with self.assertRaises(ValueError):
                analyze_probes(manifest, rows)

    def test_resume_preserves_disclosure_and_inherited_answers(self):
        class Interrupted(ExactProbeBackend):
            calls = 0

            def complete(self, *args):
                self.calls += 1
                if self.calls > 1:
                    raise BackendError("simulated outage")
                return super().complete(*args)

        with tempfile.TemporaryDirectory() as temporary:
            original, resumed = Path(temporary) / "original", Path(temporary) / "resumed"
            with self.assertRaises(BackendError):
                run_probes(AblationPlan(seeds=(100,), repeats=1, split="dev"), Interrupted(), original)
            backend = ExactProbeBackend()
            report = resume_probes(original, backend, resumed, concurrency=2)
            self.assertEqual(report["completed_trials"], 4)
            self.assertTrue(all(row["pose_exact"] == 1 for row in report["conditions"]))
            self.assertEqual(load_probe_report(resumed)[1], report)


if __name__ == "__main__":
    unittest.main()
