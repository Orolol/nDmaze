"""Read-only audit of frozen pose experiments, including recovery lineage.

Usage: python -m maze_bench.audit results/run-directory
"""

import argparse
import json
from pathlib import Path
import re

from .experiments import load_probe_report
from .probes import digest
from .renderer import parse


def reference_pose(trajectory: str) -> dict:
    """Independent three-vector transport; no engine Orientation/integrate."""
    f, left, up, position = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)

    def negative(vector):
        return tuple(-value for value in vector)

    for primitive in parse(trajectory):
        match primitive.kind:
            case "forward":
                position = tuple(a + primitive.units * b for a, b in zip(position, f, strict=True))
            case "yaw_left":
                f, left = left, negative(f)
            case "yaw_right":
                f, left = negative(left), f
            case "pitch_up":
                f, up = up, negative(f)
            case "pitch_down":
                f, up = negative(up), f
            case "roll_cw":
                left, up = up, negative(left)
            case "roll_ccw":
                left, up = negative(up), left
    return {"position": list(position), "forward": list(f), "up": list(up)}


ND_TURN = re.compile(r"You rotate by a quarter-turn, sending your (forward|left|up|ana) toward your (forward|left|up|ana)\.")
ND_MOVE = re.compile(r"You travel forward for ([1-9][0-9]*) units?\.")


def nd_reference_pose(trajectory: str, dimension: int) -> dict:
    """Independent n-axis transport; no engine Frame/nd_integrate/nd_parse."""
    names = ("forward", "left", "up", "ana")[:dimension]
    axes = [[int(k == m) for m in range(dimension)] for k in range(dimension)]
    position = [0] * dimension
    for line in trajectory.split("\n"):
        if turn := ND_TURN.fullmatch(line):
            source, target = names.index(turn[1]), names.index(turn[2])
            axes[source], axes[target] = axes[target], [-value for value in axes[source]]
        elif move := ND_MOVE.fullmatch(line):
            position = [a + int(move[1]) * b for a, b in zip(position, axes[0], strict=True)]
        else:
            raise ValueError(f"Unreadable trajectory line: {line!r}")
    return {"position": position, **dict(zip(names, axes, strict=True))}


def read_rows(directory: Path) -> list[dict]:
    path = directory / "trials.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines() if line] if path.exists() else []


def audit_run(directory: Path) -> dict:
    kind = json.loads((directory / "manifest.json").read_text()).get("kind")
    if kind == "llm_quest_episode":
        from .llm_runner import replay_quest
        _, _, _, rows, report = replay_quest(directory)
        return {"status": "passed", "received_responses": len(rows),
                "complete": report["complete"], "phase_complete": report["phase_complete"],
                "homing_diagnostics": report["homing_diagnostics"]}
    if kind == "homing_reminder_experiment":
        from .homing import analyze
        report = analyze(directory)
        report_path = directory / "report.json"
        if report_path.exists():
            saved = json.loads(report_path.read_text())
            if {k: v for k, v in saved.items() if k not in ("execution_failures", "cost_guard")} != report:
                raise ValueError("Homing report disagrees with replay")
        return {"status": "passed", "complete": report["complete"],
                "received_responses": report["calls"], "paired_seeds": report["paired_seeds"],
                "conclusion": report["conclusion"]}
    manifest, report = load_probe_report(directory)
    timing_pairs = None
    version = manifest["protocol"].get("version")
    if version == "roll-timing-v4":
        from .timing import audit_timing_manifest
        timing_pairs = audit_timing_manifest(manifest)
    dimension_blocks = None
    if version == "nd-pose-v1":
        from .ndprobes import audit_nd_manifest
        dimension_blocks = audit_nd_manifest(manifest)
    cases = manifest["cases"]
    if len({case["id"] for case in cases}) != len(cases) or len(cases) != manifest["protocol"]["planned_calls"]:
        raise ValueError("Duplicate case IDs or inconsistent planned count")
    for case in cases:
        reference = (nd_reference_pose(case["trajectory"], case["dimension"]) if version == "nd-pose-v1"
                     else reference_pose(case["trajectory"]))
        if reference != case["expected"]:
            raise ValueError(f"Independent pose reference disagrees: {case['id']}")
    rows = read_rows(directory)
    response_ids = [row["completion"].get("response_id") for row in rows]
    if manifest["backend"]["is_language_model"] and manifest["backend"]["backend"] != "codex-cli":
        if any(not identifier for identifier in response_ids) or len(set(response_ids)) != len(response_ids):
            raise ValueError("Missing or duplicate provider response IDs")
    # load_probe_report verifies manifest hash, scores and recorded prompt/input hashes.
    if any("request" not in row for row in rows):
        raise ValueError("Missing exact request transcript")
    chain = []
    child, child_rows = manifest, rows
    seen = {directory.resolve()}
    while child.get("recovery"):
        recovery = child["recovery"]
        parent_path = Path(recovery["parent_directory"]).resolve()
        if parent_path in seen:
            raise ValueError("Cyclic recovery lineage")
        seen.add(parent_path)
        parent, _ = load_probe_report(parent_path)
        inherited = read_rows(parent_path)
        if (recovery["parent_manifest_hash"] != parent["manifest_hash"]
                or recovery["inherited_trials_hash"] != digest(inherited)
                or recovery["inherited_trials"] != len(inherited)
                or child_rows[:len(inherited)] != inherited):
            raise ValueError("Recovery lineage changed a received answer")
        chain.append({"parent": str(parent_path), "inherited_trials": len(inherited)})
        child, child_rows = parent, inherited
    report_path = directory / "report.json"
    report_matches = json.loads(report_path.read_text()) == report if report_path.exists() else None
    if report_matches is False:
        raise ValueError("Saved report disagrees with recalculation from the raw responses")
    return {**({"matched_timing_pairs": timing_pairs} if timing_pairs is not None else {}),
            **({"matched_dimension_blocks": dimension_blocks} if dimension_blocks is not None else {}),
            "status": "passed", "planned_cases": len(cases), "received_responses": len(rows),
            "complete": report["completed_trials"] == report["planned_trials"],
            "independent_expected_poses": len(cases), "recovery_chain": chain,
            "report_matches_recalculation": report_matches,
            "conclusion": report["conclusion"], "usage": report["usage"]}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    print(json.dumps(audit_run(args.directory), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
