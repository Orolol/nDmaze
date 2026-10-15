"""Prepare, run and analyze the preregistered H1 pose pilot, or run LLM quests."""

import argparse
import json
import os
from pathlib import Path
import signal
import sys

from .analysis import report_markdown
from .ablation import AblationPlan
from .codex_backend import CodexBackend, CodexConfig
from .credentials import load_env_file
from .environment import EnvironmentConfig, MazeEnvironment
from .experiments import load_probe_report, resume_probes, run_probes
from .corridors import default_orientation
from .generator import SIZES, GeneratorConfig, generate_world
from .llm_runner import MemoryConfig, run_llm_episode
from .micro import SCENARIOS, micro_world
from .ndprobes import NdExactBackend, NdPlan
from .probes import ProbePlan
from .timing import TimingPlan
from .resilience import TransportRetryBackend
from .providers import (BackendError, ExactProbeBackend, ModelConfig,
                        OpenAIResponsesBackend, OpenRouterResponsesBackend)


def csv_ints(value: str) -> tuple[int, ...]:
    try:
        return tuple(int(item) for item in value.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("Expected comma-separated integers") from None


def interruptible() -> None:
    """Make SIGINT and SIGTERM stop a run cleanly, even when launched in the
    background by a non-interactive shell, which ignores SIGINT for its jobs.
    The KeyboardInterrupt is recorded by the journal (abort.json)."""
    def stop(signum, frame):
        raise KeyboardInterrupt(f"stopped by signal {signum}")
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)


def main(argv: list[str] | None = None) -> int:
    interruptible()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "run", "resume", "analyze", "quest", "quest-resume"))
    parser.add_argument("--protocol", choices=("pose-v1", "disclosure-v2", "timing-v4", "nd-v1"), default="pose-v1")
    parser.add_argument("--backend", choices=("exact", "ignore-roll", "openai", "openrouter", "codex", "anthropic"),
                        default="exact")
    parser.add_argument("--model", default=os.environ.get("OPENAI_MODEL"))
    parser.add_argument("--reasoning-effort", default="low")
    parser.add_argument("--max-output-tokens", type=int, help="Responses API combined output/reasoning cap; default 4096")
    parser.add_argument("--temperature", type=float)
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--base-url")
    parser.add_argument("--api-key-env", help="Default: OPENAI_API_KEY or OPENROUTER_API_KEY for the selected backend")
    parser.add_argument("--provider", default="openai", help="Single allowed OpenRouter upstream slug")
    parser.add_argument("--env-file", type=Path, default=Path(".env"), help="Load only the selected API credential and OpenAI endpoint/model")
    parser.add_argument("--output", type=Path, help="A new artifact directory; for analyze, an existing run")
    parser.add_argument("--source-run", type=Path, help="For resume: an incomplete immutable source run")
    parser.add_argument("--seed-start", type=int)
    parser.add_argument("--seeds", type=int, help="Independent seeds; default 12 in V1, 16 in V2/V4")
    parser.add_argument("--lengths", type=csv_ints)
    parser.add_argument("--primary-length", type=int, default=24)
    parser.add_argument("--repeats", type=int, help="Default 1 in V1, 2 in V2/V4")
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    parser.add_argument("--max-calls", type=int, default=400)
    parser.add_argument("--concurrency", type=int, default=1, help="Independent probe HTTP calls in flight (1-16); quests stay sequential")
    parser.add_argument("--transport-retries", type=int, choices=(0, 1, 2), default=0,
                        help="Audited retries of transient transport failures only; never resample received answers")
    parser.add_argument("--scenario", choices=SCENARIOS, default=SCENARIOS[0])
    parser.add_argument("--seed", type=int, help="quest: generated world seed instead of a fixture scenario")
    parser.add_argument("--dimension", type=int, choices=(3, 4), default=4,
                        help="quest: generated world dimension (with --seed); fixtures are 3D")
    parser.add_argument("--landmarks", choices=("all", "sparse", "start-only", "none"), default="all",
                        help="quest: landmarks in every generated room, start + 20 %%, or start only")
    parser.add_argument("--orientation", choices=("global-up", "full-24", "full-192"),
                        help="quest: default full-192 in a 4D generated world, full-24 otherwise")
    parser.add_argument("--odometry", choices=("exact", "qualitative", "topology-only"), default="exact")
    parser.add_argument("--quest", choices=("chain", "scattered"), default="chain",
                        help="chain (keys inside chests) or scattered (keys lie in rooms far from their chests)")
    parser.add_argument("--chest-labels", choices=("numbered", "unlabeled"), default="numbered",
                        help="numbered or unlabeled chests (the matching key is found by trying)")
    parser.add_argument("--layout", choices=("compact", "stretched"), default="compact",
                        help="compact (original) or stretched: longer, straighter corridors")
    parser.add_argument("--size", choices=("XS", "S", "M", "L", "XL"),
                        help="quest: generated maze size; sets the step budget and scratchpad unless given")
    parser.add_argument("--step-budget", type=int, help="quest: default 80, or the size preset")
    parser.add_argument("--prompt-version", choices=("v1", "v2", "v3", "v4"), default="v4",
                        help="quest: v4 (default) compact context and incremental named notes; v3 "
                             "navigation_notes rewritten each turn; v2 drops the reasoning sentence; v1 = earliest")
    parser.add_argument("--purpose-statement", action="store_true",
                        help="quest: prepend a statement that the episode is a navigation benchmark")
    parser.add_argument("--last-k", type=int, default=4)
    parser.add_argument("--scratchpad-chars", type=int, help="quest: default 4000, or the size preset")
    args = parser.parse_args(argv)
    try:
        if args.command == "analyze":
            if args.output is None:
                parser.error("analyze requires --output pointing to an existing run")
            manifest, report = load_probe_report(args.output)
            print(report_markdown(report, manifest))
            return 0
        plan_type = {"pose-v1": ProbePlan, "disclosure-v2": AblationPlan, "timing-v4": TimingPlan,
                     "nd-v1": NdPlan}[args.protocol]
        defaults = plan_type()
        seed_start = args.seed_start if args.seed_start is not None else defaults.seeds[0]
        n_seeds = args.seeds if args.seeds is not None else len(defaults.seeds)
        plan = plan_type(tuple(range(seed_start, seed_start + n_seeds)), args.lengths or defaults.lengths,
                         args.repeats if args.repeats is not None else defaults.repeats, args.primary_length, args.split)
        if args.command == "plan":
            print(json.dumps({"protocol": plan.manifest(), "cases": [case.record() for case in plan.cases()]}, indent=2))
            return 0
        if args.output is None:
            parser.error("run and quest require --output naming a new artifact directory")
        if args.backend == "codex":
            if not args.model:
                parser.error("codex requires --model")
            if args.max_output_tokens is not None or args.temperature is not None:
                parser.error("Codex CLI does not expose temperature or generation token caps; use --backend openai")
            backend = CodexBackend(CodexConfig(args.model, args.reasoning_effort, args.timeout))
        elif args.backend == "anthropic":
            load_env_file(args.env_file, {"ANTHROPIC_API_KEY"})
            from .anthropic_backend import AnthropicMessagesBackend
            # Thinking shares max_tokens with the answer; 16000 leaves room at high effort.
            backend = AnthropicMessagesBackend(ModelConfig(
                args.model or "claude-opus-5-5", args.reasoning_effort,
                args.max_output_tokens if args.max_output_tokens is not None else 16000,
                args.temperature, args.timeout))
        elif args.backend in ("openai", "openrouter"):
            args.api_key_env = args.api_key_env or ("OPENROUTER_API_KEY" if args.backend == "openrouter" else "OPENAI_API_KEY")
            load_env_file(args.env_file, {args.api_key_env, "OPENAI_BASE_URL", "OPENAI_MODEL"})
            args.model = args.model or os.environ.get("OPENAI_MODEL")
            if not args.model:
                parser.error("openai requires --model or OPENAI_MODEL")
            config = ModelConfig(args.model, args.reasoning_effort,
                                 args.max_output_tokens if args.max_output_tokens is not None else 4096,
                                 args.temperature, args.timeout)
            if args.backend == "openrouter":
                backend = OpenRouterResponsesBackend(config, provider=args.provider,
                    base_url=args.base_url or "https://openrouter.ai/api/v1", api_key_env=args.api_key_env)
            else:
                backend = OpenAIResponsesBackend(config,
                    base_url=args.base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
                    api_key_env=args.api_key_env)
        elif args.protocol == "nd-v1":
            backend = NdExactBackend(ignore_twists=args.backend == "ignore-roll")
        else:
            backend = ExactProbeBackend(ignore_roll=args.backend == "ignore-roll")
        if args.transport_retries:
            backend = TransportRetryBackend(backend, args.transport_retries)

        def progress(index, total, case_id):
            print(f"[{index}/{total}] {case_id}", file=sys.stderr, flush=True)

        if args.command == "resume":
            if args.source_run is None:
                parser.error("resume requires --source-run")
            report = resume_probes(args.source_run, backend, args.output, max_calls=args.max_calls,
                                   concurrency=args.concurrency, progress=progress)
        elif args.command == "quest-resume":
            if args.source_run is None:
                parser.error("quest-resume requires --source-run (the interrupted episode)")
            from .llm_runner import resume_episode
            report = resume_episode(args.source_run, backend, args.output, progress=progress)
        elif args.command == "quest":
            if args.backend not in ("openai", "openrouter", "codex", "anthropic"):
                parser.error("quest requires an LLM backend; exact is a pose-probe control")
            preset = SIZES[args.size or "XS"]
            if args.size and args.seed is None:
                parser.error("--size applies to generated worlds (--seed)")
            args.step_budget = args.step_budget if args.step_budget is not None else preset.step_budget
            args.scratchpad_chars = (args.scratchpad_chars if args.scratchpad_chars is not None
                                     else preset.scratchpad_chars)
            if args.step_budget > args.max_calls:
                parser.error("Quest step budget exceeds --max-calls")
            world = (micro_world(args.scenario) if args.seed is None
                     else generate_world(args.seed, GeneratorConfig.for_size(args.size or "XS", args.layout, dimension=args.dimension,
                                                             landmarks=args.landmarks, quest=args.quest,
                                                             chest_labels=args.chest_labels)
                                    if args.size or args.layout != "compact"
                                    else GeneratorConfig(dimension=args.dimension, landmarks=args.landmarks,
                                                         quest=args.quest, chest_labels=args.chest_labels)).world)
            orientation = args.orientation or default_orientation(world.dimension).value
            environment = MazeEnvironment(world, EnvironmentConfig(orientation, args.odometry, args.step_budget))
            report = run_llm_episode(environment, backend, args.output,
                                     MemoryConfig(args.last_k, args.scratchpad_chars), progress=progress,
                                     purpose_statement=args.purpose_statement, prompt_version=args.prompt_version)
        else:
            report = run_probes(plan, backend, args.output, max_calls=args.max_calls,
                                concurrency=args.concurrency, progress=progress)
        print(json.dumps(report, indent=2))
        return 0
    except (BackendError, ValueError, OSError) as error:
        print(f"Experiment stopped: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
