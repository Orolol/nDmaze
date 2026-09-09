"""Read-only, descriptive V3 audit; no new model calls or causal inference.

Usage: python -m maze_bench.ablation_diagnostics results/h1-v3-luna-test-001
"""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import mean

from .audit import read_rows
from .geometry import Orientation, Pose, integrate
from .probes import pose_dict
from .renderer import parse
from .turn_runner import audit_turn_run, load_turn_report


def local_consistency(manifest: dict, rows: list[dict]) -> list[dict]:
    """Classify agreement with transport of the previous *reported* frame.

    Compatible with propagation is not proof the model used that frame: it also
    receives notes/history. Never treat a counterfactual calculation as feedback.
    """
    episodes = {episode["id"]: episode for episode in manifest["episodes"]}
    previous = {key: pose_dict(Pose()) for key in episodes}
    counts = defaultdict(Counter)
    for row in rows:
        key = row["episode_id"]
        episode = episodes[key]
        stats = counts[episode["arm"]]
        step = episode["steps"][row["turn"] - 1]
        estimate = None
        if not row["scores"]["valid"]:
            stats["invalid_current"] += 1
        else:
            value = json.loads(row["completion"]["text"])
            estimate = {field: value[field] for field in ("position", "forward", "up")}
            if row["scores"]["orientation_exact"]:
                stats["globally_correct_orientation"] += 1
            elif previous[key] is None:
                stats["wrong_after_invalid_previous_unclassified"] += 1
            else:
                old = previous[key]
                transported = pose_dict(integrate(
                    Pose(tuple(old["position"]), Orientation(tuple(old["forward"]), tuple(old["up"]))),
                    parse(step["trajectory"])))
                consistent = all(estimate[field] == transported[field] for field in ("forward", "up"))
                stats["wrong_compatible_with_propagation" if consistent else "wrong_inconsistent_with_previous_estimate"] += 1
        previous[key] = estimate
    result = []
    for arm, stats in sorted(counts.items()):
        steps = [step for episode in episodes.values() if episode["arm"] == arm for step in episode["steps"]]
        result.append({"arm": arm, "turns": sum(stats.values()), "categories": dict(stats),
                       "mean_quarterturns": mean(step["rotations"] for step in steps),
                       "mean_rolls": mean(step["rolls"] for step in steps)})
    return result


def diagnose(directory: Path) -> dict:
    audit = audit_turn_run(directory)
    manifest, report = load_turn_report(directory)
    return {"kind": "posthoc_descriptive_ablation_review_not_inference", "source": str(directory.resolve()),
            "source_manifest_hash": manifest["manifest_hash"], "audit": audit["status"],
            "conditions": local_consistency(manifest, read_rows(directory)),
            "original_conclusion_unchanged": report["conclusion"],
            "caveat": "Compatibility with the previous reported frame does not identify the model's actual internal state or prove an error cause. Includes all turns, not independent samples; no new p-values."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    print(json.dumps(diagnose(args.directory), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
