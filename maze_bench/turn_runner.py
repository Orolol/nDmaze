"""Sequential-within-episode execution, recovery, inference and read-only audit."""

from collections import defaultdict, deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
from statistics import mean

from .analysis import paired_statistics
from .audit import read_rows, reference_pose
from .experiments import Journal, source_manifest
from .probes import digest
from .turn_probes import ARMS, TURN_SCHEMA, TurnMemory, TurnPlan, score_turn


def new_memory(manifest: dict, episode: dict) -> TurnMemory:
    protocol = manifest["protocol"]
    return TurnMemory(episode["policy"], protocol["last_k"], protocol["scratchpad_chars"])


def replay_rows(manifest: dict, rows: list[dict]) -> tuple[dict, dict]:
    """Rebuild state, checking the exact context, with no gold-derived memory."""
    episodes = {episode["id"]: episode for episode in manifest["episodes"]}
    if len(episodes) != len(manifest["episodes"]):
        raise ValueError("Duplicate episode IDs")
    states = {key: new_memory(manifest, episode) for key, episode in episodes.items()}
    counts = dict.fromkeys(episodes, 0)
    for row in rows:
        key = row["episode_id"]
        if key not in episodes or counts[key] >= len(episodes[key]["steps"]):
            raise ValueError("Unexpected or excess received turn")
        step = episodes[key]["steps"][counts[key]]
        state = states[key]
        if row["turn"] != step["turn"] or row["request"] != state.request(step):
            raise ValueError("Non-prefix turn or request differs from reconstructed public context")
        estimate, error = state.accept(step, row["completion"])
        if (row["scores"] != score_turn(estimate, step["expected"]) or row["response_error"] != error
                or row["scratchpad_after"] != state.scratchpad):
            raise ValueError("Stored score or memory differs from raw response")
        counts[key] += 1
    return states, counts


def analyze_turns(manifest: dict, rows: list[dict]) -> dict:
    _, counts = replay_rows(manifest, rows)
    protocol = manifest["protocol"]
    episodes = {episode["id"]: episode for episode in manifest["episodes"]}
    per_episode = defaultdict(list)
    for row in rows:
        per_episode[row["episode_id"]].append(row)
    episode_scores = []
    seed_scores = {}
    for key, episode in episodes.items():
        received = per_episode[key]
        if len(received) != len(episode["steps"]):
            continue
        primary_rows = [row for row in received if row["turn"] in protocol["primary_turns"]]
        entry = {"episode_id": key, "seed": episode["seed"], "arm": episode["arm"],
                 "late_orientation": mean(row["scores"]["orientation_exact"] for row in primary_rows),
                 "final_orientation": received[-1]["scores"]["orientation_exact"],
                 "first_orientation_error": next((row["turn"] for row in received
                                                   if not row["scores"]["orientation_exact"]), None)}
        for metric in ("orientation_exact", "position_exact", "pose_exact", "valid"):
            entry[metric] = mean(row["scores"][metric] for row in received)
        episode_scores.append(entry)
        seed_scores[episode["seed"], episode["arm"]] = entry["late_orientation"]

    specifications = [
        ("H1_bounded", {"global-up-bounded": 1, "full-24-bounded": -1}),
        ("H1_replay", {"global-up-replay": 1, "full-24-replay": -1}),
        ("memory_global_up", {"global-up-replay": 1, "global-up-bounded": -1}),
        ("memory_full_24", {"full-24-replay": 1, "full-24-bounded": -1}),
        ("memory_interaction", {"global-up-replay": 1, "global-up-bounded": -1,
                                 "full-24-replay": -1, "full-24-bounded": 1}),
    ]
    contrasts = []
    for name, coefficients in specifications:
        differences = [sum(coefficient * seed_scores[seed, arm] for arm, coefficient in coefficients.items())
                       for seed in protocol["seeds"] if all((seed, arm) in seed_scores for arm in coefficients)]
        contrasts.append({"name": name, "primary": name == "H1_bounded", "coefficients": coefficients,
                          **paired_statistics(differences)})
    primary = contrasts[0]
    models = sorted({row["completion"]["model"] for row in rows})
    complete = len(rows) == protocol["planned_calls"]
    if not complete:
        conclusion = "incomplete_no_inference"
    elif not manifest["backend"]["is_language_model"]:
        conclusion = "mechanical_control_not_H1_evidence"
    elif len(models) != 1:
        conclusion = "model_changed_no_inference"
    elif protocol["split"] != "test":
        conclusion = "development_only_no_confirmatory_inference"
    elif primary["n_seeds"] < protocol["minimum_seeds_for_inference"]:
        conclusion = "insufficient_seeds_no_inference"
    elif primary["ci95"][0] > 0 and primary["p_one_sided"] <= .05:
        conclusion = "H1_supported_conditional_on_this_fixed_fixture_family"
    else:
        conclusion = "H1_not_established_by_this_experiment"
    summaries = []
    for arm in ARMS:
        entries = [entry for entry in episode_scores if entry["arm"] == arm]
        arm_rows = [row for row in rows if episodes[row["episode_id"]]["arm"] == arm]
        summary = {"arm": arm, "complete_episodes": len(entries), "received_turns": len(arm_rows)}
        for metric in ("late_orientation", "final_orientation", "orientation_exact", "position_exact", "pose_exact", "valid"):
            summary[metric] = mean(entry[metric] for entry in entries) if entries else None
        summary["per_turn_orientation"] = [
            mean(selected) if (selected := [row["scores"]["orientation_exact"] for row in arm_rows
                                            if row["turn"] == turn]) else None
            for turn in range(1, protocol["turns"] + 1)]
        summary["max_scratchpad_chars"] = max((len(row["scratchpad_after"]) for row in arm_rows), default=0)
        summary["mean_rotations_per_turn"] = mean(step["rotations"] for episode in episodes.values()
                                                  if episode["arm"] == arm for step in episode["steps"])
        summaries.append(summary)
    usage = {}
    for field in ("input_tokens", "output_tokens", "reasoning_tokens", "cost_usd"):
        values = [row["completion"].get(field) for row in rows]
        usage[field] = sum(values) if values and all(value is not None for value in values) else None
    return {"conclusion": conclusion, "complete": complete, "planned_calls": protocol["planned_calls"],
            "received_responses": len(rows), "completed_episodes": len(episode_scores),
            "planned_episodes": len(episodes), "episode_progress": counts, "resolved_models": models,
            "primary": primary, "contrasts": contrasts, "conditions": summaries,
            "episodes": episode_scores, "usage": usage,
            "response_errors": sum(row["response_error"] is not None for row in rows),
            "incomplete_responses": sum(row["completion"]["status"] != "completed" for row in rows),
            "transport_attempts_on_received_responses": sum(len(row["completion"].get("transport_attempts", [None])) for row in rows),
            "scope": protocol["sampling_unit"] + "; fixed-route tracking, not navigation, recall or SLAM",
            "secondary_tests": protocol["secondary_tests"]}


def turn_markdown(report: dict) -> str:
    lines = ["# H1 v3 — suivi multi-tours", "", f"Conclusion : `{report['conclusion']}`.", "",
             f"Réponses : {report['received_responses']}/{report['planned_calls']} ; "
             f"épisodes complets : {report['completed_episodes']}/{report['planned_episodes']}.",
             "Modèle : " + ", ".join(report["resolved_models"]), "",
             "Moyennes ci-dessous sur les épisodes complets uniquement.", "",
             "| Condition | Épisodes | Orientation tours 9–16 | Orientation finale | Pose tous tours |",
             "|---|---:|---:|---:|---:|"]
    for entry in report["conditions"]:
        if entry["complete_episodes"]:
            lines.append(f"| {entry['arm']} | {entry['complete_episodes']} | {entry['late_orientation']:.1%} | "
                         f"{entry['final_orientation']:.1%} | {entry['pose_exact']:.1%} |")
    primary = report["primary"]
    if primary["delta"] is not None:
        lines += ["", "Principal : Global-up borné − Full-24 borné, orientation moyenne tours 9–16.",
                  f"Écart {primary['delta']:.1%}, IC95 % [{primary['ci95'][0]:.1%}, {primary['ci95'][1]:.1%}], "
                  f"p unilatéral = {primary['p_one_sided']:.6f}, n = {primary['n_seeds']} seeds."]
    lines += ["", f"Erreurs de réponse : {report['response_errors']}, sorties incomplètes : {report['incomplete_responses']}.",
              f"Coût des réponses reçues : {report['usage']['cost_usd']} USD.", "",
              "Inférence conditionnelle aux variantes de rotation rigide et twists d'une géométrie/route fixe",
              "de dix salles ; les tours ne sont pas des réplications indépendantes. Global-up et Full-24",
              "ont le même prompt générique mais diffèrent aussi par la stabilisation canonique.",
              "Mémoire bornée ne signifie pas capacité saturée : une pose compacte tient dans les notes.",
              "Aucun résultat de ce pilote ne mesure navigation libre, RecallSPL, HomingSPL ou reconnaissance.",
              "Les contrastes replay/mémoire et les autres métriques sont exploratoires, sans correction multiple.", ""]
    if report.get("abort"):
        lines += [f"Interruption d'infrastructure : {report['abort']['reason']}", ""]
    return "\n".join(lines)


def execute_turns(manifest, backend, directory, concurrency, progress, inherited=()):
    states, counts = replay_rows(manifest, list(inherited))
    episodes = {episode["id"]: episode for episode in manifest["episodes"]}
    ready = deque(key for key, episode in episodes.items() if counts[key] < len(episode["steps"]))
    journal = Journal(directory, manifest)
    for row in inherited:
        journal.append(row)
    failure = None
    abort = None
    try:
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            pending = {}
            while ready or pending:
                while ready and len(pending) < concurrency and failure is None:
                    key = ready.popleft()
                    step = episodes[key]["steps"][counts[key]]
                    request = states[key].request(step)
                    future = executor.submit(backend.complete, request["system"], request["user"], TURN_SCHEMA)
                    pending[future] = (key, step, request)
                if not pending:
                    break
                done, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in done:
                    key, step, request = pending.pop(future)
                    try:
                        completion = future.result().record()
                    except Exception as error:
                        failure = failure or error
                        continue
                    state = states[key]
                    estimate, error = state.accept(step, completion)
                    journal.append({"episode_id": key, "turn": step["turn"],
                                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                                    "request": request, "completion": completion,
                                    "scores": score_turn(estimate, step["expected"]),
                                    "response_error": error, "scratchpad_after": state.scratchpad})
                    counts[key] += 1
                    if counts[key] < len(episodes[key]["steps"]):
                        ready.append(key)
                    if progress:
                        progress(len(journal.rows), manifest["protocol"]["planned_calls"], f"{key}-t{step['turn']}")
            if failure is not None:
                raise failure
    except BaseException as error:
        abort = journal.record_abort(error)
        raise
    finally:
        report = analyze_turns(manifest, journal.rows)
        if abort:
            report["abort"] = abort
        journal.write_report(report, turn_markdown(report))
    return report


def validate_execution(concurrency, calls, max_calls):
    if type(concurrency) is not int or not 1 <= concurrency <= 16:
        raise ValueError("Concurrency must be an integer in [1,16]")
    if type(max_calls) is not int or max_calls < 0 or calls > max_calls:
        raise ValueError(f"Remaining plan requires {calls} calls, exceeding --max-calls")


def run_turns(plan: TurnPlan, backend, directory: Path, *, concurrency=1, max_calls=640, progress=None):
    validate_execution(concurrency, plan.manifest()["planned_calls"], max_calls)
    manifest = {"kind": "multiturn_pose_experiment", "created_at": datetime.now(timezone.utc).isoformat(),
                "python_version": platform.python_version(), "source_files": source_manifest(),
                "protocol": plan.manifest(), "backend": backend.metadata(), "episodes": plan.episodes(),
                "execution": {"concurrency": concurrency,
                              "order": "counterbalanced episode order, then completion-driven round robin",
                              "within_episode": "one in-flight request, strict sequential prefix"}}
    manifest["manifest_hash"] = digest(manifest)
    return execute_turns(manifest, backend, directory, concurrency, progress)


def load_turn_report(directory: Path) -> tuple[dict, dict]:
    manifest = json.loads((directory / "manifest.json").read_text())
    if digest({key: value for key, value in manifest.items() if key != "manifest_hash"}) != manifest["manifest_hash"]:
        raise ValueError("Manifest hash mismatch")
    report = analyze_turns(manifest, read_rows(directory))
    if (directory / "abort.json").exists():
        report["abort"] = json.loads((directory / "abort.json").read_text())
    return manifest, report


def resume_turns(source: Path, backend, directory: Path, *, concurrency=1, max_calls=640, progress=None):
    original, report = load_turn_report(source)
    if report["complete"]:
        raise ValueError("Cannot resume a completed experiment")
    if original["backend"] != backend.metadata():
        raise ValueError("Resume requires identical backend settings")
    if original["python_version"] != platform.python_version() or original["source_files"] != source_manifest():
        raise ValueError("Resume requires identical Python and experimental sources")
    rows = read_rows(source)
    validate_execution(concurrency, report["planned_calls"] - len(rows), max_calls)
    manifest = {key: value for key, value in original.items() if key != "manifest_hash"}
    manifest["created_at"] = datetime.now(timezone.utc).isoformat()
    manifest["execution"] = {**manifest["execution"], "concurrency": concurrency}
    manifest["recovery"] = {"parent_directory": str(source.resolve()),
                            "parent_manifest_hash": original["manifest_hash"],
                            "inherited_trials_hash": digest(rows), "inherited_trials": len(rows),
                            "rule": "Reconstruct public memory; resume missing turns only"}
    manifest["manifest_hash"] = digest(manifest)
    return execute_turns(manifest, backend, directory, concurrency, progress, rows)


def audit_turn_run(directory: Path) -> dict:
    manifest, report = load_turn_report(directory)
    protocol = manifest["protocol"]
    plan = TurnPlan(tuple(protocol["seeds"]), protocol["split"], protocol["last_k"],
                    protocol["scratchpad_chars"], protocol["order_seed"])
    if protocol != json.loads(json.dumps(plan.manifest())) or manifest["episodes"] != json.loads(json.dumps(plan.episodes())):
        raise ValueError("Frozen protocol/stimuli differ from reproducible generation")
    expected_count = 0
    by_seed = defaultdict(list)
    for episode in manifest["episodes"]:
        prefix = []
        for step in episode["steps"]:
            prefix.append(step["trajectory"])
            if reference_pose("\n".join(prefix)) != step["expected"]:
                raise ValueError("Independent integration disagrees with expected pose")
            expected_count += 1
        by_seed[episode["seed"]].append(episode)
    for episodes in by_seed.values():
        if len({episode["geometry_hash"] for episode in episodes}) != 1:
            raise ValueError("Unpaired physical geometry")
        for mode in ("global-up", "full-24"):
            pair = [episode for episode in episodes if episode["mode"] == mode]
            if len(pair) != 2 or pair[0]["steps"] != pair[1]["steps"]:
                raise ValueError("History arms received different stimuli")
    if expected_count != protocol["planned_calls"]:
        raise ValueError("Inconsistent planned call count")
    rows = read_rows(directory)
    ids = [row["completion"].get("response_id") for row in rows]
    if manifest["backend"]["is_language_model"] and (any(not value for value in ids) or len(set(ids)) != len(ids)):
        raise ValueError("Missing or duplicate API response IDs")
    chain, child, child_rows, seen = [], manifest, rows, {directory.resolve()}
    while child.get("recovery"):
        recovery = child["recovery"]
        parent_path = Path(recovery["parent_directory"]).resolve()
        if parent_path in seen:
            raise ValueError("Cyclic recovery lineage")
        seen.add(parent_path)
        parent, _ = load_turn_report(parent_path)
        inherited = read_rows(parent_path)
        if (recovery["parent_manifest_hash"] != parent["manifest_hash"] or
                recovery["inherited_trials_hash"] != digest(inherited) or
                recovery["inherited_trials"] != len(inherited) or child_rows[:len(inherited)] != inherited or
                any(child[key] != parent[key] for key in ("protocol", "episodes", "backend", "source_files"))):
            raise ValueError("Recovery modified received answers or the experiment")
        chain.append({"parent": str(parent_path), "inherited_trials": len(inherited)})
        child, child_rows = parent, inherited
    saved = directory / "report.json"
    matches = json.loads(saved.read_text()) == report if saved.exists() else None
    if matches is False:
        raise ValueError("Saved report disagrees with raw-response recalculation")
    return {"status": "passed", "complete": report["complete"],
            "received_responses": len(rows), "independent_expected_poses": expected_count,
            "public_contexts_reconstructed": len(rows), "recovery_chain": chain,
            "report_matches_recalculation": matches, "conclusion": report["conclusion"], "usage": report["usage"]}
