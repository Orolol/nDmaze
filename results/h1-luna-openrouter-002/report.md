# H1 — rapport de sondes de pose

Conclusion : `incomplete_no_inference`.

Appels terminés : 70 / 108.
Identifiant(s) de modèle : openai/gpt-5.6-luna.
Source de l'identité : openrouter_response_slug.

Le contraste principal est Global-up − Full-24 pour l'orientation finale exacte,
à 24 déplacements. Les répétitions sont moyennées
par seed avant bootstrap et permutation appariée.

| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |
|---:|---|---:|---:|---:|---:|---:|
| 8 | full-24 | 8 | 62.5% | 50.0% | 50.0% | 100.0% |
| 8 | global-up | 8 | 75.0% | 75.0% | 75.0% | 100.0% |
| 8 | transport-only | 8 | 50.0% | 50.0% | 50.0% | 100.0% |
| 24 | full-24 | 4 | 100.0% | 75.0% | 75.0% | 100.0% |
| 24 | global-up | 6 | 100.0% | 33.3% | 33.3% | 100.0% |
| 24 | transport-only | 6 | 33.3% | 33.3% | 16.7% | 100.0% |
| 64 | full-24 | 10 | 30.0% | 0.0% | 0.0% | 100.0% |
| 64 | global-up | 10 | 10.0% | 0.0% | 0.0% | 100.0% |
| 64 | transport-only | 10 | 20.0% | 10.0% | 10.0% | 100.0% |

Arrêt d'infrastructure : Responses transport failed (URLError); no automatic retry.

Seeds appariées : 4.
Écart principal : 0.0% ; IC bootstrap 95 % [0.0%, 0.0%] ; p unilatéral = 1.000000.

Les contrôles mécaniques ne constituent pas une mesure sur un LLM.
Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.
Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux
ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal
ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.

Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés
dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.

Coût remonté par le fournisseur : 0.138975 USD.
