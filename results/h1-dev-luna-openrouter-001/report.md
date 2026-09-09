# H1 — rapport de sondes de pose

Conclusion : `development_only_no_confirmatory_inference`.

Appels terminés : 3 / 3.
Identifiant(s) de modèle : openai/gpt-5.6-luna.
Source de l'identité : openrouter_response_slug.

Le contraste principal est Global-up − Full-24 pour l'orientation finale exacte,
à 8 déplacements. Les répétitions sont moyennées
par seed avant bootstrap et permutation appariée.

| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |
|---:|---|---:|---:|---:|---:|---:|
| 8 | full-24 | 1 | 0.0% | 0.0% | 0.0% | 100.0% |
| 8 | global-up | 1 | 100.0% | 0.0% | 0.0% | 100.0% |
| 8 | transport-only | 1 | 100.0% | 100.0% | 100.0% | 100.0% |

Seeds appariées : 1.
Écart principal : 100.0% ; IC bootstrap 95 % [100.0%, 100.0%] ; p unilatéral = 0.500000.

Les contrôles mécaniques ne constituent pas une mesure sur un LLM.
Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.
Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux
ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal
ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.

Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés
dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.
