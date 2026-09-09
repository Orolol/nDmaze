"""Bounded-memory quest runner with one inference per environment action."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path

from .environment import MazeEnvironment
from .experiments import Journal, source_manifest
from .generator import world_record
from .memory import BoundedMemory, system_prompt
from .probes import digest
from .providers import Backend


def action_schema() -> dict:
    variants = []
    for name, argument in (("move", "exit"), ("open", "object"), ("declare_home", None)):
        properties = {"action": {"type": "string", "enum": [name]}}
        if argument:
            properties[argument] = {"type": "integer"}
        variants.append({"type": "object", "properties": properties,
                         "required": list(properties), "additionalProperties": False})
    return {"type": "object", "properties": {"action": {"anyOf": variants},
                                               "scratchpad": {"type": "string"}},
            "required": ["action", "scratchpad"], "additionalProperties": False}


@dataclass(frozen=True)
class MemoryConfig:
    last_k: int = 4
    scratchpad_chars: int = 4000


def run_llm_episode(environment: MazeEnvironment, backend: Backend, directory: Path,
                    memory_config: MemoryConfig = MemoryConfig(), *, progress=None) -> dict:
    instructions = system_prompt(environment.config) + """
Return an object with exactly two fields: action (one structured action as
specified above), and scratchpad (the complete replacement persistent notes).
The scratchpad limit is given in context and counts Unicode code points.
An oversized scratchpad or malformed response consumes one invalid action;
previous notes are preserved. There is no free retry. Do not use external tools."""
    memory = BoundedMemory(instructions, last_k=memory_config.last_k, max_chars=memory_config.scratchpad_chars)
    manifest = {"kind": "llm_quest_episode", "created_at": datetime.now(timezone.utc).isoformat(),
                "environment": environment.report(), "world": world_record(environment.world),
                "memory": asdict(memory_config),
                "backend": backend.metadata(), "prompt": instructions, "schema": action_schema(),
                "source_files": source_manifest(), "history_policy": "stateless_calls_no_reasoning_reinjection"}
    manifest["manifest_hash"] = digest(manifest)
    journal = Journal(directory, manifest)
    observation = environment.observe()
    memory_errors = 0
    abort = None
    try:
        while not observation["done"]:
            context = memory.context(observation)
            context.pop("system")
            completion = backend.complete(instructions, json.dumps(context, ensure_ascii=False), action_schema())
            error = None
            action = None
            try:
                if completion.status != "completed":
                    raise ValueError("model_output_incomplete")
                value = json.loads(completion.text)
                if not isinstance(value, dict) or set(value) != {"action", "scratchpad"}:
                    raise ValueError("invalid_response_fields")
                candidate = value["action"]
                if not isinstance(candidate, dict) or candidate.get("action") not in ("move", "open", "declare_home"):
                    raise ValueError("invalid_action_shape")
                argument = {"move": "exit", "open": "object", "declare_home": None}[candidate["action"]]
                if set(candidate) != ({"action", argument} if argument else {"action"}):
                    raise ValueError("invalid_action_fields")
                if argument and type(candidate[argument]) is not int:
                    raise ValueError("invalid_action_argument")
                memory.update_scratchpad(value["scratchpad"])
                action = candidate
            except (ValueError, TypeError, RecursionError) as exception:
                error = str(exception)[:160]
                memory_errors += 1
            observation = environment.step(action)
            if error:
                observation["observation"]["events"].append("Invalid model response: " + error)
            memory.record(action, observation)
            journal.append({"step": environment.steps, "request": {"system": instructions, "user": context},
                            "completion": completion.record(), "action": action, "response_error": error,
                            "observation": observation, "scratchpad_chars": len(memory.scratchpad)})
            if progress:
                progress(environment.steps, environment.config.step_budget, environment.world.name)
    except BaseException as error:
        abort = journal.record_abort(error)
        raise
    finally:
        report = {"environment": environment.report(), "model_response_errors": memory_errors,
                  "calls": len(journal.rows), "complete": environment.done,
                  "resolved_models": sorted({row["completion"]["model"] for row in journal.rows})}
        if abort:
            report["abort"] = abort
        for field in ("input_tokens", "output_tokens", "reasoning_tokens"):
            values = [row["completion"].get(field) for row in journal.rows]
            report[field] = sum(values) if values and all(v is not None for v in values) else None
        journal.write_report(report, "# Épisode LLM\n\n" + json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return report
