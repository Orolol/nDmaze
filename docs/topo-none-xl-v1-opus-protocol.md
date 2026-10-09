# XL étiré, sans repère, Topology-Only, Claude Opus 5.5 — `topo-none-xl-v1`

Fixé le 2026-10-09 avant l'appel. **Descriptif** : 1 épisode, aucun test.

## Question

En M, sans repère ni odométrie, Opus 5.5 réussit par reconnaissance de graphe
(degré des salles, paires de sorties opposées, liaisons, coffres fermés),
voir [topo-none-m-v1](topo-none-m-v1-opus-results.md). Le même raisonnement
tient-il quand le graphe passe de 24 à 50 salles, avec beaucoup plus de salles
de même degré ?

## Plan

- Taille **XL** : 50 salles, 6 coffres, 20 boucles, budget de **420 actions**,
  notes de **20 000** caractères ; disposition `stretched` ; Z⁴, `full-192`.
- Landmarks `none`, odométrie `topology-only`.
- Monde **7300**, premier de la plage, retenu par cette seule règle. Sur les
  dix premiers mondes XL étirés (7300 à 7309), tous générés et résolus par la
  baseline, 7300 est le plus facile pour elle (68 actions, contre 91 à 140
  pour les autres).
- `claude-opus-5-5`, effort `high`, `max_tokens` 16 000, prompt v3 avec
  énoncé d'objectif, `--max-calls 500`.

La disposition `stretched` a été calibrée en M ; en XL, les dix mondes vérifiés
ont des couloirs de 9,4 à 10,8 cases en moyenne.

## Budget

Estimation : 7 à 12 USD, jusqu'à environ 20 USD si l'épisode épuise ses 420
actions. Plafond : **15 USD** de coût calculé. Répertoire
`results/topo-none-xl-v1-opus-s7300`.
