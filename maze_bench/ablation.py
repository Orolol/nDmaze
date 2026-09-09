"""V2 factorial ablation: transported orientation × disclosed orientation rule.

V1 stimuli and prompts remain unchanged. Disclosure changes only the system
instructions, never the trajectory, expected answer, tools or generation budget.
"""

from dataclasses import asdict, dataclass
import random

from .probes import POSE_PROMPT, ProbeCase, ProbePlan, digest, make_probe

ABLATION_VERSION = "orientation-disclosure-v2"
ORIENTATION_MODES = ("global-up", "full-24")
DISCLOSURES = ("generic", "informed")
ARMS = tuple(f"{mode}-{disclosure}" for mode in ORIENTATION_MODES for disclosure in DISCLOSURES)

GLOBAL_UP_RULE = """
Orientation rule for this environment: Global-up.
On every horizontal movement segment, your up equals your initial up [0,0,1].
On a vertical movement segment, let h be the most recent horizontal forward
direction in your initial frame. If forward is [0,0,1], up is -h; if forward
is [0,0,-1], up is h. Before the first horizontal movement, h is your initial
forward [1,0,0]. All corrective rotations are explicitly included in the account;
there are no passage twists. The rule holds during each forward movement and
at the end, not necessarily between individual corrective quarter-turns.
You may use this rule to check your reconstruction. Do not add unreported turns."""

FULL_24_RULE = """
Orientation rule for this environment: Full-24.
Your forward and up can occupy any of the 24 cube orientations. All accumulated
roll is preserved, including passage twists. There is no stabilization toward
your initial up, either on horizontal or vertical movement segments. Every
rotation, including passage twists, is explicitly included in the account.
You may use this rule to check your reconstruction. Do not add unreported turns."""


def disclosed_prompt(orientation_mode: str, disclosure: str) -> str:
    if orientation_mode not in ORIENTATION_MODES or disclosure not in DISCLOSURES:
        raise ValueError("Unknown orientation/disclosure condition")
    if disclosure == "generic":
        return POSE_PROMPT
    return POSE_PROMPT + (GLOBAL_UP_RULE if orientation_mode == "global-up" else FULL_24_RULE)


@dataclass(frozen=True)
class AblationCase(ProbeCase):
    orientation_mode: str
    disclosure: str
    system_input: str

    def record(self) -> dict:
        return {**super().record(), "prompt_hash": digest(self.system_input)}


def make_ablation(seed: int, length: int, mode: str, disclosure: str, repeat: int = 0) -> AblationCase:
    prompt = disclosed_prompt(mode, disclosure)
    original = asdict(make_probe(seed, length, mode, repeat))
    original["condition"] = f"{mode}-{disclosure}"
    return AblationCase(**original, orientation_mode=mode, disclosure=disclosure, system_input=prompt)


@dataclass(frozen=True)
class AblationPlan(ProbePlan):
    seeds: tuple[int, ...] = tuple(range(20000, 20016))
    lengths: tuple[int, ...] = (24,)
    repeats: int = 2
    primary_length: int = 24
    split: str = "test"
    order_seed: int = 90211

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.split == "test" and any(seed < 20000 for seed in self.seeds):
            raise ValueError("V2 test seeds must be >=20000, disjoint from the V1 test block")

    def cases(self) -> list[AblationCase]:
        rng = random.Random(self.order_seed)
        blocks = [(seed, length, repeat) for seed in self.seeds for length in self.lengths
                  for repeat in range(self.repeats)]
        rng.shuffle(blocks)
        cases = []
        for seed, length, repeat in blocks:
            conditions = [(mode, disclosure) for mode in ORIENTATION_MODES for disclosure in DISCLOSURES]
            rng.shuffle(conditions)
            cases.extend(make_ablation(seed, length, mode, disclosure, repeat)
                         for mode, disclosure in conditions)
        return cases

    def manifest(self) -> dict:
        contrasts = [
            {"name": "H1_informed", "reference": "global-up-informed", "treatment": "full-24-informed", "primary": True},
            {"name": "H1_generic", "reference": "global-up-generic", "treatment": "full-24-generic", "primary": False},
            {"name": "disclosure_global_up", "reference": "global-up-informed", "treatment": "global-up-generic", "primary": False},
            {"name": "disclosure_full_24", "reference": "full-24-informed", "treatment": "full-24-generic", "primary": False},
            {"name": "disclosure_interaction", "reference": "Global-up disclosure gain", "treatment": "Full-24 disclosure gain",
             "primary": False, "coefficients": {"global-up-informed": 1, "global-up-generic": -1,
                                                "full-24-informed": -1, "full-24-generic": 1}},
        ]
        return {**super().manifest(), "version": ABLATION_VERSION, "case_type": "ablation",
                "conditions": list(ARMS), "orientation_modes": list(ORIENTATION_MODES),
                "disclosures": list(DISCLOSURES), "contrasts": contrasts,
                "primary_contrast": "global-up-informed minus full-24-informed",
                "primary_description": "Global-up informé − Full-24 informé pour l'orientation finale exacte",
                "secondary_control": "generic disclosure and factorial interaction",
                "minimum_seeds_for_inference": 16,
                "prompts": {arm: disclosed_prompt(mode, disclosure)
                            for mode in ORIENTATION_MODES for disclosure in DISCLOSURES
                            for arm in (f"{mode}-{disclosure}",)},
                "planned_calls": len(self.seeds) * len(self.lengths) * self.repeats * len(ARMS),
                "secondary_tests": "Exploratory disclosure effects and interaction; not confirmatory H1 evidence.",
                "limitations": "Disclosure adds unequal instruction lengths; Global-up still includes corrective rolls. "
                               "A positive H1 contrast alone would not prove disclosure caused the difference."}
