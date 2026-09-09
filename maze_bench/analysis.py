"""Seed-clustered paired inference; controls cannot substantiate an LLM hypothesis."""

from collections import defaultdict
from itertools import product
import random
from statistics import mean

from .probes import digest, score_pose

INFERENCE_LABELS = {
    "roll_timing_not_original_H1": ("roll_timing_effect_supported_not_original_H1",
                                    "roll_timing_effect_not_established"),
    "dimension_not_original_H1": ("dimension_effect_supported_not_original_H1",
                                  "dimension_effect_not_established"),
}
DEFAULT_LABELS = ("H1_supported_for_this_model_and_protocol", "H1_not_established_by_this_experiment")


def scorer_for(protocol: dict):
    """The frozen protocol names its scorer; rescoring at analysis uses the same one."""
    if protocol.get("scorer") == "nd-pose":
        from .ndprobes import score_nd_pose
        return score_nd_pose
    return score_pose


def quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    index = (len(ordered) - 1) * probability
    lower = int(index)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)


def paired_statistics(differences: list[float], *, samples: int = 10000, seed: int = 617) -> dict:
    if not differences:
        return {"n_seeds": 0, "delta": None, "ci95": None, "p_one_sided": None}
    rng = random.Random(seed)
    n = len(differences)
    observed = mean(differences)
    boot = [mean(rng.choices(differences, k=n)) for _ in range(samples)]
    nonzero = [value for value in differences if value != 0]
    threshold = sum(differences) - 1e-12
    if len(nonzero) <= 16:
        totals = [sum(sign * value for sign, value in zip(signs, nonzero, strict=True))
                  for signs in product((-1, 1), repeat=len(nonzero))]
        p = sum(total >= threshold for total in totals) / len(totals)
        method = "exact_paired_sign_flip"
    else:
        exceed = sum(sum(rng.choice((-1, 1)) * value for value in nonzero) >= threshold
                     for _ in range(samples))
        p = (exceed + 1) / (samples + 1)
        method = "monte_carlo_paired_sign_flip"
    return {"n_seeds": n, "delta": observed, "ci95": [quantile(boot, .025), quantile(boot, .975)],
            "p_one_sided": p, "p_method": method, "bootstrap_samples": samples,
            "bootstrap_unit": "seed", "positive_seeds": sum(d > 0 for d in differences),
            "negative_seeds": sum(d < 0 for d in differences), "tied_seeds": sum(d == 0 for d in differences)}


def analyze_probes(manifest: dict, rows: list[dict]) -> dict:
    protocol = manifest["protocol"]
    planned = {case["id"]: case for case in manifest["cases"]}
    by_id = {}
    for row in rows:
        key = row["case_id"]
        if key not in planned or key in by_id:
            raise ValueError("Unexpected or duplicate probe result")
        by_id[key] = row
    grouped = defaultdict(list)
    seed_scores = defaultdict(list)
    resolved_models = set()
    identity_sources = set()
    score_pose = scorer_for(protocol)
    for key, row in by_id.items():
        case = planned[key]
        completion = row["completion"]
        if "request" in row:
            if digest(row["request"]["system"]) != case["prompt_hash"] or digest(row["request"]["user"]) != case["input_hash"]:
                raise ValueError("Recorded request disagrees with the frozen case prompt/input")
        resolved_models.add(completion["model"])
        identity_sources.add(completion.get("model_identity_source", "provider_response"))
        scores = score_pose(completion["text"] if completion["status"] == "completed" else "",
                            case["expected"])
        if row.get("scores", scores) != scores:
            raise ValueError("Stored probe scores disagree with raw model output")
        grouped[case["length"], case["condition"]].append((scores, case, completion))
        seed_scores[case["length"], case["condition"], case["seed"]].append(scores)
    summaries = []
    for (length, condition), entries in sorted(grouped.items()):
        summary = {"length": length, "condition": condition, "trials": len(entries)}
        for metric in ("orientation_exact", "position_exact", "pose_exact", "forward_exact", "up_exact", "valid"):
            summary[metric] = mean(score[metric] for score, _, _ in entries)
        for field in ("rotation_count", "roll_count"):
            summary["mean_" + field] = mean(case[field] for _, case, _ in entries)
        for field in ("input_tokens", "output_tokens", "reasoning_tokens", "latency_seconds"):
            values = [completion[field] for _, _, completion in entries if completion.get(field) is not None]
            summary["mean_" + field] = mean(values) if len(values) == len(entries) else None
        summaries.append(summary)

    contrasts = []
    for length in protocol["lengths"]:
        specifications = protocol.get("contrasts", [
            {"reference": reference, "treatment": "full-24", "primary": reference == "global-up"}
            for reference in ("global-up", "transport-only")])
        for specification in specifications:
            metric = specification.get("metric", protocol.get("primary_metric", "orientation_exact"))
            if metric not in ("orientation_exact", "position_exact", "pose_exact"):
                raise ValueError("Unsupported preregistered contrast metric")
            reference, treatment = specification["reference"], specification["treatment"]
            coefficients = specification.get("coefficients", {reference: 1, treatment: -1})
            differences = []
            for seed in protocol["seeds"]:
                cells = {arm: seed_scores[length, arm, seed] for arm in coefficients}
                if all(len(scores) == protocol["repeats"] for scores in cells.values()):
                    differences.append(sum(coefficients[arm] * mean(score[metric] for score in scores)
                                           for arm, scores in cells.items()))
            primary = length == protocol["primary_length"] and specification["primary"]
            contrasts.append({**specification, "length": length, "reference": reference, "treatment": treatment,
                              "primary": primary, **paired_statistics(differences)})
    primary = next(contrast for contrast in contrasts if contrast["primary"])
    complete = len(by_id) == len(planned)
    if not complete:
        conclusion = "incomplete_no_inference"
    elif not manifest["backend"]["is_language_model"]:
        conclusion = "mechanical_control_not_H1_evidence"
    elif len(resolved_models) != 1:
        conclusion = "model_changed_no_inference"
    elif protocol["split"] != "test":
        conclusion = "development_only_no_confirmatory_inference"
    elif primary["n_seeds"] < protocol["minimum_seeds_for_inference"]:
        conclusion = "insufficient_seeds_no_inference"
    else:
        supported, not_established = INFERENCE_LABELS.get(protocol.get("inference_target"), DEFAULT_LABELS)
        conclusion = (supported if primary["ci95"][0] > 0 and primary["p_one_sided"] <= .05
                      else not_established)
    usage = {}
    for field in ("input_tokens", "output_tokens", "reasoning_tokens", "cost_usd"):
        values = [row["completion"].get(field) for row in rows]
        usage[field] = sum(values) if values and all(value is not None for value in values) else None
    return {"conclusion": conclusion, "completed_trials": len(by_id), "planned_trials": len(planned),
            "missing_cases": sorted(set(planned) - set(by_id)), "resolved_models": sorted(resolved_models),
            "model_identity_sources": sorted(identity_sources),
            "primary": primary, "conditions": summaries, "contrasts": contrasts, "usage": usage,
            "scope": protocol.get("scope", "Exact-odometry one-shot pose composition on seeded corridors; not quest performance or SLAM."),
            "secondary_tests": protocol.get("secondary_tests", "Exploratory; no confirmatory claim from secondary lengths or transport-only control.")}


def report_markdown(report: dict, manifest: dict) -> str:
    if manifest["protocol"].get("version") == "roll-timing-v4":
        from .timing import timing_markdown
        return timing_markdown(report, manifest)
    if manifest["protocol"].get("version") == "nd-pose-v1":
        from .ndprobes import nd_markdown
        return nd_markdown(report, manifest)
    lines = ["# H1 — rapport de sondes de pose", "", f"Conclusion : `{report['conclusion']}`.", "",
             f"Appels terminés : {report['completed_trials']} / {report['planned_trials']}.",
             f"Identifiant(s) de modèle : {', '.join(report['resolved_models']) or 'aucun'}.",
             f"Source de l'identité : {', '.join(report['model_identity_sources']) or 'aucune'}.", "",
             "Le contraste principal est " + manifest['protocol'].get('primary_description', "Global-up − Full-24 pour l'orientation finale exacte") + ",",
             f"à {manifest['protocol']['primary_length']} déplacements. Les répétitions sont moyennées",
             "par seed avant bootstrap et permutation appariée.", "",
             "| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |",
             "|---:|---|---:|---:|---:|---:|---:|"]
    for entry in report["conditions"]:
        lines.append(f"| {entry['length']} | {entry['condition']} | {entry['trials']} | "
                     f"{entry['orientation_exact']:.1%} | {entry['position_exact']:.1%} | "
                     f"{entry['pose_exact']:.1%} | {entry['valid']:.1%} |")
    primary = report["primary"]
    if report.get("abort"):
        lines += ["", f"Arrêt d'infrastructure : {report['abort']['reason']}."]
    lines += ["", f"Seeds appariées : {primary['n_seeds']}."]
    if primary["delta"] is not None:
        lines += [f"Écart principal : {primary['delta']:.1%} ; IC bootstrap 95 % "
                  f"[{primary['ci95'][0]:.1%}, {primary['ci95'][1]:.1%}] ; "
                  f"p unilatéral = {primary['p_one_sided']:.6f}."]
    lines += ["", "Les contrôles mécaniques ne constituent pas une mesure sur un LLM.",
              "Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.",
              "Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux",
              "ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal",
              "ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.", "",
              "Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés",
              "dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.", ""]
    if report["usage"].get("cost_usd") is not None:
        lines += [f"Coût remonté par le fournisseur : {report['usage']['cost_usd']:.6f} USD.", ""]
    if manifest["protocol"].get("version") == "orientation-disclosure-v2":
        lines += ["## Contrastes exploratoires de divulgation", "",
                  "| Contraste | Seeds | Écart | IC95 % | p unilatéral exploratoire |",
                  "|---|---:|---:|---|---:|"]
        for contrast in report["contrasts"]:
            if not contrast["primary"] and contrast["delta"] is not None:
                lines.append(f"| {contrast['name']} | {contrast['n_seeds']} | {contrast['delta']:.1%} | "
                             f"[{contrast['ci95'][0]:.1%}, {contrast['ci95'][1]:.1%}] | {contrast['p_one_sided']:.6f} |")
        lines += ["", "Ces contrastes ne sont pas corrigés pour comparaisons multiples et ne fondent pas le verdict H1.",
                  manifest["protocol"]["limitations"], ""]
    if manifest.get("recovery"):
        lines += [f"Reprise explicite : {manifest['recovery']['inherited_trials']} réponses héritées, "
                  "sans rejouer de réponse reçue. Voir la chaîne des manifests pour les interruptions.", ""]
    return "\n".join(lines)
