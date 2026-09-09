# H1 — rapport de sondes de pose

Conclusion : `H1_not_established_by_this_experiment`.

Appels terminés : 128 / 128.
Identifiant(s) de modèle : openai/gpt-5.6-luna.
Source de l'identité : openrouter_response_slug.

Le contraste principal est Global-up informé − Full-24 informé pour l'orientation finale exacte,
à 24 déplacements. Les répétitions sont moyennées
par seed avant bootstrap et permutation appariée.

| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |
|---:|---|---:|---:|---:|---:|---:|
| 24 | full-24-generic | 32 | 75.0% | 59.4% | 59.4% | 100.0% |
| 24 | full-24-informed | 32 | 65.6% | 59.4% | 59.4% | 100.0% |
| 24 | global-up-generic | 32 | 78.1% | 53.1% | 53.1% | 100.0% |
| 24 | global-up-informed | 32 | 50.0% | 28.1% | 25.0% | 100.0% |

Seeds appariées : 16.
Écart principal : -15.6% ; IC bootstrap 95 % [-40.6%, 6.3%] ; p unilatéral = 0.925781.

Les contrôles mécaniques ne constituent pas une mesure sur un LLM.
Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.
Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux
ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal
ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.

Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés
dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.

Coût remonté par le fournisseur : 0.237550 USD.

## Contrastes exploratoires de divulgation

| Contraste | Seeds | Écart | IC95 % | p unilatéral exploratoire |
|---|---:|---:|---|---:|
| H1_generic | 16 | 3.1% | [-15.6%, 21.9%] | 0.500000 |
| disclosure_global_up | 16 | -28.1% | [-50.0%, -6.2%] | 0.992188 |
| disclosure_full_24 | 16 | -9.4% | [-34.4%, 15.6%] | 0.829590 |
| disclosure_interaction | 16 | -18.8% | [-50.0%, 12.5%] | 0.904236 |

Ces contrastes ne sont pas corrigés pour comparaisons multiples et ne fondent pas le verdict H1.
Disclosure adds unequal instruction lengths; Global-up still includes corrective rolls. A positive H1 contrast alone would not prove disclosure caused the difference.
