# H1 — rapport de sondes de pose

Conclusion : `incomplete_no_inference`.

Appels terminés : 0 / 3.
Identifiant(s) de modèle : aucun.
Source de l'identité : aucune.

Le contraste principal est Global-up − Full-24 pour l'orientation finale exacte,
à 8 déplacements. Les répétitions sont moyennées
par seed avant bootstrap et permutation appariée.

| Longueur | Condition | Appels | Orientation | Position | Pose complète | JSON valide |
|---:|---|---:|---:|---:|---:|---:|

Arrêt d'infrastructure : Responses endpoint returned HTTP 429 (credit_balance_exhausted); no automatic retry.

Seeds appariées : 0.

Les contrôles mécaniques ne constituent pas une mesure sur un LLM.
Un résultat nul ne prouve pas l'absence d'effet ; les niveaux secondaires sont exploratoires.
Cette expérience mesure la composition de pose, sans navigation libre, reconnaissance de lieux
ni scratchpad persistant. Global-up inclut la stabilisation verticale : le contraste principal
ne sépare pas à lui seul l'effet des twists de celui de cette stabilisation.

Les prompts, réponses visibles, budgets, usages et données de chaque essai sont conservés
dans `manifest.json` et `trials.jsonl`. Aucun raisonnement interne n'est réinjecté.
