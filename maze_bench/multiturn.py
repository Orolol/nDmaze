"""Run the independent V3 fixed-route memory pilot (does not modify V1/V2)."""

import argparse
import json
from pathlib import Path
import sys

from .credentials import load_env_file
from .providers import BackendError, ModelConfig, OpenRouterResponsesBackend
from .resilience import TransportRetryBackend
from .turn_probes import ExactTurnBackend, TurnPlan
from .turn_runner import audit_turn_run, load_turn_report, resume_turns, run_turns, turn_markdown


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "run", "resume", "analyze", "audit"))
    parser.add_argument("--backend", choices=("exact", "ignore-roll", "openrouter"), default="exact")
    parser.add_argument("--model", help="Explicit router slug, e.g. openai/gpt-5.6-luna")
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    parser.add_argument("--reasoning-effort", default="low")
    parser.add_argument("--max-output-tokens", type=int, default=4096)
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--transport-retries", type=int, choices=(0, 1, 2), default=0)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--source-run", type=Path)
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    parser.add_argument("--seed-start", type=int)
    parser.add_argument("--seeds", type=int, default=8)
    parser.add_argument("--last-k", type=int, default=4)
    parser.add_argument("--scratchpad-chars", type=int, default=4000)
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--max-calls", type=int, default=640)
    args = parser.parse_args(argv)
    try:
        if args.command != "plan" and args.output is None:
            parser.error("--output is required")
        if args.command == "audit":
            print(json.dumps(audit_turn_run(args.output), indent=2))
            return 0
        if args.command == "analyze":
            print(turn_markdown(load_turn_report(args.output)[1]))
            return 0
        start = args.seed_start if args.seed_start is not None else (30000 if args.split == "test" else 200)
        plan = TurnPlan(tuple(range(start, start + args.seeds)), args.split, args.last_k, args.scratchpad_chars)
        if args.command == "plan":
            print(json.dumps({"protocol": plan.manifest(), "episodes": plan.episodes()}, indent=2))
            return 0
        if args.backend == "openrouter":
            if not args.model:
                parser.error("--model must explicitly name the requested router model")
            load_env_file(args.env_file, {"OPENROUTER_API_KEY"})
            backend = OpenRouterResponsesBackend(ModelConfig(args.model, args.reasoning_effort,
                                                             args.max_output_tokens, None, args.timeout))
        else:
            backend = ExactTurnBackend(ignore_roll=args.backend == "ignore-roll")
        if args.transport_retries:
            backend = TransportRetryBackend(backend, args.transport_retries)

        def progress(index, total, turn_id):
            print(f"[{index}/{total}] {turn_id}", file=sys.stderr, flush=True)

        options = dict(concurrency=args.concurrency, max_calls=args.max_calls, progress=progress)
        if args.command == "resume":
            if args.source_run is None:
                parser.error("resume requires --source-run")
            report = resume_turns(args.source_run, backend, args.output, **options)
        else:
            report = run_turns(plan, backend, args.output, **options)
        print(turn_markdown(report))
        return 0
    except (BackendError, ValueError, OSError) as error:
        print(f"Experiment stopped: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
