"""Bounded-memory quest runner with one inference per environment action."""

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path

from .environment import EnvironmentConfig, MazeEnvironment
from .experiments import Journal, source_manifest
from .generator import world_record
from .memory import BoundedMemory, system_prompt, world_rules
from .probes import digest
from .providers import Backend, Completion


def notes_field(prompt_version: str = "v1") -> str:
    """Name of the memory field in the answer: "scratchpad" up to v2,
    "navigation_notes" in v3, "notes_update" (incremental entries) in v4."""
    return {"v3": "navigation_notes", "v4": NOTES_UPDATE}.get(prompt_version, "scratchpad")


NOTES_UPDATE = "notes_update"
NOTE_KEY_CHARS = 64


def notes_update_schema() -> dict:
    entry = {"type": "object", "properties": {"key": {"type": "string"}, "text": {"type": "string"}},
             "required": ["key", "text"], "additionalProperties": False}
    return {"type": "object", "properties": {"set": {"type": "array", "items": entry},
                                             "delete": {"type": "array", "items": {"type": "string"}}},
            "required": ["set", "delete"], "additionalProperties": False}


def apply_notes_update(current: str, update: object) -> str:
    """v4 notes are named entries, stored as compact JSON. Deletions first,
    then each set entry creates or replaces one key; others are unchanged."""
    if not isinstance(update, dict) or set(update) != {"set", "delete"} \
            or not isinstance(update["set"], list) or not isinstance(update["delete"], list):
        raise ValueError("invalid_notes_update")
    notes = json.loads(current) if current else {}
    for key in update["delete"]:
        if not isinstance(key, str):
            raise ValueError("invalid_notes_update")
        notes.pop(key, None)
    for entry in update["set"]:
        if (not isinstance(entry, dict) or set(entry) != {"key", "text"} or not isinstance(entry["key"], str)
                or not isinstance(entry["text"], str) or not 1 <= len(entry["key"]) <= NOTE_KEY_CHARS):
            raise ValueError("invalid_notes_update")
        notes[entry["key"]] = entry["text"]
    return json.dumps(notes, ensure_ascii=False, separators=(",", ":"))


def action_schema(prompt_version: str = "v1") -> dict:
    field = notes_field(prompt_version)
    variants = []
    for name, argument in (("move", "exit"), ("open", "object"), ("declare_home", None)):
        properties = {"action": {"type": "string", "enum": [name]}}
        if argument:
            properties[argument] = {"type": "integer"}
        variants.append({"type": "object", "properties": properties,
                         "required": list(properties), "additionalProperties": False})
    return {"type": "object", "properties": {"action": {"anyOf": variants},
                                               field: notes_update_schema() if field == NOTES_UPDATE
                                               else {"type": "string"}},
            "required": ["action", field], "additionalProperties": False}


@dataclass(frozen=True)
class MemoryConfig:
    last_k: int = 4
    scratchpad_chars: int = 4000


# Optional, truthful statement of what the episode is for. Off by default, so
# earlier prompts are unchanged; recorded in the manifest when used.
PURPOSE_STATEMENT = """This is a research benchmark that evaluates spatial orientation and
navigation in a simulated maze. You play the agent and choose one action per
turn. The scratchpad holds your own navigation notes for the game (map,
orientation, landmarks, quest progress); it is the game's working memory
between turns.
"""


# Prompt versions. v1: original wording, kept for every earlier run. v2
# (2026-10-08): the sentence about intermediate reasoning is removed; the
# scratchpad is described only as the persistent memory between turns. v3
# (2026-10-09), following Anthropic's guidance on reasoning_extraction
# refusals: no open-ended "scratchpad"; the field is navigation_notes, asked as
# a brief summary of navigation facts, never as the model's reasoning.
PROMPT_VERSIONS = ("v1", "v2", "v3", "v4")
REASONING_SENTENCE = "interactions. Intermediate reasoning is not retained."
SCRATCHPAD_SENTENCE = ("Your scratchpad is the only persistent free-form memory outside the retained\n"
                       "interactions.")
NOTES_SENTENCE = """Your navigation notes are the only persistent memory outside the retained
interactions. Keep them a brief summary of navigation facts: your position and
orientation relative to your initial frame, known chambers and their
connections, and quest progress."""
PURPOSE_STATEMENT_V3 = """This is a research benchmark that evaluates spatial orientation and
navigation in a simulated maze. You play the agent and choose one action per
turn. Your navigation notes are the game's memory between turns.
"""
RETURN_V1 = """
Return an object with exactly two fields: action (one structured action as
specified above), and scratchpad (the complete replacement persistent notes).
The scratchpad limit is given in context and counts Unicode code points.
An oversized scratchpad or malformed response consumes one invalid action;
previous notes are preserved. There is no free retry. Do not use external tools."""
# v4 (2026-10-15): same rules as v3; notes become named entries updated
# incrementally, and the context is sent without duplicated or constant fields.
NOTES_SENTENCE_V4 = """Your navigation notes are the only persistent memory outside the retained
interactions. They are named entries, each a brief summary of navigation facts
(for example your map, the starting chamber, chests and keys, quest progress).
Entries persist between turns; each turn you send only the entries you change."""
RETURN_V4 = """
Return an object with exactly two fields: action (one structured action as
specified above), and notes_update, with set (entries to create or replace,
each a key and its complete new text) and delete (keys of entries to remove).
Entries you do not mention are kept unchanged. The notes limit is given in
context and counts the characters of the notes as serialized there. Oversized
notes or a malformed response consume one invalid action; previous notes are
preserved. There is no free retry. Do not use external tools."""
RETURN_V3 = """
Return an object with exactly two fields: action (one structured action as
specified above), and navigation_notes (the complete replacement notes, a
brief summary of navigation facts). The navigation notes limit is given in
context and counts Unicode code points. Oversized notes or a malformed
response consume one invalid action; previous notes are preserved. There is no
free retry. Do not use external tools."""


def has_purpose_statement(instructions: str) -> bool:
    return instructions.startswith((PURPOSE_STATEMENT, PURPOSE_STATEMENT_V3))


def quest_instructions(config: EnvironmentConfig, purpose_statement: bool = False,
                       prompt_version: str = "v1", world=None) -> str:
    text = _quest_instructions(config, purpose_statement, prompt_version)
    if world is None:
        return text
    return world_rules(text, world.quest_mode, world.chest_labels_visible)


def _quest_instructions(config: EnvironmentConfig, purpose_statement: bool = False,
                        prompt_version: str = "v1") -> str:
    if prompt_version not in PROMPT_VERSIONS:
        raise ValueError(f"Prompt version must be one of {', '.join(PROMPT_VERSIONS)}")
    rules = system_prompt(config)
    if prompt_version != "v1":
        if REASONING_SENTENCE not in rules:
            raise AssertionError("Prompts v2 to v4 expect the v1 reasoning sentence")
        rules = rules.replace(REASONING_SENTENCE, "interactions.")
    if prompt_version in ("v3", "v4"):
        if SCRATCHPAD_SENTENCE not in rules:
            raise AssertionError("Prompts v3 and v4 expect the scratchpad sentence")
        if prompt_version == "v4":
            rules = rules.replace(SCRATCHPAD_SENTENCE, NOTES_SENTENCE_V4)
            return (PURPOSE_STATEMENT_V3 if purpose_statement else "") + rules + RETURN_V4
        rules = rules.replace(SCRATCHPAD_SENTENCE, NOTES_SENTENCE)
        return (PURPOSE_STATEMENT_V3 if purpose_statement else "") + rules + RETURN_V3
    return (PURPOSE_STATEMENT if purpose_statement else "") + rules + RETURN_V1


def apply_completion(environment, memory, completion, field="scratchpad"):
    """One received answer costs one action, including malformed answers."""
    error, action = None, None
    try:
        if completion.status != "completed":
            raise ValueError("model_output_incomplete")
        value = json.loads(completion.text)
        if not isinstance(value, dict) or set(value) != {"action", field}:
            raise ValueError("invalid_response_fields")
        candidate = value["action"]
        if not isinstance(candidate, dict) or candidate.get("action") not in ("move", "open", "declare_home"):
            raise ValueError("invalid_action_shape")
        argument = {"move": "exit", "open": "object", "declare_home": None}[candidate["action"]]
        if set(candidate) != ({"action", argument} if argument else {"action"}):
            raise ValueError("invalid_action_fields")
        if argument and type(candidate[argument]) is not int:
            raise ValueError("invalid_action_argument")
        memory.update_scratchpad(apply_notes_update(memory.scratchpad, value[field]) if field == NOTES_UPDATE
                                 else value[field])
        action = candidate
    except (ValueError, TypeError, RecursionError) as exception:
        error = str(exception)[:160]
    observation = environment.step(action)
    if error:
        observation["observation"]["events"].append("Invalid model response: " + error)
    memory.record(action, observation)
    return action, error, observation


def compact_view(observation: dict) -> dict:
    """v4: a chamber and its traversal, without constant or repeated fields.
    Exits map their number to their local direction."""
    local = observation["observation"]
    view = {"landmark": local["landmark"],
            "exits": {str(exit_["id"]): exit_["direction"] for exit_ in local["exits"]},
            "objects": local["objects"], "events": local["events"]}
    if observation["traversal"] is not None:
        view["traversal"] = observation["traversal"]
    return view


def visible_context(memory, observation, initial_landmark=None, field="scratchpad"):
    if field == NOTES_UPDATE:
        context = memory.context(observation)
        compact = {"step": observation["step"], "inventory": observation["inventory"],
                   "observation": compact_view(observation),
                   "recent": [{"action": item["action"], **compact_view(item["observation"])}
                              for item in context["last_interactions"]],
                   "notes": json.loads(context["scratchpad"]) if context["scratchpad"] else {},
                   "notes_limit_chars": context["scratchpad_limit_chars"]}
        if initial_landmark is not None:
            compact["persistent_initial_landmark"] = initial_landmark
        return compact
    context = memory.context(observation)
    context.pop("system")
    if field != "scratchpad":
        context[field] = context.pop("scratchpad")
        context[f"{field}_limit_chars"] = context.pop("scratchpad_limit_chars")
    if initial_landmark is not None:
        # Only an observation available at step zero; never current hidden pose,
        # a node ID, a compass, or an oracle comparison with the current room.
        context["persistent_initial_landmark"] = initial_landmark
    return context


class HomingDiagnostics:
    """Evaluator-only occupancy/declaration measurements, not inferred beliefs."""
    def __init__(self, environment):
        self.home_observation_steps = []
        self.home_decision_opportunities = 0
        self.missed_home_declarations = 0
        self.observe(environment)

    def observe(self, environment):
        if environment.artifact and environment.node == environment.world.start:
            if environment.steps not in self.home_observation_steps:
                self.home_observation_steps.append(environment.steps)

    def record(self, environment):
        return {"artifact_acquired": environment.artifact,
                "reached_home_after_artifact": bool(self.home_observation_steps),
                "home_observation_steps": self.home_observation_steps,
                "home_decision_opportunities": self.home_decision_opportunities,
                "missed_home_declarations": self.missed_home_declarations,
                "declaration_success": environment.outcome == "success",
                "wrong_declaration": environment.outcome == "wrong_home",
                "interpretation": "Occupancy and actions only; no claim about internal pose or recognition"}


def episode_report(environment, rows, diagnostics, stop_at_artifact=False, abort=None):
    report = {"environment": environment.report(),
              "model_response_errors": sum(row["response_error"] is not None for row in rows),
              "calls": len(rows), "complete": environment.done,
              "resolved_models": sorted({row["completion"]["model"] for row in rows}),
              "homing_diagnostics": diagnostics.record(environment),
              "phase_complete": environment.done or (stop_at_artifact and environment.artifact),
              "stop_reason": ("artifact_acquired" if stop_at_artifact and environment.artifact
                              else environment.outcome)}
    if abort:
        report["abort"] = abort
    for field in ("input_tokens", "output_tokens", "reasoning_tokens", "cost_usd"):
        values = [row["completion"].get(field) for row in rows]
        report[field] = sum(values) if values and all(v is not None for v in values) else None
    return report


def run_llm_episode(environment: MazeEnvironment, backend: Backend, directory: Path,
                    memory_config: MemoryConfig = MemoryConfig(), *, progress=None,
                    stop_at_artifact=False, purpose_statement=False, prompt_version="v1") -> dict:
    instructions = quest_instructions(environment.config, purpose_statement, prompt_version, environment.world)
    memory = BoundedMemory(instructions, last_k=memory_config.last_k, max_chars=memory_config.scratchpad_chars)
    return _execute_episode(environment, backend, directory, memory_config, memory,
                            stop_at_artifact=stop_at_artifact, progress=progress, prompt_version=prompt_version)


def run_homing_continuation(source: Path, backend: Backend, directory: Path, *,
                            reminder: bool, action_budget: int = 40, progress=None) -> dict:
    if type(action_budget) is not int or action_budget < 1:
        raise ValueError("Homing action budget must be a positive integer")
    environment, memory, manifest, rows, _ = replay_quest(source)
    if manifest.get("continuation") or not manifest.get("stop_at_artifact"):
        raise ValueError("A continuation requires an acquisition-only prefix")
    if not environment.artifact or environment.done:
        raise ValueError("Prefix must acquire the artifact before its action budget expires")
    if manifest["source_files"] != source_manifest() or manifest["backend"] != backend.metadata():
        raise ValueError("Continuation requires unchanged source and backend settings")
    environment.config = replace(environment.config, step_budget=environment.steps + action_budget)
    continuation = {"parent_directory": str(source.resolve()),
                    "parent_manifest_hash": manifest["manifest_hash"],
                    "parent_trials_hash": digest(rows), "prefix_steps": environment.steps,
                    "action_budget": action_budget}
    return _execute_episode(environment, backend, directory, MemoryConfig(**manifest["memory"]),
                            memory, continuation=continuation, reminder=reminder, progress=progress,
                            prompt_version=manifest.get("prompt_version", "v1"))


def resume_episode(source: Path, backend: Backend, directory: Path, *, progress=None) -> dict:
    """Continue an interrupted episode in a new directory. Calls are stateless,
    so the next request is fully determined by the parent's journal: the state
    is rebuilt by exact replay, then the episode goes on with the same world,
    prompt, memory and backend settings. Source code may differ (fixes) and is
    recorded; every inherited answer is re-verified by replay."""
    environment, memory, manifest, rows, _ = replay_quest(source)
    if environment.done:
        raise ValueError("The source episode is already finished")
    if manifest.get("stop_at_artifact"):
        raise ValueError("Acquisition-only prefixes are continued by the homing protocol, not resumed")
    if manifest["backend"] != backend.metadata():
        raise ValueError("Resume requires the backend settings of the source episode")
    continuation = {"kind": "resume", "parent_directory": str(source.resolve()),
                    "parent_manifest_hash": manifest["manifest_hash"],
                    "parent_trials_hash": digest(rows), "prefix_steps": environment.steps,
                    "parent_source_files": manifest["source_files"]}
    return _execute_episode(environment, backend, directory, MemoryConfig(**manifest["memory"]),
                            memory, continuation=continuation, progress=progress,
                            prompt_version=manifest.get("prompt_version", "v1"))


def _execute_episode(environment, backend, directory, memory_config, memory, *,
                     stop_at_artifact=False, continuation=None, reminder=False, progress=None,
                     prompt_version="v1"):
    instructions = memory.instructions
    initial_landmark = environment.world.rooms[environment.world.start].landmark if reminder else None
    manifest = {"kind": "llm_quest_episode", "created_at": datetime.now(timezone.utc).isoformat(),
                "runner_version": "quest-v2", "stop_at_artifact": stop_at_artifact,
                "continuation": continuation, "initial_landmark_reminder": initial_landmark,
                "environment": environment.report(), "world": world_record(environment.world),
                "memory": asdict(memory_config),
                "backend": backend.metadata(), "prompt": instructions, "schema": action_schema(prompt_version),
                "source_files": source_manifest(), "history_policy": "stateless_calls_no_reasoning_reinjection",
                **({"purpose_statement": True} if has_purpose_statement(instructions) else {}),
                **({"prompt_version": prompt_version} if prompt_version != "v1" else {})}
    manifest["manifest_hash"] = digest(manifest)
    journal = Journal(directory, manifest)
    observation = environment.observe()
    diagnostics = HomingDiagnostics(environment)
    abort = None
    try:
        while not observation["done"] and not (stop_at_artifact and environment.artifact):
            context = visible_context(memory, observation, initial_landmark, notes_field(prompt_version))
            separators = (",", ":") if prompt_version == "v4" else None
            completion = backend.complete(instructions, json.dumps(context, ensure_ascii=False, separators=separators),
                                          action_schema(prompt_version))
            at_home = environment.artifact and environment.node == environment.world.start
            action, error, observation = apply_completion(environment, memory, completion,
                                                          notes_field(prompt_version))
            if at_home:
                diagnostics.home_decision_opportunities += 1
                diagnostics.missed_home_declarations += action != {"action": "declare_home"}
            diagnostics.observe(environment)
            journal.append({"step": environment.steps, "request": {"system": instructions, "user": context},
                            "completion": completion.record(), "action": action, "response_error": error,
                            "observation": observation, "scratchpad_chars": len(memory.scratchpad)})
            if progress:
                progress(environment.steps, environment.config.step_budget, environment.world.name)
    except BaseException as error:
        abort = journal.record_abort(error)
        raise
    finally:
        report = episode_report(environment, journal.rows, diagnostics, stop_at_artifact, abort)
        journal.write_report(report, "# Épisode LLM\n\n" + json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return report


def replay_quest(directory: Path):
    """Read-only verification of worlds, lineage, exact inputs, actions and scores."""
    from .corridors import Corridor, Twist
    from .world import World, Room, Edge
    manifest = json.loads((directory / "manifest.json").read_text())
    if digest({k: v for k, v in manifest.items() if k != "manifest_hash"}) != manifest["manifest_hash"]:
        raise ValueError("Quest manifest hash mismatch")
    if manifest.get("kind") != "llm_quest_episode":
        raise ValueError("Not a quest episode")
    saved = manifest["world"]
    world = World(tuple(Room(**{**r, "position": tuple(r["position"])}) for r in saved["rooms"]),
                  tuple(Edge(e["id"], e["source"], e["target"],
                             Corridor(tuple(map(tuple, e["cells"])), tuple(Twist(**t) for t in e["twists"])))
                        for e in saved["edges"]), saved["start"], name=saved["name"],
                  opened_chests_visible=saved.get("opened_chests_visible", True),
                  chest_labels_visible=saved.get("chest_labels_visible", True))
    if json.loads(json.dumps(world_record(world))) != saved:
        raise ValueError("Quest world hash mismatch")
    config = EnvironmentConfig(**{k: manifest["environment"][k]
                                  for k in ("orientation", "odometry", "step_budget", "recall_beta")})
    # The flag was not recorded for v3 prompts before 2026-10-09; the stored
    # prompt itself says whether it starts with a purpose statement.
    purpose = manifest.get("purpose_statement", False) or has_purpose_statement(manifest["prompt"])
    if (manifest["prompt"] != quest_instructions(config, purpose, manifest.get("prompt_version", "v1"), world)
            or manifest["schema"] != action_schema(manifest.get("prompt_version", "v1"))):
        raise ValueError("Quest prompt or response schema mismatch")
    parent = manifest.get("continuation")
    if parent and parent.get("kind") == "resume":
        environment, memory, original, inherited, _ = replay_quest(Path(parent["parent_directory"]))
        if (original["manifest_hash"] != parent["parent_manifest_hash"]
                or digest(inherited) != parent["parent_trials_hash"]
                or original["world"] != saved or original["prompt"] != manifest["prompt"]
                or original["schema"] != manifest["schema"]
                or original["memory"] != manifest["memory"]
                or original["backend"] != manifest["backend"]
                or original["source_files"] != parent["parent_source_files"]
                or original.get("prompt_version", "v1") != manifest.get("prompt_version", "v1")
                or environment.steps != parent["prefix_steps"] or environment.done
                or environment.config != config):
            raise ValueError("Quest resume lineage mismatch")
    elif parent:
        parent_path = Path(parent["parent_directory"])
        # Prefixes must be roots; reject cycles before recursive replay.
        parent_manifest = json.loads((parent_path / "manifest.json").read_text())
        if parent_manifest.get("continuation"):
            raise ValueError("Nested quest continuation is not allowed")
        environment, memory, original, inherited, _ = replay_quest(parent_path)
        if (original["manifest_hash"] != parent["parent_manifest_hash"]
                or digest(inherited) != parent["parent_trials_hash"]
                or original["world"] != saved or original["prompt"] != manifest["prompt"]
                or original["memory"] != manifest["memory"]
                or original["backend"] != manifest["backend"]
                or original["source_files"] != manifest["source_files"]
                or environment.steps != parent["prefix_steps"]
                or not original.get("stop_at_artifact") or not environment.artifact or environment.done
                or config != replace(environment.config, step_budget=environment.steps + parent["action_budget"])):
            raise ValueError("Quest continuation lineage mismatch")
        environment.config = config
    else:
        environment = MazeEnvironment(world, config)
        memory = BoundedMemory(manifest["prompt"], last_k=manifest["memory"]["last_k"],
                               max_chars=manifest["memory"]["scratchpad_chars"])
    if environment.report() != manifest["environment"]:
        raise ValueError("Quest initial environment mismatch")
    reminder = manifest.get("initial_landmark_reminder")
    if reminder is not None and (not parent or reminder != world.rooms[world.start].landmark):
        raise ValueError("Reminder must repeat only the initial observed landmark")
    diagnostics = HomingDiagnostics(environment)
    observation = environment.observe()
    path = directory / "trials.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line] if path.exists() else []
    response_ids = []
    for row in rows:
        if environment.done or (manifest.get("stop_at_artifact") and environment.artifact):
            raise ValueError("Answer after quest phase terminated")
        if row["request"] != {"system": memory.instructions,
                              "user": visible_context(memory, observation, reminder,
                                                      notes_field(manifest.get("prompt_version", "v1")))}:
            raise ValueError("Quest request context mismatch")
        fields = {k: v for k, v in row["completion"].items() if k in Completion.__dataclass_fields__}
        completion = Completion(**fields)
        at_home = environment.artifact and environment.node == world.start
        action, error, observation = apply_completion(environment, memory, completion,
                                                      notes_field(manifest.get("prompt_version", "v1")))
        if at_home:
            diagnostics.home_decision_opportunities += 1
            diagnostics.missed_home_declarations += action != {"action": "declare_home"}
        diagnostics.observe(environment)
        if (row["step"] != environment.steps or row["action"] != action or row["response_error"] != error
                or row["observation"] != observation or row["scratchpad_chars"] != len(memory.scratchpad)):
            raise ValueError("Quest action, observation or memory mismatch")
        response_ids.append(completion.response_id)
    if manifest["backend"].get("is_language_model") and manifest["backend"].get("backend") != "codex-cli":
        if any(not value for value in response_ids) or len(set(response_ids)) != len(response_ids):
            raise ValueError("Missing or duplicate quest response ID")
    abort_path = directory / "abort.json"
    abort = json.loads(abort_path.read_text()) if abort_path.exists() else None
    report = episode_report(environment, rows, diagnostics, manifest.get("stop_at_artifact", False), abort)
    report_path = directory / "report.json"
    if report_path.exists():
        recorded = json.loads(report_path.read_text())
        if recorded != {key: report.get(key) for key in recorded}:
            raise ValueError("Quest report disagrees with replay")
    return environment, memory, manifest, rows, report
