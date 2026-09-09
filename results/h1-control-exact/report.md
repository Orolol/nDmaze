# H1 — rapport de sondes de pose

Conclusion : `mechanical_control_not_H1_evidence`.

Appels terminés : 108 / 108.
Identifiant(s) de modèle : exact-integrator.
Source de l'identité : provider_response.

Le contraste principal est Global-up − Full-24 pour l'orientation finale exacte,
à 24 déplacements. Les répétitions sont moyennées
par seed avant bootstrap et permutation appariée.

| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |
|---:|---|---:|---:|---:|---:|---:|
| 8 | full-24 | 12 | 100.0% | 100.0% | 100.0% | 100.0% |
| 8 | global-up | 12 | 100.0% | 100.0% | 100.0% | 100.0% |
| 8 | transport-only | 12 | 100.0% | 100.0% | 100.0% | 100.0% |
| 24 | full-24 | 12 | 100.0% | 100.0% | 100.0% | 100.0% |
| 24 | global-up | 12 | 100.0% | 100.0% | 100.0% | 100.0% |
| 24 | transport-only | 12 | 100.0% | 100.0% | 100.0% | 100.0% |
| 64 | full-24 | 12 | 100.0% | 100.0% | 100.0% | 100.0% |
| 64 | global-up | 12 | 100.0% | 100.0% | 100.0% | 100.0% |
| 64 | transport-only | 12 | 100.0% | 100.0% | 100.0% | 100.0% |

Seeds appariées : 12.
Écart principal : 0.0% ; IC bootstrap 95 % [0.0%, 0.0%] ; p unilatéral = 1.000000.

Les contrôles mécaniques ne constituent pas une mesure sur un LLM.
Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.
Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux
ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal
ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.

Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés
dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.
