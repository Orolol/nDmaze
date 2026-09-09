"""Inspect generated worlds or select an auditable list of seeds.

Usage:
  python -m maze_bench.generate show --seed 7
  python -m maze_bench.generate select --seed-start 1000 --count 16 --output results/seeds-v1.json
"""

import argparse
import json
from pathlib import Path
import sys

from .corridors import OrientationMode
from .generator import GeneratorConfig, baseline_check, generate_world, select_seeds


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("show", "select"))
    parser.add_argument("--seed", type=int, help="show: generator seed")
    parser.add_argument("--seed-start", type=int, help="select: first seed scanned")
    parser.add_argument("--count", type=int, help="select: seeds to accept")
    parser.add_argument("--max-scan", type=int, help="select: seeds scanned at most; default 4 × count")
    parser.add_argument("--min-recall-events", type=int, default=1)
    parser.add_argument("--output", type=Path, help="select: new JSON file; never overwritten")
    for field in ("rooms", "chests", "loops", "min-length", "max-length", "extent"):
        parser.add_argument("--" + field, type=int)
    parser.add_argument("--twist-probability", type=float)
    args = parser.parse_args(argv)
    overrides = {name: value for name, value in (
        ("rooms", args.rooms), ("chests", args.chests), ("loops", args.loops), ("min_length", args.min_length),
        ("max_length", args.max_length), ("extent", args.extent), ("twist_probability", args.twist_probability))
        if value is not None}
    try:
        config = GeneratorConfig(**overrides)
        if args.command == "show":
            if args.seed is None:
                parser.error("show requires --seed")
            generated = generate_world(args.seed, config)
            checks = {mode.value: baseline_check(generated.world, mode)
                      for mode in (OrientationMode.FULL_24, OrientationMode.GLOBAL_UP)}
            print(json.dumps({**generated.record, "baseline": checks}, indent=2))
            return 0
        if args.seed_start is None or args.count is None:
            parser.error("select requires --seed-start and --count")
        selection = select_seeds(args.seed_start, args.count, config, max_scan=args.max_scan,
                                 min_recall_events=args.min_recall_events)
        text = json.dumps(selection, indent=2)
        if args.output is not None:
            with args.output.open("x") as file:
                file.write(text + "\n")
        print(text)
        return 0 if selection["complete"] else 1
    except (ValueError, OSError) as error:
        print(f"Generation stopped: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
