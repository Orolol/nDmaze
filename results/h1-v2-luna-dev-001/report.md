# H1 — rapport de sondes de pose

Conclusion : `incomplete_no_inference`.

Appels terminés : 9 / 16.
Identifiant(s) de modèle : openai/gpt-5.6-luna.
Source de l'identité : openrouter_response_slug.

Le contraste principal est Global-up informé − Full-24 informé pour l'orientation finale exacte,
à 24 déplacements. Les répétitions sont moyennées
par seed avant bootstrap et permutation appariée.

| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |
|---:|---|---:|---:|---:|---:|---:|
| 24 | full-24-generic | 3 | 100.0% | 100.0% | 100.0% | 100.0% |
| 24 | full-24-informed | 2 | 100.0% | 50.0% | 50.0% | 100.0% |
| 24 | global-up-generic | 2 | 50.0% | 50.0% | 50.0% | 100.0% |
| 24 | global-up-informed | 2 | 50.0% | 0.0% | 0.0% | 100.0% |

Arrêt d'infrastructure : Responses transport failed (URLError); no automatic retry.

Seeds appariées : 1.
Écart principal : 0.0% ; IC bootstrap 95 % [0.0%, 0.0%] ; p unilatéral = 1.000000.

Les contrôles mécaniques ne constituent pas une mesure sur un LLM.
Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.
Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux
ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal
ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.

Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés
dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.

Coût remonté par le fournisseur : 0.015834 USD.

## Contrastes exploratoires de divulgation

| Contraste | Seeds | Écart | IC95 % | p unilatéral exploratoire |
|---|---:|---:|---|---:|
| H1_generic | 2 | -50.0% | [-100.0%, 0.0%] | 1.000000 |
| disclosure_global_up | 2 | 0.0% | [-100.0%, 100.0%] | 0.750000 |
| disclosure_full_24 | 2 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| disclosure_interaction | 1 | 100.0% | [100.0%, 100.0%] | 0.500000 |

Ces contrastes ne sont pas corrigés pour comparaisons multiples et ne fondent pas le verdict H1.
Disclosure adds unequal instruction lengths; Global-up still includes corrective rolls. A positive H1 contrast alone would not prove disclosure caused the difference.
