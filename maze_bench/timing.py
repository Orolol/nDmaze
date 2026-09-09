"""Roll relocation diagnostic: matched geometry, gold pose and operation counts."""

from dataclasses import asdict, dataclass
import json
import random

from .corridors import Corridor, Twist, traverse
from .geometry import Pose
from .probes import POSE_PROMPT, POSE_SCHEMA, ProbeCase, digest, pose_dict, probe_corridor
from .renderer import parse, render

TIMING_VERSION = "roll-timing-v4"
TIMING_ARMS = ("roll-early", "roll-late", "no-roll")


def make_timing(seed: int, length: int, condition: str, repeat: int = 0) -> ProbeCase:
    if condition not in TIMING_ARMS or type(repeat) is not int or repeat < 0:
        raise ValueError("Invalid timing arm or repetition")
    # Reuse the unchanged self-avoiding geometry sampler, discard all its twists.
    # Its first three directions are orthogonal: index 0 is a bend boundary,
    # so an early twist does not artificially split a straight FORWARD command.
    cells = probe_corridor(seed, length).cells
    sign = random.Random(f"{TIMING_VERSION}:sign:{seed}").choice((-1, 1))
    twists = () if condition == "no-roll" else (Twist(0 if condition == "roll-early" else length - 1, sign),)
    result = traverse(Corridor(cells, twists), Pose())  # Full-24, no stabilization
    return ProbeCase(seed, length, condition, repeat, render(result.primitives), pose_dict(result.pose),
                     digest(cells), sum(p.kind != "forward" for p in result.primitives),
                     sum(p.kind.startswith("roll") for p in result.primitives))


def validate_timing_pair(early: ProbeCase, late: ProbeCase, neutral: ProbeCase) -> None:
    a, b, c = (parse(case.trajectory) for case in (early, late, neutral))
    if early.geometry_hash != late.geometry_hash or early.geometry_hash != neutral.geometry_hash:
        raise ValueError("Timing arms have different physical geometry")
    if early.expected != late.expected or early.expected["position"] != neutral.expected["position"]:
        raise ValueError("Timing arms have mismatched expected poses")
    if len(a) != len(b) or early.rotation_count != late.rotation_count:
        raise ValueError("Timing pair has mismatched operation counts")
    if [p for p in a if p.kind == "forward"] != [p for p in b if p.kind == "forward"]:
        raise ValueError("Timing pair has different translation sequences")
    ar, br = ([p for p in sequence if p.kind.startswith("roll")] for sequence in (a, b))
    if len(ar) != 1 or ar != br or a.index(ar[0]) != next(i for i, p in enumerate(a) if p.kind == "forward") + 1:
        raise ValueError("Expected one identical signed roll at the first bend vs the endpoint")
    if b[-1] != br[0] or b[:-1] != c:
        raise ValueError("Late arm must equal the no-roll trajectory followed by its one roll")


@dataclass(frozen=True)
class TimingPlan:
    seeds: tuple[int, ...] = tuple(range(40000, 40016))
    lengths: tuple[int, ...] = (24,)
    repeats: int = 2
    primary_length: int = 24
    split: str = "test"
    order_seed: int = 90213

    def __post_init__(self):
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("Seeds must be nonempty and unique")
        if self.split not in ("dev", "test") or any(type(seed) is not int or seed < 0 or
                (seed >= 10000 if self.split == "dev" else seed < 40000) for seed in self.seeds):
            raise ValueError("V4 dev seeds are <10000; new test seeds must be >=40000")
        if not self.lengths or len(set(self.lengths)) != len(self.lengths) or any(
                type(length) is not int or length < 3 for length in self.lengths):
            raise ValueError("Lengths must be distinct integers >=3")
        if self.primary_length not in self.lengths or type(self.repeats) is not int or self.repeats < 1:
            raise ValueError("Primary length must be tested and repeats positive")

    def cases(self) -> list[ProbeCase]:
        rng = random.Random(self.order_seed)
        blocks = [(seed, length, repeat) for seed in self.seeds for length in self.lengths
                  for repeat in range(self.repeats)]
        rng.shuffle(blocks)
        cases = []
        for seed, length, repeat in blocks:
            triplet = [make_timing(seed, length, arm, repeat) for arm in TIMING_ARMS]
            validate_timing_pair(*triplet)
            rng.shuffle(triplet)
            cases.extend(triplet)
        return cases

    def manifest(self) -> dict:
        return {"version": TIMING_VERSION, **asdict(self), "conditions": list(TIMING_ARMS),
                "primary_metric": "pose_exact", "primary_contrast": "roll-late minus roll-early",
                "inference_target": "roll_timing_not_original_H1", "minimum_seeds_for_inference": 16,
                "context_policy": "one_shot_full_trajectory", "persistent_memory_chars": 0,
                "no_tools": True, "prompt": POSE_PROMPT, "response_schema": POSE_SCHEMA,
                "planned_calls": len(self.seeds) * len(self.lengths) * self.repeats * 3,
                "contrasts": [
                    {"name": "roll_timing_pose", "reference": "roll-late", "treatment": "roll-early",
                     "metric": "pose_exact", "primary": True},
                    {"name": "roll_timing_orientation", "reference": "roll-late", "treatment": "roll-early",
                     "metric": "orientation_exact", "primary": False},
                    {"name": "roll_timing_position", "reference": "roll-late", "treatment": "roll-early",
                     "metric": "position_exact", "primary": False},
                    {"name": "no_roll_minus_early", "reference": "no-roll", "treatment": "roll-early",
                     "metric": "pose_exact", "primary": False},
                    {"name": "no_roll_minus_late", "reference": "no-roll", "treatment": "roll-late",
                     "metric": "pose_exact", "primary": False}],
                "scope": "Single-roll temporal placement on a fixed-length self-avoiding 3D corridor; not the original H1, navigation or memory capacity.",
                "secondary_tests": "Exploratory, uncorrected; no H1 verdict from this diagnostic.",
                "limitations": "Early vs late matches cells, full endpoint pose, signed roll, translation sequence and primitive count; yaw/pitch words and text/token lengths need not match. Tests one roll, not repeated twists. No Global-up or frame stabilization."}


def audit_timing_manifest(manifest: dict) -> int:
    protocol = manifest["protocol"]
    plan = TimingPlan(tuple(protocol["seeds"]), tuple(protocol["lengths"]), protocol["repeats"],
                      protocol["primary_length"], protocol["split"], protocol["order_seed"])
    if json.loads(json.dumps(plan.manifest())) != protocol:
        raise ValueError("Timing protocol differs from its reproducible specification")
    if json.loads(json.dumps([case.record() for case in plan.cases()])) != manifest["cases"]:
        raise ValueError("Timing stimuli differ from their reproducible specification")
    return len(plan.seeds) * len(plan.lengths) * plan.repeats


def timing_markdown(report: dict, manifest: dict) -> str:
    lines = ["# V4 — diagnostic de placement temporel du roll", "",
             f"Conclusion : `{report['conclusion']}`.",
             "Ce diagnostic ne valide pas H1 Global-up / Full-24, même si son propre critère est positif.", "",
             f"Réponses : {report['completed_trials']}/{report['planned_trials']}.",
             "Modèle(s) : " + ", ".join(report["resolved_models"]), "",
             "Principal : pose complète exacte, roll-late − roll-early, "
             f"à {manifest['protocol']['primary_length']} unités de déplacement.", "",
             "| Condition | Longueur | Réponses | Pose exacte | Orientation exacte | Position exacte | Valide |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for entry in report["conditions"]:
        lines.append(f"| {entry['condition']} | {entry['length']} | {entry['trials']} | {entry['pose_exact']:.1%} | "
                     f"{entry['orientation_exact']:.1%} | {entry['position_exact']:.1%} | {entry['valid']:.1%} |")
    lines += ["", "| Contraste | Métrique | Principal | Seeds | Écart | IC95 % | p unilatéral |",
              "|---|---|---|---:|---:|---|---:|"]
    for contrast in report["contrasts"]:
        if contrast["delta"] is not None:
            lines.append(f"| {contrast['name']} (L={contrast['length']}) | {contrast['metric']} | {contrast['primary']} | "
                         f"{contrast['n_seeds']} | {contrast['delta']:.1%} | "
                         f"[{contrast['ci95'][0]:.1%}, {contrast['ci95'][1]:.1%}] | {contrast['p_one_sided']:.6f} |")
    lines += ["", "Répétitions moyennées par seed ; bootstrap et permutations appariées par seed.",
              manifest["protocol"]["limitations"], manifest["protocol"]["secondary_tests"], "",
              f"Coût des réponses reçues : {report['usage'].get('cost_usd')} USD.", ""]
    if report.get("abort"):
        lines += ["Interruption d'infrastructure : " + report["abort"]["reason"], ""]
    if manifest.get("recovery"):
        lines += [f"Reprise : {manifest['recovery']['inherited_trials']} réponses héritées, aucun resampling.", ""]
    return "\n".join(lines)
