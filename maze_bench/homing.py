"""Paired post-artifact continuations: initial-landmark reminder versus control.

Prepare without credentials; run a frozen plan; analyze or audit without network.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime, timezone
import json
from math import comb, isfinite
from pathlib import Path
import random
from statistics import mean
from threading import Lock

from .analysis import paired_statistics
from .credentials import load_env_file
from .environment import EnvironmentConfig, MazeEnvironment
from .experiments import Journal, source_manifest
from .generator import GeneratorConfig, baseline_check, generate_world
from .llm_runner import MemoryConfig, replay_quest, run_homing_continuation, run_llm_episode
from .probes import digest
from .providers import BackendError, ModelConfig, OpenRouterResponsesBackend
from .resilience import TransportRetryBackend


def binary_p(wins, losses):
    n = wins + losses
    return sum(comb(n, k) for k in range(wins, n + 1)) / 2 ** n


def binary_power(n, control, reminder, both):
    """Exact enumeration under a paired Bernoulli scenario, no estimated nuisance."""
    if (type(n) is not int or n < 1 or not 0 <= control <= 1 or not 0 <= reminder <= 1
            or not max(0, control + reminder - 1) <= both <= min(control, reminder)):
        raise ValueError("Invalid paired Bernoulli scenario")
    win, loss = reminder - both, control - both
    discordance = win + loss
    if discordance == 0:
        return 0.0
    theta = win / discordance
    power = 0.0
    for d in range(1, n + 1):
        pd = comb(n, d) * discordance ** d * (1 - discordance) ** (n - d)
        for w in range(d + 1):
            if binary_p(w, d - w) <= .05:
                power += pd * comb(d, w) * theta ** w * (1 - theta) ** (d - w)
    return power


def prepare(directory, *, seeds=tuple(range(2000, 2024)), split="test"):
    if split not in ("dev", "test") or not seeds or len(set(seeds)) != len(seeds):
        raise ValueError("Unique seeds and an explicit split are required")
    config = GeneratorConfig(dimension=3)  # homing-reminder-v1 is a frozen 3D protocol
    worlds = []
    for seed in seeds:
        generated = generate_world(seed, config)
        check = baseline_check(generated.world)
        if check["outcome"] != "success":
            raise ValueError(f"Mechanical baseline failed on seed {seed}; no silent replacement")
        worlds.append({"seed": seed, "world_hash": generated.record["world_hash"],
                       "generation_attempt": generated.attempt, "baseline": check})
    rng = random.Random(72931)
    cases = []
    for entry in worlds:
        order = ["control", "reminder"]
        rng.shuffle(order)
        cases.append({**entry, "branch_order": order})
    rng.shuffle(cases)
    protocol_path = Path(__file__).resolve().parent.parent / "docs" / "homing-reminder-v1-protocol.md"
    manifest = {"kind": "homing_reminder_experiment", "version": "homing-reminder-v1",
                "created_at": datetime.now(timezone.utc).isoformat(), "split": split,
                "source_files": source_manifest(), "protocol_text": protocol_path.read_text(),
                "generator_config": asdict(config), "cases": cases,
                "model_config": asdict(ModelConfig("openai/gpt-5.6-luna", "medium", 4096)),
                "provider": "openai", "transport_retries": 2,
                "orientation": "full-24", "odometry": "exact",
                "memory": asdict(MemoryConfig()), "prefix_budget": 80, "homing_budget": 40,
                "concurrency": 4, "max_cost_usd": .30 if split == "dev" else 2.70,
                "reservation_usd_per_call": .06, "max_input_bytes": 50000,
                "minimum_paired_seeds": 16, "sesoi": .40,
                "primary": "reminder minus control: successful home declaration within 40 actions",
                "decision": "complete test, >=16 eligible paired seeds, exact one-sided paired binary p <= .05",
                "power_scenarios": [
                    {"eligible_seeds": n, "control": .20, "reminder": rate, "both_success": both,
                     "power": binary_power(n, .20, rate, both)}
                    for n in (16, 20, 24) for rate in (.40, .60)
                    for both in (0, .20 * rate, .20)]}
    manifest["manifest_hash"] = digest(manifest)
    Journal(directory, manifest)
    return manifest


class BudgetedBackend:
    """Shared guard; unresolved transport charges retain their full reservation.

    This is a conservative stop on known costs, not a provider billing guarantee.
    Every received completion is returned to its journal even if usage is absent.
    """
    def __init__(self, backend, maximum, reservation=.06, max_input_bytes=50000):
        self.backend, self.maximum, self.reservation = backend, maximum, reservation
        self.max_input_bytes = max_input_bytes
        self.lock = Lock()
        self.known = self.held = 0.0
        self.blocked = False

    def metadata(self):
        return self.backend.metadata()

    def complete(self, system, user, schema):
        if len((system + user + json.dumps(schema)).encode()) > self.max_input_bytes:
            raise BackendError("Frozen conservative input bound exceeded")
        with self.lock:
            if self.blocked or self.known + self.held + self.reservation > self.maximum:
                raise BackendError("Experiment cost guard reached; no further requests")
            self.held += self.reservation
        try:
            completion = self.backend.complete(system, user, schema)
        except BaseException:
            with self.lock:
                self.blocked = True
            raise
        with self.lock:
            cost = completion.cost_usd
            if isinstance(cost, (int, float)) and isfinite(cost) and cost >= 0:
                unknown_attempts = sum(a.get("status") == "transport_error"
                                       for a in getattr(completion, "transport_attempts", ()))
                # Even a successful retry does not establish that preceding
                # timed-out attempts were unbilled. Keep their allowance.
                self.held -= self.reservation * (1 - unknown_attempts / 3)
                self.known += cost
                if cost > self.reservation:
                    self.blocked = True
            else:
                self.blocked = True
        return completion


def load_plan(directory):
    manifest = json.loads((directory / "manifest.json").read_text())
    if (manifest.get("kind") != "homing_reminder_experiment"
            or digest({k: v for k, v in manifest.items() if k != "manifest_hash"}) != manifest["manifest_hash"]):
        raise ValueError("Homing plan hash or kind mismatch")
    return manifest


def run(directory):
    manifest = load_plan(directory)
    if manifest["source_files"] != source_manifest():
        raise ValueError("Source changed after plan was frozen; prepare a new plan")
    # Run once only. A received episode is never resampled after a failure.
    with (directory / "execution.json").open("x") as file:
        json.dump({"started_at": datetime.now(timezone.utc).isoformat(),
                   "manifest_hash": manifest["manifest_hash"]}, file)
    load_env_file(Path(".env"), {"OPENROUTER_API_KEY"})
    backend = BudgetedBackend(TransportRetryBackend(OpenRouterResponsesBackend(
        ModelConfig(**manifest["model_config"]), provider=manifest["provider"]),
        manifest["transport_retries"]), manifest["max_cost_usd"],
        manifest["reservation_usd_per_call"], manifest["max_input_bytes"])

    def case_run(case):
        seed = case["seed"]
        generated = generate_world(seed, GeneratorConfig(**{"dimension": 3, **manifest["generator_config"]}))
        if generated.record["world_hash"] != case["world_hash"]:
            raise ValueError("Frozen world changed")
        prefix = directory / f"s{seed}-prefix"
        environment = MazeEnvironment(generated.world, EnvironmentConfig(
            manifest["orientation"], manifest["odometry"], manifest["prefix_budget"]))
        report = run_llm_episode(environment, backend, prefix, MemoryConfig(**manifest["memory"]),
                                 stop_at_artifact=True)
        print(f"seed {seed}: prefix {report['stop_reason']}, {report['calls']} calls", flush=True)
        if not environment.artifact or environment.done:
            return
        for arm in case["branch_order"]:
            report = run_homing_continuation(prefix, backend, directory / f"s{seed}-{arm}",
                                             reminder=arm == "reminder", action_budget=manifest["homing_budget"])
            print(f"seed {seed}: {arm} {report['environment']['outcome']}, {report['calls']} calls", flush=True)

    failures = []
    try:
        with ThreadPoolExecutor(max_workers=manifest["concurrency"]) as executor:
            futures = {executor.submit(case_run, case): case["seed"] for case in manifest["cases"]}
            for future in as_completed(futures):
                if future.cancelled():
                    continue
                try:
                    future.result()
                except Exception as error:
                    failures.append({"seed": futures[future], "type": type(error).__name__,
                                     "reason": str(error) if isinstance(error, BackendError) else "Local failure"})
                    for pending in futures:
                        pending.cancel()
    finally:
        report = analyze(directory)
        report["execution_failures"] = failures
        report["cost_guard"] = {"known_usd": backend.known, "held_usd": backend.held,
                                 "limit_usd": backend.maximum, "blocked": backend.blocked}
        with (directory / "report.json").open("x") as file:
            json.dump(report, file, indent=2)
            file.write("\n")
    return report


def analyze(directory):
    manifest = load_plan(directory)
    entries, ids, costs, models = [], [], [], set()
    differences = []
    complete = True
    for case in manifest["cases"]:
        entry = {"seed": case["seed"]}
        prefix_path = directory / f"s{case['seed']}-prefix"
        if not (prefix_path / "report.json").exists():
            entries.append({**entry, "status": "missing_prefix"})
            complete = False
            continue
        env, _, original, rows, prefix = replay_quest(prefix_path)
        if (original["world"]["world_hash"] != case["world_hash"]
                or original["source_files"] != manifest["source_files"]
                or original["environment"]["orientation"] != manifest["orientation"]
                or original["environment"]["step_budget"] != manifest["prefix_budget"]
                or original["memory"] != manifest["memory"] or not original.get("stop_at_artifact")
                or any(original["backend"].get(k) != v for k, v in manifest["model_config"].items())):
            raise ValueError("Prefix disagrees with frozen experiment")
        episodes = [(original, rows)]
        entry["prefix"] = prefix
        if not prefix["phase_complete"]:
            entry["status"] = "incomplete_prefix"
            complete = False
        elif not env.artifact or env.done:
            entry["status"] = "ineligible_prefix"
        else:
            arms = {}
            for arm in ("control", "reminder"):
                branch_path = directory / f"s{case['seed']}-{arm}"
                if not (branch_path / "report.json").exists():
                    continue
                _, _, branch, branch_rows, report = replay_quest(branch_path)
                if (not branch.get("continuation")
                        or branch["continuation"]["parent_manifest_hash"] != original["manifest_hash"]
                        or branch["continuation"]["action_budget"] != manifest["homing_budget"]
                        or (branch.get("initial_landmark_reminder") is not None) != (arm == "reminder")):
                    raise ValueError("Branch disagrees with frozen experiment")
                arms[arm] = report
                episodes.append((branch, branch_rows))
            entry["arms"] = arms
            if len(arms) == 2 and all(r["complete"] for r in arms.values()):
                entry["status"] = "paired"
                differences.append(int(arms["reminder"]["homing_diagnostics"]["declaration_success"])
                                   - int(arms["control"]["homing_diagnostics"]["declaration_success"]))
            else:
                entry["status"] = "incomplete_pair"
                complete = False
        for episode, episode_rows in episodes:
            for row in episode_rows:
                ids.append(row["completion"].get("response_id"))
                costs.append(row["completion"].get("cost_usd"))
                models.add(row["completion"]["model"])
        entries.append(entry)
    if any(not value for value in ids) or len(set(ids)) != len(ids):
        raise ValueError("Missing or duplicate response IDs across experiment")
    stats = paired_statistics(differences)
    wins, losses = sum(d == 1 for d in differences), sum(d == -1 for d in differences)
    stats.update(p_one_sided=binary_p(wins, losses), p_method="exact_paired_binary",
                 reminder_only_success=wins, control_only_success=losses)
    summaries = {}
    paired = [entry for entry in entries if entry["status"] == "paired"]
    for arm in ("control", "reminder"):
        reports = [entry["arms"][arm] for entry in paired]
        summaries[arm] = {key: sum(report["homing_diagnostics"][key] for report in reports)
                          for key in ("declaration_success", "wrong_declaration", "reached_home_after_artifact",
                                      "home_decision_opportunities", "missed_home_declarations")}
        summaries[arm]["episodes"] = len(reports)
        summaries[arm]["success_rate"] = mean(r["homing_diagnostics"]["declaration_success"] for r in reports) if reports else None
    eligible_inference = (complete and manifest["split"] == "test"
                          and len(differences) >= manifest["minimum_paired_seeds"] and len(models) == 1)
    conclusion = ("reminder_effect_supported_for_eligible_prefixes_not_H1" if stats["p_one_sided"] <= .05
                  else "reminder_effect_not_established") if eligible_inference else "descriptive_only_no_confirmatory_inference"
    return {"manifest_hash": manifest["manifest_hash"], "complete": complete,
            "conclusion": conclusion, "planned_seeds": len(entries), "paired_seeds": len(paired),
            "ineligible_prefixes": sum(e["status"] == "ineligible_prefix" for e in entries),
            "primary": stats, "arms": summaries, "entries": entries,
            "calls": len(ids), "resolved_models": sorted(models),
            "cost_usd": sum(costs) if all(c is not None for c in costs) else None,
            "scope": "Total effect of restoring the initial landmark after a shared artifact prefix; not internal recognition or pose accuracy"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "run", "analyze"))
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--seed-start", type=int, default=2000)
    parser.add_argument("--seeds", type=int, default=24)
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            report = prepare(args.output, seeds=tuple(range(args.seed_start, args.seed_start + args.seeds)), split=args.split)
        elif args.command == "run":
            report = run(args.output)
        else:
            report = analyze(args.output)
        print(json.dumps(report, indent=2))
        return 0
    except (ValueError, OSError, BackendError) as error:
        print(f"Homing experiment stopped: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
