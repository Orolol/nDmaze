# H1 — rapport de sondes de pose

Conclusion : `H1_not_established_by_this_experiment`.

Appels terminés : 108 / 108.
Identifiant(s) de modèle : openai/gpt-5.6-luna.
Source de l'identité : openrouter_response_slug.

Le contraste principal est Global-up − Full-24 pour l'orientation finale exacte,
à 24 déplacements. Les répétitions sont moyennées
par seed avant bootstrap et permutation appariée.

| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |
|---:|---|---:|---:|---:|---:|---:|
| 8 | full-24 | 12 | 66.7% | 58.3% | 58.3% | 100.0% |
| 8 | global-up | 12 | 75.0% | 66.7% | 66.7% | 100.0% |
| 8 | transport-only | 12 | 58.3% | 58.3% | 58.3% | 100.0% |
| 24 | full-24 | 12 | 100.0% | 66.7% | 66.7% | 100.0% |
| 24 | global-up | 12 | 75.0% | 25.0% | 16.7% | 100.0% |
| 24 | transport-only | 12 | 41.7% | 50.0% | 33.3% | 100.0% |
| 64 | full-24 | 12 | 33.3% | 0.0% | 0.0% | 100.0% |
| 64 | global-up | 12 | 16.7% | 0.0% | 0.0% | 100.0% |
| 64 | transport-only | 12 | 16.7% | 8.3% | 8.3% | 100.0% |

Seeds appariées : 12.
Écart principal : -25.0% ; IC bootstrap 95 % [-50.0%, 0.0%] ; p unilatéral = 1.000000.

Les contrôles mécaniques ne constituent pas une mesure sur un LLM.
Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.
Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux
ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal
ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.

Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés
dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.

Coût remonté par le fournisseur : 0.203412 USD.
