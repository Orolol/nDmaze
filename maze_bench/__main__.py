"""Run a scripted engine smoke check, or play through structured JSON actions."""

import argparse
import json
import sys

from .corridors import OrientationMode
from .baseline import ExactMapAgent
from .environment import EnvironmentConfig, MazeEnvironment, OdometryMode
from .memory import system_prompt
from .generator import GeneratorConfig, generate_world
from .micro import DEMO_ROUTE, SCENARIOS, micro_world


def run_demo(environment: MazeEnvironment) -> list[dict]:
    """Oracle-assisted fixture replay, for engine validation ONLY."""
    transcript = [{"observation": environment.observe()}]
    for destination in DEMO_ROUTE:
        if destination == "open":
            action = {"action": "open", "object": 1}
        elif destination == "declare_home":
            action = {"action": "declare_home"}
        else:
            exit_id = next(index for index, (_, edge) in enumerate(environment._exits(), 1)
                           if edge.other(environment.node) == destination)
            action = {"action": "move", "exit": exit_id}
        transcript.append({"action": action, "observation": environment.step(action)})
        if environment.done:
            break
    return transcript


def run_baseline(environment: MazeEnvironment) -> list[dict]:
    if environment.config.odometry != OdometryMode.EXACT:
        raise ValueError("The reference map agent requires exact odometry")
    agent = ExactMapAgent()
    observation = environment.observe()
    transcript = [{"observation": observation}]
    while not observation["done"]:
        action = agent.act(observation)
        observation = environment.step(action)
        transcript.append({"action": action, "observation": observation})
    return transcript


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("demo", "baseline", "play"))
    parser.add_argument("--scenario", choices=SCENARIOS, default=SCENARIOS[0])
    parser.add_argument("--seed", type=int, help="Play or run the baseline in a generated world instead of a fixture")
    parser.add_argument("--orientation", choices=("global-up", "full-24"), default="full-24")
    parser.add_argument("--odometry", choices=list(OdometryMode), default="exact")
    parser.add_argument("--step-budget", type=int, default=200)
    parser.add_argument("--recall-beta", type=float, default=3)
    parser.add_argument("--matrix", action="store_true", help="Run both fixtures in all supported conditions")
    parser.add_argument("--verbose", action="store_true", help="Include the demo transcript")
    args = parser.parse_args(argv)
    if args.matrix and args.command == "play":
        parser.error("--matrix is only available for demo and baseline")
    if args.command == "baseline" and args.odometry != "exact":
        parser.error("baseline requires --odometry exact")
    if args.seed is not None and (args.command == "demo" or args.matrix):
        parser.error("--seed applies to baseline and play without --matrix; the demo route is fixture-specific")
    try:
        config = EnvironmentConfig(OrientationMode(args.orientation), OdometryMode(args.odometry),
                                   args.step_budget, args.recall_beta)
    except ValueError as error:
        parser.error(str(error))
    runner = run_baseline if args.command == "baseline" else run_demo
    kind = ("exact_observation_only_baseline_unbounded_memory" if args.command == "baseline"
            else "engine_smoke_check_not_agent_result")
    if args.matrix:
        reports = []
        for scenario in SCENARIOS:
            for orientation in (OrientationMode.GLOBAL_UP, OrientationMode.FULL_24):
                for odometry in ((OdometryMode.EXACT,) if args.command == "baseline" else OdometryMode):
                    environment = MazeEnvironment(micro_world(scenario), EnvironmentConfig(
                        orientation, odometry, args.step_budget, args.recall_beta))
                    runner(environment)
                    reports.append(environment.report())
        print(json.dumps({"kind": kind, "runs": reports}, indent=2))
        return 0 if all(report["outcome"] == "success" for report in reports) else 1

    world = micro_world(args.scenario) if args.seed is None else generate_world(args.seed, GeneratorConfig()).world
    environment = MazeEnvironment(world, config)
    if args.command in ("demo", "baseline"):
        transcript = runner(environment)
        if args.verbose:
            for entry in transcript:
                print(json.dumps(entry))
        print(json.dumps({"kind": kind, "report": environment.report()}, indent=2))
        return 0 if environment.outcome == "success" else 1

    print(json.dumps({"system": system_prompt(config), "observation": environment.observe()}), flush=True)
    for line in sys.stdin:
        try:
            action = json.loads(line)
        except (ValueError, RecursionError):
            action = None  # Malformed JSON consumes an invalid step, never a free retry.
        print(json.dumps(environment.step(action)), flush=True)
        if environment.done:
            print(json.dumps({"evaluator_report": environment.report()}), flush=True)
            return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
