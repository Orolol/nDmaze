# H1 — rapport de sondes de pose

Conclusion : `mechanical_control_not_H1_evidence`.

Appels terminés : 128 / 128.
Identifiant(s) de modèle : exact-integrator.
Source de l'identité : provider_response.

Le contraste principal est Global-up informé − Full-24 informé pour l'orientation finale exacte,
à 24 déplacements. Les répétitions sont moyennées
par seed avant bootstrap et permutation appariée.

| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |
|---:|---|---:|---:|---:|---:|---:|
| 24 | full-24-generic | 32 | 100.0% | 100.0% | 100.0% | 100.0% |
| 24 | full-24-informed | 32 | 100.0% | 100.0% | 100.0% | 100.0% |
| 24 | global-up-generic | 32 | 100.0% | 100.0% | 100.0% | 100.0% |
| 24 | global-up-informed | 32 | 100.0% | 100.0% | 100.0% | 100.0% |

Seeds appariées : 16.
Écart principal : 0.0% ; IC bootstrap 95 % [0.0%, 0.0%] ; p unilatéral = 1.000000.

Les contrôles mécaniques ne constituent pas une mesure sur un LLM.
Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.
Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux
ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal
ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.

Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés
dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.

## Contrastes exploratoires de divulgation

| Contraste | Seeds | Écart | IC95 % | p unilatéral exploratoire |
|---|---:|---:|---|---:|
| H1_generic | 16 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| disclosure_global_up | 16 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| disclosure_full_24 | 16 | 0.0% | [0.0%, 0.0%] | 1.000000 |
| disclosure_interaction | 16 | 0.0% | [0.0%, 0.0%] | 1.000000 |

Ces contrastes ne sont pas corrigés pour comparaisons multiples et ne fondent pas le verdict H1.
Disclosure adds unequal instruction lengths; Global-up still includes corrective rolls. A positive H1 contrast alone would not prove disclosure caused the difference.
